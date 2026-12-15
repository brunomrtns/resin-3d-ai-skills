#!/usr/bin/env python3
"""
Reparo pesado determinístico de malhas 3D para impressão em resina (Windows 11 nativo).

Inspirado na receita validada de pós-processamento (PyMeshFix + manifold3d):
1. Remove fragmentos/ilhas de ruído abaixo de --min-comp-faces (preservando sub-peças reais).
2. Repara cada componente individualmente via PyMeshFix + roundtrip manifold3d (watertight).
3. Aplica conversão de unidade (--unit) e redimensionamento proporcional opcional (--target-height-mm).
4. Opcionalmente aplica suavização leve (--smooth-iters) e simplificação (--simplify-tolerance-mm).
5. Opcionalmente gera versão oca + furo de dreno via manifold3d (em malhas geométricas leves;
   para miniaturas orgânicas densas, prefira o recurso Hollow + Dig Hole do CHITUBOX).

Códigos de saída:
  0 -> Malha reparada e watertight exportada com sucesso
  1 -> Malha exportada, mas ainda não-watertight (caso extremo; revisar no Blender)
  2 -> Erro de entrada/saída ou argumentos
  3 -> Dependência Python ausente (trimesh, numpy, pymeshfix ou manifold3d)

Exemplos no Windows 11 (PowerShell):
  .\\.venv\\Scripts\\python.exe scripts\\reparar_stl.py "C:\\Modelos\\quebrado.stl" "C:\\Modelos\\reparado.stl"
  .\\.venv\\Scripts\\python.exe scripts\\reparar_stl.py "C:\\Modelos\\mini.obj" "C:\\Modelos\\mini_75mm.stl" --target-height-mm 75 --json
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


def _split_components_fallback(mesh: Any) -> list[Any]:
    """Divide a malha em componentes conexos sem exigir scipy ou networkx."""
    import numpy as np
    import trimesh

    n_verts = len(mesh.vertices)
    faces = np.asarray(mesh.faces, dtype=np.int64)
    if n_verts == 0 or len(faces) == 0:
        return []

    parent = list(range(n_verts))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b, c in faces:
        ra, rb, rc = find(int(a)), find(int(b)), find(int(c))
        if ra != rb:
            parent[rb] = ra
        if ra != rc:
            parent[rc] = ra

    groups: dict[int, list[int]] = {}
    for fi, (a, _, _) in enumerate(faces):
        root = find(int(a))
        groups.setdefault(root, []).append(fi)

    parts: list[Any] = []
    for face_indices in groups.values():
        sub_faces = faces[face_indices]
        used_verts, inverse = np.unique(sub_faces, return_inverse=True)
        sub_mesh = trimesh.Trimesh(
            vertices=mesh.vertices[used_verts],
            faces=inverse.reshape(-1, 3),
            process=False,
        )
        parts.append(sub_mesh)
    return parts


def _split_components(mesh: Any) -> list[Any]:
    try:
        comps = mesh.split(only_watertight=False)
        if comps:
            return list(comps)
    except Exception:
        pass
    return _split_components_fallback(mesh)


def _to_manifold(mesh: Any, manifold3d: Any, np: Any) -> Any:
    return manifold3d.Manifold(
        manifold3d.Mesh(
            vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
            tri_verts=np.asarray(mesh.faces, dtype=np.uint32),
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
    vol_ml = round(abs(float(mesh.volume)) / 1000.0, 3) if wt else None
    dims = [round(float(v), 3) for v in mesh.extents]
    return {
        "vertices": int(len(mesh.vertices)),
        "faces": int(len(mesh.faces)),
        "is_watertight": wt,
        "is_winding_consistent": bool(mesh.is_winding_consistent),
        "dimensions_mm": {"x": dims[0], "y": dims[1], "z": dims[2]},
        "volume_ml": vol_ml,
    }


def _hollow_with_drain(
    mesh: Any,
    wall_mm: float,
    drain_mm: float,
    manifold3d: Any,
    trimesh: Any,
    np: Any,
) -> tuple[Any, dict[str, Any]]:
    """Oca a malha via erosão morfológica (minkowski_difference) + furo de dreno no eixo menor."""
    solid_man = _to_manifold(mesh, manifold3d, np)
    ball = manifold3d.Manifold.sphere(float(wall_mm), 8)
    inner = solid_man.minkowski_difference(ball)
    if inner.is_empty():
        raise ValueError(
            f"Espessura de parede ({wall_mm} mm) maior que a seção interna da peça; não é possível ocar."
        )
    hollow_man = solid_man - inner

    ext = mesh.bounding_box.extents
    axis = int(np.argmin(ext))
    center = mesh.bounding_box.centroid
    cyl_len = float(ext[axis]) + 10.0

    # Cilindro ao longo do eixo Z por padrão; rotacionar para o eixo escolhido
    cyl = trimesh.creation.cylinder(radius=float(drain_mm) / 2.0, height=cyl_len, sections=32)
    if axis == 0:
        cyl.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2.0, [0, 1, 0]))
    elif axis == 1:
        cyl.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2.0, [1, 0, 0]))
    cyl.apply_translation(center)

    hollow_man = hollow_man - _to_manifold(cyl, manifold3d, np)
    hollow_mesh = _from_manifold(hollow_man, trimesh, np)
    info = {
        "applied": True,
        "wall_mm": float(wall_mm),
        "drain_mm": float(drain_mm),
        "drain_axis": ["x", "y", "z"][axis],
        **_mesh_stats(hollow_mesh),
    }
    return hollow_mesh, info


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reparar_stl.py",
        description="Repara malhas 3D quebradas via PyMeshFix + manifold3d (preservando sub-partes) para resina MSLA.",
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
        "--target-height-mm",
        type=float,
        default=None,
        help="Opcional: escala proporcionalmente a malha para que a maior dimensão (ou altura Z) atinja este valor em mm.",
    )
    parser.add_argument(
        "--scale-by",
        choices=["z", "max"],
        default="z",
        help="Critério de --target-height-mm: altura Z ('z', padrão) ou maior dimensão ('max').",
    )
    parser.add_argument(
        "--min-comp-faces",
        type=int,
        default=500,
        help="Descarta fragmentos desconexos com menos de N faces (sempre preserva ao menos o maior corpo; padrão: 500).",
    )
    parser.add_argument(
        "--smooth-iters",
        type=int,
        default=0,
        help="Iterações opcionais de suavização Laplaciana preservando volume (padrão: 0 = desligado).",
    )
    parser.add_argument(
        "--simplify-tolerance-mm",
        type=float,
        default=0.0,
        help="Opcional: tolerância de simplificação geométrica no manifold3d em mm (padrão: 0 = desligado).",
    )
    parser.add_argument(
        "--hollow-wall-mm",
        type=float,
        default=None,
        help="Opcional: gera malha oca com esta espessura de parede (mm) em peças geométricas leves.",
    )
    parser.add_argument(
        "--drain-hole-mm",
        type=float,
        default=4.0,
        help="Diâmetro do furo de drenagem (mm) quando --hollow-wall-mm é usado (padrão: 4.0 mm).",
    )
    parser.add_argument(
        "--max-hollow-faces",
        type=int,
        default=5000,
        help="Limite de segurança de faces para ocar via minkowski_difference (padrão: 5000; acima disso recomenda CHITUBOX).",
    )
    parser.add_argument("--json", action="store_true", dest="output_json", help="Emite relatório completo em JSON.")
    return parser


def print_human_report(payload: dict[str, Any]) -> None:
    status = payload.get("status")
    print("=" * 72)
    print("RELATORIO DE REPARO PESADO DE MALHA (PYMESHFIX + MANIFOLD3D)")
    print("=" * 72)
    if status in ("input_error", "missing_dependency"):
        print(payload.get("message", "Erro desconhecido."))
        print("=" * 72)
        return

    b = payload["before"]
    a = payload["after"]
    print(f"Entrada            : {payload['input_file']}")
    print(f"Saida              : {payload['output_file']}")
    print(f"Status             : {'APROVADO (WATERTIGHT)' if status == 'ok' else 'ATENCAO (NAO WATERTIGHT)'}")
    print(f"Componentes        : {payload['components_kept']} mantido(s) | {payload['components_dropped']} fragmento(s) descartado(s)")
    print("-" * 72)
    print(f"Antes              : {b['vertices']:,} verts / {b['faces']:,} faces | watertight={b['is_watertight']}")
    print(f"Depois             : {a['vertices']:,} verts / {a['faces']:,} faces | watertight={a['is_watertight']}")
    dims = a["dimensions_mm"]
    print(f"Dimensoes (mm)     : {dims['x']:.3f} x {dims['y']:.3f} x {dims['z']:.3f} mm")
    if a["volume_ml"] is not None:
        print(f"Volume estimado    : {a['volume_ml']:.3f} mL")
    if payload.get("hollow"):
        h = payload["hollow"]
        print(f"Oco + Dreno        : {'APLICADO' if h.get('applied') else 'NAO APLICADO'} ({h.get('reason', 'OK')})")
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

    if not input_path.exists() or not input_path.is_file():
        payload = {"status": "input_error", "message": f"Arquivo não encontrado: {input_path}"}
        print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
        return EXIT_INPUT_ERROR

    if output_path.suffix.lower() != ".stl":
        payload = {"status": "input_error", "message": "O arquivo de saída deve ter extensão '.stl'."}
        print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
        return EXIT_INPUT_ERROR

    if input_path == output_path:
        payload = {"status": "input_error", "message": "Segurança: a saída não pode sobrescrever o arquivo original."}
        print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
        return EXIT_INPUT_ERROR

    try:
        import manifold3d
        import numpy as np
        import pymeshfix
        import trimesh
    except ImportError as exc:
        missing = getattr(exc, "name", str(exc))
        payload = {
            "status": "missing_dependency",
            "missing_module": missing,
            "message": (
                f"Dependência Python ausente: '{missing}'. "
                "Execute '.\\scripts\\setup_env.ps1' para instalar trimesh, numpy, pymeshfix, manifold3d e rtree."
            ),
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
        return EXIT_MISSING_DEPENDENCY

    try:
        raw = trimesh.load(str(input_path), force="mesh", process=True)
        if isinstance(raw, trimesh.Scene):
            geoms = list(raw.geometry.values())
            if not geoms:
                raise ValueError("Cena vazia (sem geometria).")
            raw = trimesh.util.concatenate(geoms)
        # Garante vértices coincidentes mesclados (essencial em arquivos STL que repetem 3 vértices por triângulo)
        raw.merge_vertices()
    except Exception as exc:
        payload = {"status": "input_error", "message": f"Falha ao carregar malha: {exc}"}
        print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
        return EXIT_INPUT_ERROR

    before_stats = _mesh_stats(raw)
    notes: list[str] = []

    # 1. Filtrar fragmentos de ruído mantendo sub-peças relevantes
    comps = sorted(_split_components(raw), key=lambda c: len(c.faces), reverse=True)
    if not comps:
        payload = {"status": "input_error", "message": "A malha não possui faces válidas."}
        print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
        return EXIT_INPUT_ERROR

    kept = [c for c in comps if len(c.faces) >= args.min_comp_faces]
    if not kept:
        kept = [comps[0]]
    dropped = len(comps) - len(kept)
    if dropped > 0:
        notes.append(f"{dropped} fragmento(s) solto(s) com menos de {args.min_comp_faces} faces foram removidos.")

    # 2. Reparar cada componente individualmente via PyMeshFix + manifold3d
    repaired_parts: list[Any] = []
    for comp in kept:
        fixer = pymeshfix.MeshFix(
            np.asarray(comp.vertices, dtype=np.float64),
            np.asarray(comp.faces, dtype=np.int32),
        )
        fixer.repair()
        if len(fixer.faces) < 4:
            continue
        fixed = trimesh.Trimesh(
            vertices=np.asarray(fixer.points, dtype=np.float64),
            faces=np.asarray(fixer.faces, dtype=np.int64),
            process=False,
        )
        if fixed.is_watertight and fixed.volume < 0.0:
            fixed.invert()
        try:
            fixed.fix_normals(multibody=False)
        except Exception:
            pass

        man = _to_manifold(fixed, manifold3d, np)
        if not man.is_empty():
            if args.simplify_tolerance_mm > 0:
                man = man.simplify(float(args.simplify_tolerance_mm))
            repaired_parts.append(_from_manifold(man, trimesh, np))
        else:
            repaired_parts.append(fixed)

    if not repaired_parts:
        payload = {"status": "input_error", "message": "Nenhum componente válido restou após PyMeshFix + manifold3d."}
        print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
        return EXIT_INPUT_ERROR

    mesh = trimesh.util.concatenate(repaired_parts) if len(repaired_parts) > 1 else repaired_parts[0]

    # 3. Converter unidade e aplicar escala alvo opcional
    scale_to_mm = UNIT_TO_MM[args.unit]
    if scale_to_mm != 1.0:
        mesh.apply_scale(scale_to_mm)
        notes.append(f"Unidade '{args.unit}' convertida para mm (fator {scale_to_mm}x).")

    if args.target_height_mm is not None:
        if args.target_height_mm <= 0:
            payload = {"status": "input_error", "message": "--target-height-mm deve ser maior que zero."}
            print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
            return EXIT_INPUT_ERROR
        ref_dim = float(mesh.extents[2]) if args.scale_by == "z" else float(max(mesh.extents))
        if ref_dim <= 0:
            payload = {"status": "input_error", "message": "Dimensão de referência zero; impossível redimensionar."}
            print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
            return EXIT_INPUT_ERROR
        factor = args.target_height_mm / ref_dim
        mesh.apply_scale(factor)
        notes.append(f"Escala proporcional {factor:.4f}x aplicada ({args.scale_by} -> {args.target_height_mm:.2f} mm).")

    # 4. Suavização leve opcional
    if args.smooth_iters > 0:
        trimesh.smoothing.filter_laplacian(mesh, iterations=int(args.smooth_iters), volume_constraint=True)
        notes.append(f"Suavização Laplaciana aplicada ({args.smooth_iters} iterações).")

    # 5. Oco + furo de drenagem opcional (protegido contra malhas muito densas)
    hollow_info: dict[str, Any] | None = None
    if args.hollow_wall_mm is not None:
        if args.hollow_wall_mm <= 0:
            payload = {"status": "input_error", "message": "--hollow-wall-mm deve ser maior que zero."}
            print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
            return EXIT_INPUT_ERROR
        if len(mesh.faces) > args.max_hollow_faces:
            hollow_info = {
                "applied": False,
                "reason": (
                    f"Malha possui {len(mesh.faces):,} faces (> limite {args.max_hollow_faces:,}). "
                    "Para miniaturas/peças orgânicas densas, faça Hollow + Dig Hole diretamente no CHITUBOX."
                ),
            }
            notes.append(hollow_info["reason"])
        else:
            try:
                mesh, hollow_info = _hollow_with_drain(
                    mesh,
                    args.hollow_wall_mm,
                    args.drain_hole_mm,
                    manifold3d,
                    trimesh,
                    np,
                )
                notes.append(
                    f"Peça ocada com parede de {args.hollow_wall_mm:.1f} mm e furo de dreno de {args.drain_hole_mm:.1f} mm."
                )
            except Exception as exc:
                hollow_info = {"applied": False, "reason": f"Não foi possível ocar automaticamente: {exc}"}
                notes.append(hollow_info["reason"])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    mesh.export(str(output_path))

    after_stats = _mesh_stats(mesh)
    is_ok = bool(after_stats["is_watertight"])
    exit_code = EXIT_OK if is_ok else EXIT_NOT_WATERTIGHT

    payload = {
        "status": "ok" if is_ok else "not_watertight",
        "input_file": str(input_path),
        "output_file": str(output_path),
        "components_kept": len(kept),
        "components_dropped": dropped,
        "before": before_stats,
        "after": after_stats,
        "hollow": hollow_info,
        "notes": notes,
        "exit_code": exit_code,
    }
    if args.output_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print_human_report(payload)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
