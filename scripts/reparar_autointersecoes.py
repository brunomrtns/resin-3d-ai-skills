#!/usr/bin/env python3
"""
Zera autointerseções de malha via self-union booleana determinística (manifold3d).

Técnica validada em campo (M4 Spikes 100 mm): divide a malha em componentes
conexos e une todos + uma cópia de cada via CSG exato
(`manifold3d.batch_boolean([...], Add)`):
- Faces que se cruzam são recortadas nas curvas de interseção (pares -> 0);
- Cascas internas duplicadas / membranas enterradas dentro do sólido são removidas;
- A superfície externa é preservada: volume, dimensões e topologia (Euler)
  permanecem idênticos, sem suavização e sem remesh;
- Bem mais robusto que o solver EXACT do Blender, que explode em memória
  (tentativa de alocação de dezenas de GB) em malhas de milhões de faces.

Complementos:
- `--verificar` roda a checagem de autointerseções (a mesma do validar_stl.py)
  na entrada e na saída (lenta em malhas grandes; use para auditoria final).
- Sempre revalide o resultado com `scripts/validar_stl.py` antes de fatiar.

Códigos de saída:
  0 -> Malha exportada e watertight
  1 -> Malha exportada, mas não ficou watertight (revisar/encaminhar p/ reparar_stl.py)
  2 -> Erro de entrada/saída ou argumentos
  3 -> Dependência Python ausente (trimesh, numpy, manifold3d)

Exemplos no Windows 11 (PowerShell):
  .\\.venv\\Scripts\\python.exe scripts\\reparar_autointersecoes.py "C:\\Modelos\\peca.stl" "C:\\Modelos\\peca_si0.stl"
  .\\.venv\\Scripts\\python.exe scripts\\reparar_autointersecoes.py "C:\\Modelos\\peca.stl" "C:\\Modelos\\peca_si0.stl" --verificar --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

EXIT_OK = 0
EXIT_NOT_WATERTIGHT = 1
EXIT_INPUT_ERROR = 2
EXIT_MISSING_DEPENDENCY = 3

UNIT_TO_MM: dict[str, float] = {
    "mm": 1.0,
    "cm": 10.0,
    "m": 1000.0,
    "in": 25.4,
}


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reparar_autointersecoes.py",
        description=(
            "Zera autointerseções entre triângulos via self-union booleana (CSG exato manifold3d), "
            "preservando superfície externa, volume e dimensões. Revalide sempre com scripts/validar_stl.py."
        ),
    )
    parser.add_argument("entrada", type=str, help="Arquivo 3D de entrada (.stl, .obj, .ply, .glb).")
    parser.add_argument("saida", type=str, help="Arquivo .stl de saída (nunca sobrescreve a entrada).")
    parser.add_argument(
        "--unit",
        choices=sorted(UNIT_TO_MM.keys()),
        default="mm",
        help="Unidade física assumida no arquivo de entrada (padrão: mm).",
    )
    parser.add_argument(
        "--verificar",
        action="store_true",
        help="Conta autointerseções (pares) na entrada e na saída (lento em malhas grandes).",
    )
    parser.add_argument("--json", action="store_true", dest="output_json", help="Emite relatório completo em JSON.")
    return parser


def _to_manifold(mesh: Any, manifold3d: Any, np: Any) -> Any:
    return manifold3d.Manifold(
        manifold3d.Mesh(
            np.asarray(mesh.vertices, dtype=np.float32),
            np.asarray(mesh.faces, dtype=np.uint32),
        )
    )


def _from_manifold(man: Any, trimesh: Any, np: Any) -> Any:
    out = man.to_mesh()
    return trimesh.Trimesh(
        vertices=np.asarray(out.vert_properties[:, :3], dtype=np.float64),
        faces=np.asarray(out.tri_verts, dtype=np.int64),
        process=False,
    )


def _mesh_stats(mesh: Any) -> dict[str, Any]:
    wt = bool(mesh.is_watertight)
    dims = [round(float(v), 3) for v in mesh.extents]
    return {
        "vertices": int(len(mesh.vertices)),
        "faces": int(len(mesh.faces)),
        "is_watertight": wt,
        "is_winding_consistent": bool(mesh.is_winding_consistent),
        "dimensions_mm": {"x": dims[0], "y": dims[1], "z": dims[2]},
        "volume_ml": round(abs(float(mesh.volume)) / 1000.0, 3) if wt else None,
    }


def _count_pairs(mesh: Any) -> int:
    """Conta pares de autointerseção usando a mesma rotina do validar_stl.py."""
    from validar_stl import detect_self_intersections

    return int(detect_self_intersections(mesh.vertices, mesh.faces)["pairs"])


def print_human_report(payload: dict[str, Any]) -> None:
    status = payload.get("status")
    print("=" * 72)
    print("RELATORIO DE REPARO DE AUTOINTERSECOES (SELF-UNION MANIFOLD3D)")
    print("=" * 72)
    if status in ("input_error", "missing_dependency", "boolean_error"):
        print(payload.get("message", "Erro desconhecido."))
        print("=" * 72)
        return

    b = payload["before"]
    a = payload["after"]
    print(f"Entrada            : {payload['input_file']}")
    print(f"Saida              : {payload['output_file']}")
    print(f"Status             : {'APROVADO (WATERTIGHT)' if status == 'ok' else 'ATENCAO (NAO WATERTIGHT)'}")
    print("-" * 72)
    print(f"Antes              : {b['vertices']:,} verts / {b['faces']:,} faces | watertight={b['is_watertight']}")
    print(f"Depois             : {a['vertices']:,} verts / {a['faces']:,} faces | watertight={a['is_watertight']}")
    dims = a["dimensions_mm"]
    print(f"Dimensoes (mm)     : {dims['x']:.3f} x {dims['y']:.3f} x {dims['z']:.3f} mm")
    if a["volume_ml"] is not None and b["volume_ml"] is not None:
        print(f"Volume (mL)        : {a['volume_ml']:.3f} (antes: {b['volume_ml']:.3f})")
    if payload.get("pairs_before") is not None:
        print(f"Autointerseccoes   : {payload['pairs_before']} pares (antes) -> {payload['pairs_after']} pares (depois)")
    if payload.get("notes"):
        print("-" * 72)
        for note in payload["notes"]:
            print(f"  - {note}")
    print("=" * 72)


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    input_path = Path(args.entrada).resolve()
    output_path = Path(args.saida).resolve()

    def emit(payload: dict[str, Any]) -> None:
        if args.output_json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print_human_report(payload)

    if not input_path.exists() or not input_path.is_file():
        emit({"status": "input_error", "message": f"Arquivo não encontrado: {input_path}"})
        return EXIT_INPUT_ERROR
    if output_path.suffix.lower() != ".stl":
        emit({"status": "input_error", "message": "O arquivo de saída deve ter extensão '.stl'."})
        return EXIT_INPUT_ERROR
    if input_path == output_path:
        emit({"status": "input_error", "message": "Segurança: a saída não pode sobrescrever o arquivo original."})
        return EXIT_INPUT_ERROR

    try:
        import manifold3d
        import numpy as np
        import trimesh
    except ImportError as exc:
        missing = getattr(exc, "name", str(exc))
        emit(
            {
                "status": "missing_dependency",
                "missing_module": missing,
                "message": (
                    f"Dependência Python ausente: '{missing}'. "
                    "Execute '.\\scripts\\setup_env.ps1' para instalar trimesh, numpy, pymeshfix, manifold3d e rtree."
                ),
            }
        )
        return EXIT_MISSING_DEPENDENCY

    try:
        raw = trimesh.load(str(input_path), force="mesh", process=True)
        if isinstance(raw, trimesh.Scene):
            geoms = list(raw.geometry.values())
            if not geoms:
                raise ValueError("Cena vazia (sem geometria).")
            raw = trimesh.util.concatenate(geoms)
        raw.merge_vertices()
    except Exception as exc:
        emit({"status": "input_error", "message": f"Falha ao carregar malha: {exc}"})
        return EXIT_INPUT_ERROR

    notes: list[str] = []
    pairs_before: int | None = None
    if args.verificar:
        pairs_before = _count_pairs(raw)
        notes.append(f"Checagem de entrada: {pairs_before} par(es) de autointerseção detectados.")

    before_stats = _mesh_stats(raw)

    # Pipeline deterministico de zeragem de autointersecoes:
    # 1. Divide a malha em componentes conexos (cada um vira um Manifold proprio).
    # 2. Une todos os componentes E uma copia de cada via batch_boolean(Add):
    #    - a uniao entre cascas distintas recorta os cruzamentos entre elas
    #      e descarta cascas/membranas enterradas dentro de outro solido;
    #    - a copia de cada casca resolve as autointersecoes INTERNAS dela
    #      (curvas de cruzamento recalculadas pelo CSG exato).
    comps = list(raw.split(only_watertight=False))
    comps.sort(key=lambda c: len(c.faces), reverse=True)
    if not comps:
        emit({"status": "input_error", "message": "A malha não possui faces válidas."})
        return EXIT_INPUT_ERROR
    notes.append(f"{len(comps)} componente(s) conexo(s) na entrada.")

    mans: list[Any] = []
    for replica in range(2):  # 2 replicas: resolve cruzamentos internos de cada casca
        for comp in comps:
            m = _to_manifold(comp, manifold3d, np)
            if m.is_empty():
                emit(
                    {
                        "status": "boolean_error",
                        "message": (
                            "manifold3d rejeitou a malha (Manifold vazio): entrada não é edge-manifold. "
                            "Rode scripts/reparar_stl.py (PyMeshFix) antes e tente novamente."
                        ),
                    }
                )
                return EXIT_INPUT_ERROR
            mans.append(m)

    try:
        result = manifold3d.Manifold.batch_boolean(mans, manifold3d.OpType.Add)
    except Exception as exc:
        emit({"status": "boolean_error", "message": f"Falha na booleana de união: {exc}"})
        return EXIT_INPUT_ERROR
    if result.is_empty():
        emit({"status": "boolean_error", "message": "Resultado da booleana vazio; revise a malha de entrada."})
        return EXIT_INPUT_ERROR

    mesh = _from_manifold(result, trimesh, np)
    mesh.merge_vertices()

    # Conversão de unidade (a booleana opera nas coordenadas originais)
    scale_to_mm = UNIT_TO_MM[args.unit]
    if scale_to_mm != 1.0:
        mesh.apply_scale(scale_to_mm)
        notes.append(f"Unidade '{args.unit}' convertida para mm (fator {scale_to_mm}x).")

    pairs_after: int | None = None
    if args.verificar:
        pairs_after = _count_pairs(mesh)
        notes.append(f"Checagem de saída: {pairs_after} par(es) de autointerseção restantes.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    mesh.export(str(output_path))

    after_stats = _mesh_stats(mesh)
    is_ok = bool(after_stats["is_watertight"])
    notes.append("Revalide com scripts/validar_stl.py antes de fatiar (obrigatório).")

    payload = {
        "status": "ok" if is_ok else "not_watertight",
        "input_file": str(input_path),
        "output_file": str(output_path),
        "before": before_stats,
        "after": after_stats,
        "pairs_before": pairs_before,
        "pairs_after": pairs_after,
        "notes": notes,
        "exit_code": EXIT_OK if is_ok else EXIT_NOT_WATERTIGHT,
    }
    emit(payload)
    return payload["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
