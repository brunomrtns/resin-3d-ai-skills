#!/usr/bin/env python3
"""
Validador determinístico de arquivos STL para impressão 3D em resina (MSLA).

Regras importantes:
- Arquivos STL normalmente NÃO armazenam unidade física. Por padrão este script
  assume milímetros ('mm'), informa explicitamente essa premissa no relatório e
  permite informar a unidade de entrada via '--unit' (mm, cm, m, in).
- Compatível nativamente com Windows 11 (Python 3.12+).

Códigos de saída:
  0 -> Malha válida (watertight, sem problemas geométricos críticos)
  1 -> Malha carregada, porém com problemas geométricos críticos
  2 -> Erro de entrada/arquivo (inexistente, extensão inválida ou falha de leitura)
  3 -> Dependência ausente (ex.: trimesh ou numpy não instalado)

Exemplo de uso no Windows 11:
  python scripts/validar_stl.py "C:\\Modelos\\peca.stl"
  python scripts/validar_stl.py "C:\\Modelos\\peca.stl" --unit cm
  python scripts/validar_stl.py "C:\\Modelos\\peca.stl" --build-volume 218.88,122.88,260
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# Garantir saída UTF-8 segura no console do Windows 11 (PowerShell / cmd)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

EXIT_OK = 0
EXIT_MESH_ISSUES = 1
EXIT_INPUT_ERROR = 2
EXIT_MISSING_DEPENDENCY = 3

UNIT_TO_MM: dict[str, float] = {
    "mm": 1.0,
    "cm": 10.0,
    "m": 1000.0,
    "in": 25.4,
}


def parse_build_volume(raw: str) -> tuple[float, float, float]:
    """Converte string 'X,Y,Z' em tupla de 3 floats positivos em mm."""
    parts = [p.strip() for p in raw.split(",")]
    if len(parts) != 3:
        raise argparse.ArgumentTypeError(
            "Formato inválido para --build-volume. Use 'X,Y,Z' em mm (ex.: 218.88,122.88,260)."
        )
    try:
        values = tuple(float(p) for p in parts)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "Valores de --build-volume devem ser numéricos (ex.: 218.88,122.88,260)."
        ) from exc
    if any(v <= 0 for v in values):
        raise argparse.ArgumentTypeError("Todos os valores de --build-volume devem ser maiores que zero.")
    return values  # type: ignore[return-value]


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="validar_stl.py",
        description=(
            "Valida integridade geométrica, dimensões (mm) e volume (mL) de um arquivo STL "
            "para impressão 3D em resina. Arquivos STL não carregam unidade física; use --unit "
            "caso o modelo não esteja em milímetros."
        ),
    )
    parser.add_argument(
        "arquivo",
        type=str,
        help="Caminho do arquivo STL a ser validado.",
    )
    parser.add_argument(
        "--unit",
        choices=sorted(UNIT_TO_MM.keys()),
        default="mm",
        help="Unidade física assumida para as coordenadas do STL (padrão: mm).",
    )
    parser.add_argument(
        "--build-volume",
        type=parse_build_volume,
        default=None,
        metavar="X,Y,Z",
        help=(
            "Opcional: volume útil da impressora em mm no formato 'X,Y,Z' "
            "(ex.: 218.88,122.88,260) para alerta de envelope."
        ),
    )
    parser.add_argument(
        "--check-thickness",
        action="store_true",
        help=(
            "Opcional: estima espessura local (mm) por raycasting interno (-normal) "
            "para alertar paredes/detalhes finos demais para resina (requer 'rtree')."
        ),
    )
    parser.add_argument(
        "--min-thickness-mm",
        type=float,
        default=1.2,
        help="Limiar de alerta (percentil 5%%) para --check-thickness em mm (padrão: 1.2 mm).",
    )
    parser.add_argument(
        "--thickness-samples",
        type=int,
        default=600,
        help="Número de raios amostrados na superfície quando --check-thickness está ativo (padrão: 600).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="output_json",
        help="Emite o relatório completo em formato JSON no stdout.",
    )
    return parser


def _count_connected_bodies_fallback(faces: Any, vertex_count: int) -> int:
    """Conta componentes conexos por vértices compartilhados via Union-Find (sem exigir scipy/networkx)."""
    if vertex_count == 0 or len(faces) == 0:
        return 0
    parent = list(range(vertex_count))
    used = [False] * vertex_count

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b, c in faces:
        ia, ib, ic = int(a), int(b), int(c)
        used[ia] = used[ib] = used[ic] = True
        ra, rb, rc = find(ia), find(ib), find(ic)
        if ra != rb:
            parent[rb] = ra
        if ra != rc:
            parent[rc] = ra

    roots = {find(i) for i, is_used in enumerate(used) if is_used}
    return len(roots)


def estimate_thickness_mm(mesh: Any, samples: int = 600, seed: int = 42) -> dict[str, Any]:
    """Estima espessura local (mm) via raycasting interno (-normal) usando trimesh + rtree."""
    import numpy as np
    import trimesh

    try:
        pts, fidx = trimesh.sample.sample_surface(mesh, max(int(samples), 50), seed=seed)
        normals = mesh.face_normals[fidx]
        origins = pts - normals * 1e-4
        locs, idx_ray, _idx_tri = mesh.ray.intersects_location(
            ray_origins=origins,
            ray_directions=-normals,
            multiple_hits=False,
        )
    except ImportError as exc:
        return {
            "available": False,
            "reason": f"Dependência opcional ausente para raycasting ({exc}). Instale 'rtree'.",
        }
    except Exception as exc:
        return {
            "available": False,
            "reason": f"Falha ao executar raycasting de espessura: {exc}",
        }

    if len(locs) == 0:
        return {
            "available": True,
            "valid_rays": 0,
            "total_rays": int(len(pts)),
            "min_mm": None,
            "pct5_mm": None,
            "median_mm": None,
        }

    dists = np.linalg.norm(locs - pts[idx_ray], axis=1)
    valid = dists[np.isfinite(dists) & (dists > 1e-3)]
    if len(valid) == 0:
        return {
            "available": True,
            "valid_rays": 0,
            "total_rays": int(len(pts)),
            "min_mm": None,
            "pct5_mm": None,
            "median_mm": None,
        }

    return {
        "available": True,
        "valid_rays": int(len(valid)),
        "total_rays": int(len(pts)),
        "min_mm": round(float(valid.min()), 3),
        "pct5_mm": round(float(np.percentile(valid, 5)), 3),
        "median_mm": round(float(np.median(valid)), 3),
    }


def analyze_stl(
    stl_path: Path,
    input_unit: str,
    build_volume_mm: tuple[float, float, float] | None,
    *,
    check_thickness: bool = False,
    min_thickness_mm: float = 1.2,
    thickness_samples: int = 600,
) -> tuple[dict[str, Any], int]:
    """Carrega e valida a malha STL utilizando trimesh e numpy."""
    try:
        import numpy as np
        import trimesh
    except ImportError as exc:
        missing = getattr(exc, "name", str(exc))
        error_payload = {
            "status": "missing_dependency",
            "missing_module": missing,
            "message": (
                f"Dependência Python ausente: '{missing}'. "
                "Instale 'trimesh' e 'numpy' (ex.: uv venv .venv && "
                ".\\.venv\\Scripts\\python.exe -m pip install trimesh numpy)."
            ),
        }
        return error_payload, EXIT_MISSING_DEPENDENCY

    try:
        loaded = trimesh.load(str(stl_path), force="mesh")
    except Exception as exc:
        return {
            "status": "input_error",
            "file": str(stl_path),
            "message": f"Falha ao carregar o arquivo STL: {exc}",
        }, EXIT_INPUT_ERROR

    if isinstance(loaded, trimesh.Scene):
        geometries = list(loaded.geometry.values())
        if not geometries:
            return {
                "status": "input_error",
                "file": str(stl_path),
                "message": "O arquivo carregou como cena vazia (sem geometria).",
            }, EXIT_INPUT_ERROR
        mesh = trimesh.util.concatenate(geometries)
    elif isinstance(loaded, trimesh.Trimesh):
        mesh = loaded
    else:
        return {
            "status": "input_error",
            "file": str(stl_path),
            "message": f"Tipo de geometria não suportado retornado pelo trimesh: {type(loaded).__name__}",
        }, EXIT_INPUT_ERROR

    if len(mesh.vertices) == 0 or len(mesh.faces) == 0:
        return {
            "status": "input_error",
            "file": str(stl_path),
            "message": "A malha STL não possui vértices ou faces.",
        }, EXIT_INPUT_ERROR

    # Aplicar fator de conversão da unidade informada para milímetros
    scale_to_mm = UNIT_TO_MM[input_unit]
    if scale_to_mm != 1.0:
        mesh = mesh.copy()
        mesh.apply_scale(scale_to_mm)

    # Métricas geométricas determinísticas
    extents_mm = [float(v) for v in mesh.extents]
    dim_x, dim_y, dim_z = extents_mm[0], extents_mm[1], extents_mm[2]
    max_dim = max(extents_mm)
    min_dim = min(extents_mm)

    is_watertight = bool(mesh.is_watertight)
    is_winding_consistent = bool(mesh.is_winding_consistent)
    is_volume = bool(mesh.is_volume)
    euler_number = int(mesh.euler_number)

    raw_volume_mm3 = float(mesh.volume)
    # Em malhas abertas (não watertight), mesh.volume pode ter sinal negativo espúrio
    normals_inverted = is_watertight and (raw_volume_mm3 < 0.0)
    volume_mm3 = abs(raw_volume_mm3)
    volume_ml = volume_mm3 / 1000.0  # 1 mL = 1 cm³ = 1000 mm³

    # Análise de arestas: borda (1 face) e non-manifold (>2 faces)
    edges_sorted = mesh.edges_sorted
    if len(edges_sorted) > 0:
        _, edge_counts = np.unique(edges_sorted, axis=0, return_counts=True)
        boundary_edges = int(np.sum(edge_counts == 1))
        non_manifold_edges = int(np.sum(edge_counts > 2))
    else:
        boundary_edges = 0
        non_manifold_edges = 0

    # Faces degeneradas (área praticamente zero)
    face_areas = mesh.area_faces
    degenerate_faces = int(np.sum(face_areas <= 1e-12))

    # Componentes desconexos (trimesh.body_count/split exigem scipy ou networkx; fallback puro sem dependência extra)
    try:
        body_count = int(mesh.body_count)
    except Exception:
        try:
            body_count = len(mesh.split(only_watertight=False))
        except Exception:
            body_count = _count_connected_bodies_fallback(mesh.faces, len(mesh.vertices))

    critical_issues: list[str] = []
    warnings: list[str] = []

    if not is_watertight:
        critical_issues.append(
            "A malha NÃO é watertight (fechada/estanque). Pode gerar erros no fatiamento."
        )
    if boundary_edges > 0:
        critical_issues.append(
            f"Detectadas {boundary_edges} arestas de borda aberta (buracos na malha)."
        )
    if non_manifold_edges > 0:
        critical_issues.append(
            f"Detectadas {non_manifold_edges} arestas non-manifold (>2 faces compartilhando a mesma aresta)."
        )
    if not is_winding_consistent:
        critical_issues.append(
            "Orientação das faces (winding/normais) inconsistente."
        )
    if normals_inverted:
        critical_issues.append(
            "Volume com sinal negativo detectado: as normais da malha provavelmente estão invertidas para dentro."
        )
    if not is_volume:
        critical_issues.append(
            "A malha não forma um volume sólido válido segundo trimesh (is_volume=False)."
        )

    if degenerate_faces > 0:
        warnings.append(
            f"Detectadas {degenerate_faces} faces degeneradas (área ~ 0). Recomenda-se limpeza topológica."
        )
    if body_count > 1:
        warnings.append(
            f"A malha possui {body_count} componentes desconexos. Verifique se há fragmentos soltos ou partes separadas."
        )
    if not is_watertight:
        warnings.append(
            "Volume em mL é apenas ESTIMADO e não confiável porque a malha não é watertight."
        )

    # Heurística de possível erro de unidade (STL não carrega unidade)
    if max_dim < 2.0:
        warnings.append(
            f"Maior dimensão muito pequena ({max_dim:.3f} mm com --unit {input_unit}). "
            "Verifique se o STL foi exportado em cm, m ou in."
        )
    elif max_dim > 1000.0:
        warnings.append(
            f"Maior dimensão muito grande ({max_dim:.2f} mm com --unit {input_unit}). "
            "Confirme a unidade física original do modelo."
        )

    # Checagem opcional de envelope da impressora
    build_volume_check: dict[str, Any] | None = None
    if build_volume_mm is not None:
        bx, by, bz = build_volume_mm
        fits_as_oriented = dim_x <= bx and dim_y <= by and dim_z <= bz
        fits_any_rotation = all(
            dim <= limit for dim, limit in zip(sorted(extents_mm), sorted(build_volume_mm))
        )
        build_volume_check = {
            "build_volume_mm": {"x": bx, "y": by, "z": bz},
            "fits_current_orientation": fits_as_oriented,
            "fits_with_axis_rotation": fits_any_rotation,
        }
        if not fits_any_rotation:
            warnings.append(
                f"As dimensões ({dim_x:.2f} x {dim_y:.2f} x {dim_z:.2f} mm) excedem o volume útil "
                f"informado ({bx:.2f} x {by:.2f} x {bz:.2f} mm) mesmo rotacionando nos eixos principais."
            )
        elif not fits_as_oriented:
            warnings.append(
                f"Na orientação atual ({dim_x:.2f} x {dim_y:.2f} x {dim_z:.2f} mm) excede o volume "
                f"informado ({bx:.2f} x {by:.2f} x {bz:.2f} mm); será necessário rotacionar no fatiador."
            )

    # Checagem opcional de espessura mínima (raycasting interno -normal)
    thickness_check: dict[str, Any] | None = None
    if check_thickness:
        thickness_check = estimate_thickness_mm(mesh, samples=thickness_samples)
        thickness_check["threshold_mm"] = round(float(min_thickness_mm), 3)
        if not thickness_check.get("available"):
            warnings.append(str(thickness_check.get("reason")))
        else:
            pct5 = thickness_check.get("pct5_mm")
            if pct5 is not None and pct5 < min_thickness_mm:
                warnings.append(
                    f"Espessura fina detectada (percentil 5%: {pct5:.3f} mm; mínimo observado: "
                    f"{thickness_check['min_mm']:.3f} mm < limiar {min_thickness_mm:.2f} mm). "
                    "Regiões finas (dedos, antenas, paredes) podem quebrar na remoção de suportes."
                )

    status = "ok" if not critical_issues else "issues_found"
    exit_code = EXIT_OK if not critical_issues else EXIT_MESH_ISSUES

    report: dict[str, Any] = {
        "status": status,
        "file": str(stl_path.resolve()),
        "file_size_bytes": stl_path.stat().st_size,
        "assumed_input_unit": input_unit,
        "unit_note": (
            "Arquivos STL não armazenam unidade física. Os cálculos assumiram "
            f"'{input_unit}' como unidade de entrada (fator para mm: {scale_to_mm})."
        ),
        "geometry": {
            "vertices": int(len(mesh.vertices)),
            "faces": int(len(mesh.faces)),
            "body_count": body_count,
            "is_watertight": is_watertight,
            "is_winding_consistent": is_winding_consistent,
            "is_volume": is_volume,
            "normals_inverted": normals_inverted,
            "euler_number": euler_number,
            "boundary_edges": boundary_edges,
            "non_manifold_edges": non_manifold_edges,
            "degenerate_faces": degenerate_faces,
        },
        "dimensions_mm": {
            "x": round(dim_x, 3),
            "y": round(dim_y, 3),
            "z": round(dim_z, 3),
            "min": round(min_dim, 3),
            "max": round(max_dim, 3),
        },
        "volume": {
            "mm3": round(volume_mm3, 3),
            "ml": round(volume_ml, 3),
            "reliable": is_watertight and is_volume,
        },
        "build_volume_check": build_volume_check,
        "thickness_check": thickness_check,
        "critical_issues": critical_issues,
        "warnings": warnings,
        "exit_code": exit_code,
    }
    return report, exit_code


def print_human_report(report: dict[str, Any]) -> None:
    status = report.get("status")
    if status in ("missing_dependency", "input_error"):
        print("=" * 72)
        print("ERRO NA VALIDACAO DE STL")
        print("=" * 72)
        print(report.get("message", "Erro desconhecido."))
        return

    geom = report["geometry"]
    dims = report["dimensions_mm"]
    vol = report["volume"]
    veredito = "APROVADO (SEM PROBLEMAS CRITICOS)" if status == "ok" else "REPROVADO / REQUER REPARO"

    print("=" * 72)
    print("RELATORIO DE VALIDACAO STL (RESINA MSLA)")
    print("=" * 72)
    print(f"Arquivo           : {report['file']}")
    print(f"Tamanho em disco  : {report['file_size_bytes']:,} bytes")
    print(f"Unidade assumida  : {report['assumed_input_unit']} (STL nao armazena unidade fisica)")
    print(f"Veredito          : {veredito}")
    print("-" * 72)
    print("DIMENSOES E VOLUME")
    print(f"  X (mm)          : {dims['x']:.3f} mm")
    print(f"  Y (mm)          : {dims['y']:.3f} mm")
    print(f"  Z (mm)          : {dims['z']:.3f} mm")
    vol_tag = "confiavel" if vol["reliable"] else "ESTIMADO (malha nao watertight)"
    print(f"  Volume          : {vol['ml']:.3f} mL ({vol['mm3']:.1f} mm^3) [{vol_tag}]")
    if report["build_volume_check"] is not None:
        bv = report["build_volume_check"]
        bmm = bv["build_volume_mm"]
        print(
            f"  Envelope ref.   : {bmm['x']:.2f} x {bmm['y']:.2f} x {bmm['z']:.2f} mm | "
            f"Cabe atual: {'SIM' if bv['fits_current_orientation'] else 'NAO'} | "
            f"Cabe rotacionado: {'SIM' if bv['fits_with_axis_rotation'] else 'NAO'}"
        )
    print("-" * 72)
    print("INTEGRIDADE GEOMETRICA")
    print(f"  Vertices / Faces       : {geom['vertices']:,} / {geom['faces']:,}")
    print(f"  Componentes (corpos)   : {geom['body_count']}")
    print(f"  Watertight (estanque)  : {'SIM' if geom['is_watertight'] else 'NAO'}")
    print(f"  Winding/Normais OK     : {'SIM' if geom['is_winding_consistent'] else 'NAO'}")
    print(f"  Volume valido          : {'SIM' if geom['is_volume'] else 'NAO'}")
    print(f"  Normais invertidas     : {'SIM' if geom['normals_inverted'] else 'NAO'}")
    print(f"  Arestas de borda       : {geom['boundary_edges']}")
    print(f"  Arestas non-manifold   : {geom['non_manifold_edges']}")
    print(f"  Faces degeneradas      : {geom['degenerate_faces']}")
    print(f"  Numero de Euler        : {geom['euler_number']}")

    if report.get("thickness_check") is not None:
        tc = report["thickness_check"]
        print("-" * 72)
        print("ESPESSURA LOCAL (RAYCAST)")
        if not tc.get("available"):
            print(f"  Indisponivel           : {tc.get('reason')}")
        elif tc.get("pct5_mm") is None:
            print("  Sem raios validos      : nao foi possivel medir espessura interna.")
        else:
            print(
                f"  Min / Pct5 / Mediana   : {tc['min_mm']:.3f} / {tc['pct5_mm']:.3f} / {tc['median_mm']:.3f} mm "
                f"(limiar: {tc['threshold_mm']:.2f} mm, {tc['valid_rays']}/{tc['total_rays']} raios)"
            )

    if report["critical_issues"]:
        print("-" * 72)
        print("PROBLEMAS CRITICOS")
        for issue in report["critical_issues"]:
            print(f"  [CRITICO] {issue}")

    if report["warnings"]:
        print("-" * 72)
        print("ALERTAS")
        for warning in report["warnings"]:
            print(f"  [ALERTA]  {warning}")

    print("=" * 72)


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    stl_path = Path(args.arquivo)
    if not stl_path.exists() or not stl_path.is_file():
        payload = {
            "status": "input_error",
            "file": str(stl_path),
            "message": f"Arquivo não encontrado: {stl_path}",
        }
        if args.output_json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print_human_report(payload)
        return EXIT_INPUT_ERROR

    if stl_path.suffix.lower() != ".stl":
        payload = {
            "status": "input_error",
            "file": str(stl_path),
            "message": f"Extensão inválida ('{stl_path.suffix}'). Informe um arquivo '.stl'.",
        }
        if args.output_json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print_human_report(payload)
        return EXIT_INPUT_ERROR

    report, exit_code = analyze_stl(
        stl_path,
        args.unit,
        args.build_volume,
        check_thickness=args.check_thickness,
        min_thickness_mm=args.min_thickness_mm,
        thickness_samples=args.thickness_samples,
    )
    if args.output_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_human_report(report)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
