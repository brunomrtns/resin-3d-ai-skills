#!/usr/bin/env python3
"""
Script determinístico para preparação e reparo conservador de malhas no Blender (headless).

Compatível com Blender 4.2 LTS+ no Windows 11 nativo.

Uso via Blender CLI (PowerShell):
  blender --background --python scripts\\prep_malha_blender.py -- "C:\\Modelos\\peca.stl" "C:\\Modelos\\peca_preparada.stl" --repair --json
  blender --background --python scripts\\prep_malha_blender.py -- "C:\\Modelos\\peca.obj" "C:\\Modelos\\peca_preparada.stl" --unit cm --target-height-mm 85 --repair

Observação importante para resina MSLA:
- Este script faz importação, ajuste de escala/unidade, aplicação de transformações,
  limpeza topológica conservadora e exportação em STL binário.
- Para ocar miniaturas/peças orgânicas e criar furos de drenagem, prefira o recurso
  nativo do CHITUBOX em vez do modificador Solidify do Blender (que frequentemente
  gera autointerseções na parede interna).

Códigos de saída:
  0 -> Exportação concluída com sucesso (sem arestas non-manifold/borda restantes)
  1 -> Exportação concluída, mas ainda restam arestas de borda ou non-manifold
  2 -> Erro de argumentos ou arquivo de entrada/saída
  3 -> Executado fora do Blender (módulo 'bpy' indisponível)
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
EXIT_REMAINING_ISSUES = 1
EXIT_INPUT_ERROR = 2
EXIT_MISSING_BLENDER = 3

UNIT_TO_MM: dict[str, float] = {
    "mm": 1.0,
    "cm": 10.0,
    "m": 1000.0,
    "in": 25.4,
}

SUPPORTED_INPUT_EXTS = {".stl", ".obj", ".fbx", ".blend", ".ply", ".glb", ".gltf"}


def extract_script_argv(raw_argv: list[str] | None = None) -> list[str]:
    """Retorna apenas os argumentos após '--' quando chamado pelo Blender."""
    args = sys.argv[1:] if raw_argv is None else list(raw_argv)
    if "--" in args:
        return args[args.index("--") + 1 :]
    return args


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prep_malha_blender.py",
        description=(
            "Prepara e repara malhas 3D de forma determinística no Blender (headless) "
            "antes da validação com scripts/validar_stl.py e fatiamento em resina."
        ),
    )
    parser.add_argument(
        "entrada",
        type=str,
        help="Caminho do arquivo 3D de entrada (.stl, .obj, .fbx, .ply, .glb, .gltf, .blend).",
    )
    parser.add_argument("saida", type=str, help="Caminho do arquivo .stl de saída (nunca sobrescreve a entrada).")
    parser.add_argument(
        "--unit",
        choices=sorted(UNIT_TO_MM.keys()),
        default="mm",
        help="Unidade física assumida para as coordenadas do arquivo de entrada (padrão: mm).",
    )
    parser.add_argument(
        "--target-height-mm",
        type=float,
        default=None,
        help="Opcional: redimensiona proporcionalmente o modelo para que o eixo Z tenha esta altura em mm.",
    )
    parser.add_argument(
        "--repair",
        action="store_true",
        help="Executa limpeza topológica conservadora (merge by distance, delete loose, degenerate dissolve, fill holes, recalc normals).",
    )
    parser.add_argument(
        "--merge-distance-mm",
        type=float,
        default=0.001,
        help="Distância de mesclagem de vértices duplicados em mm quando --repair está ativo (padrão: 0.001).",
    )
    parser.add_argument(
        "--max-hole-sides",
        type=int,
        default=16,
        help="Máximo de arestas para fechamento automático de buracos simples (padrão: 16; 0 desativa).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="output_json",
        help="Emite relatório estruturado em JSON no stdout (prefixado por marcador apenas se necessário).",
    )
    return parser


def _emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    status = payload.get("status", "unknown")
    print("=" * 72)
    print("RELATORIO DE PREPARACAO DE MALHA (BLENDER HEADLESS)")
    print("=" * 72)
    if status in ("input_error", "missing_blender"):
        print(payload.get("message", "Erro desconhecido."))
        print("=" * 72)
        return

    print(f"Entrada            : {payload['input_file']}")
    print(f"Saida              : {payload['output_file']}")
    print(f"Blender            : {payload['blender_version']}")
    print(f"Unidade entrada    : {payload['assumed_input_unit']} (fator -> mm: {payload['unit_scale_to_mm']})")
    print(f"Reparo executado   : {'SIM' if payload['repair_applied'] else 'NAO'}")
    print("-" * 72)
    after = payload["after"]
    dims = after["dimensions_mm"]
    print(f"Dimensoes (mm)     : {dims['x']:.3f} x {dims['y']:.3f} x {dims['z']:.3f} mm")
    print(f"Vertices / Faces   : {after['vertices']:,} / {after['faces']:,}")
    print(f"Arestas de borda   : {after['boundary_edges']} (antes: {payload['before']['boundary_edges']})")
    print(f"Arestas non-manif. : {after['non_manifold_edges']} (antes: {payload['before']['non_manifold_edges']})")
    print(f"Verts soltos       : {after['loose_vertices']} (antes: {payload['before']['loose_vertices']})")
    if payload.get("notes"):
        print("-" * 72)
        for note in payload["notes"]:
            print(f"  - {note}")
    print("=" * 72)


def _inspect_mesh(obj: Any, bmesh_mod: Any) -> dict[str, Any]:
    bm = bmesh_mod.new()
    try:
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()

        boundary_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
        non_manifold_edges = sum(1 for e in bm.edges if len(e.link_faces) > 2)
        loose_vertices = sum(1 for v in bm.verts if len(v.link_edges) == 0)
        dims = [float(v) for v in obj.dimensions]
        return {
            "vertices": len(bm.verts),
            "faces": len(bm.faces),
            "boundary_edges": boundary_edges,
            "non_manifold_edges": non_manifold_edges,
            "loose_vertices": loose_vertices,
            "dimensions_mm": {
                "x": round(dims[0], 3),
                "y": round(dims[1], 3),
                "z": round(dims[2], 3),
            },
        }
    finally:
        bm.free()


def _import_model(bpy: Any, input_path: Path) -> None:
    ext = input_path.suffix.lower()
    path_str = str(input_path)
    if ext == ".stl":
        if hasattr(bpy.ops.wm, "stl_import"):
            bpy.ops.wm.stl_import(filepath=path_str, global_scale=1.0)
        else:
            bpy.ops.import_mesh.stl(filepath=path_str, global_scale=1.0)
    elif ext == ".obj":
        if hasattr(bpy.ops.wm, "obj_import"):
            bpy.ops.wm.obj_import(filepath=path_str)
        else:
            bpy.ops.import_scene.obj(filepath=path_str)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path_str)
    elif ext == ".ply":
        if hasattr(bpy.ops.wm, "ply_import"):
            bpy.ops.wm.ply_import(filepath=path_str)
        else:
            bpy.ops.import_mesh.ply(filepath=path_str)
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path_str)
    elif ext == ".blend":
        with bpy.data.libraries.load(path_str, link=False) as (data_from, data_to):
            data_to.objects = list(data_from.objects)
        for obj in data_to.objects:
            if obj is not None and obj.type == "MESH":
                bpy.context.collection.objects.link(obj)
    else:
        raise ValueError(f"Extensão não suportada: {ext}")


def _export_stl(bpy: Any, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    path_str = str(output_path)
    if hasattr(bpy.ops.wm, "stl_export"):
        bpy.ops.wm.stl_export(
            filepath=path_str,
            export_selected_objects=True,
            apply_modifiers=True,
            ascii_format=False,
            global_scale=1.0,
        )
    else:
        bpy.ops.export_mesh.stl(
            filepath=path_str,
            use_selection=True,
            use_mesh_modifiers=True,
            ascii=False,
            global_scale=1.0,
        )


def run_blender_pipeline(args: argparse.Namespace) -> int:
    try:
        import bmesh
        import bpy
    except ImportError:
        _emit(
            {
                "status": "missing_blender",
                "message": (
                    "Este script precisa ser executado dentro do Blender (módulo 'bpy' ausente). "
                    "Execute via PowerShell: "
                    'blender --background --python scripts\\prep_malha_blender.py -- "<entrada>" "<saida.stl>" --repair'
                ),
            },
            args.output_json,
        )
        return EXIT_MISSING_BLENDER

    input_path = Path(args.entrada).resolve()
    output_path = Path(args.saida).resolve()

    if not input_path.exists() or not input_path.is_file():
        _emit({"status": "input_error", "message": f"Arquivo de entrada não encontrado: {input_path}"}, args.output_json)
        return EXIT_INPUT_ERROR

    if input_path.suffix.lower() not in SUPPORTED_INPUT_EXTS:
        _emit(
            {
                "status": "input_error",
                "message": f"Extensão não suportada ('{input_path.suffix}'). Use: {', '.join(sorted(SUPPORTED_INPUT_EXTS))}",
            },
            args.output_json,
        )
        return EXIT_INPUT_ERROR

    if output_path.suffix.lower() != ".stl":
        _emit(
            {"status": "input_error", "message": f"O arquivo de saída deve terminar em '.stl' (recebido: '{output_path.suffix}')."},
            args.output_json,
        )
        return EXIT_INPUT_ERROR

    if input_path == output_path:
        _emit(
            {"status": "input_error", "message": "Segurança: o arquivo de saída não pode sobrescrever o arquivo original."},
            args.output_json,
        )
        return EXIT_INPUT_ERROR

    # Limpar cena padrão
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 0.001  # 1 unidade Blender = 1 mm na cena
    scene.unit_settings.length_unit = "MILLIMETERS"

    _import_model(bpy, input_path)

    mesh_objects = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if not mesh_objects:
        _emit({"status": "input_error", "message": "Nenhum objeto de malha encontrado após a importação."}, args.output_json)
        return EXIT_INPUT_ERROR

    # Selecionar e unir múltiplos objetos de malha em um único objeto de trabalho
    bpy.ops.object.select_all(action="DESELECT")
    for obj in mesh_objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_objects[0]
    if len(mesh_objects) > 1:
        bpy.ops.object.join()

    target = bpy.context.view_layer.objects.active
    notes: list[str] = []
    if len(mesh_objects) > 1:
        notes.append(f"{len(mesh_objects)} objetos de malha foram unidos em um único objeto antes da exportação.")

    # Converter unidade informada para milímetros (em cena onde 1 unidade = 1 mm)
    unit_scale = UNIT_TO_MM[args.unit]
    if unit_scale != 1.0:
        target.scale = (target.scale[0] * unit_scale, target.scale[1] * unit_scale, target.scale[2] * unit_scale)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Redimensionamento opcional para altura alvo em Z (mm)
    if args.target_height_mm is not None:
        if args.target_height_mm <= 0:
            _emit({"status": "input_error", "message": "--target-height-mm deve ser maior que zero."}, args.output_json)
            return EXIT_INPUT_ERROR
        current_z = float(target.dimensions.z)
        if current_z <= 0:
            _emit({"status": "input_error", "message": "Altura Z atual do modelo é zero; impossível escalar."}, args.output_json)
            return EXIT_INPUT_ERROR
        factor = args.target_height_mm / current_z
        target.scale = (factor, factor, factor)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        notes.append(f"Modelo escalado proporcionalmente por {factor:.4f}x para Z = {args.target_height_mm:.2f} mm.")

    before_stats = _inspect_mesh(target, bmesh)

    if args.repair:
        bm = bmesh.new()
        try:
            bm.from_mesh(target.data)
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=max(args.merge_distance_mm, 0.0))

            loose_verts = [v for v in bm.verts if len(v.link_edges) == 0]
            if loose_verts:
                bmesh.ops.delete(bm, geom=loose_verts, context="VERTS")

            loose_edges = [e for e in bm.edges if len(e.link_faces) == 0]
            if loose_edges:
                bmesh.ops.delete(bm, geom=loose_edges, context="EDGES")

            bmesh.ops.dissolve_degenerate(bm, dist=max(args.merge_distance_mm, 1e-6), edges=bm.edges[:])

            if args.max_hole_sides > 0:
                boundary = [e for e in bm.edges if len(e.link_faces) == 1]
                if boundary:
                    bmesh.ops.holes_fill(bm, edges=boundary, sides=args.max_hole_sides)

            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            bm.to_mesh(target.data)
            target.data.update()
        finally:
            bm.free()
        notes.append("Limpeza topológica conservadora aplicada (merge, loose, degenerate, fill holes, recalc normals).")

    after_stats = _inspect_mesh(target, bmesh)

    # Garantir seleção exclusiva do objeto preparado e exportar STL binário
    bpy.ops.object.select_all(action="DESELECT")
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    _export_stl(bpy, output_path)

    has_issues = after_stats["boundary_edges"] > 0 or after_stats["non_manifold_edges"] > 0
    if has_issues:
        notes.append(
            "Ainda restam arestas de borda ou non-manifold. Revise manualmente no Blender (3D-Print Toolbox) "
            "ou valide com scripts/validar_stl.py antes de fatiar."
        )
    else:
        notes.append("Próximo passo obrigatório: execute scripts/validar_stl.py no STL exportado antes de fatiar.")

    payload = {
        "status": "issues_remaining" if has_issues else "ok",
        "blender_version": bpy.app.version_string,
        "input_file": str(input_path),
        "output_file": str(output_path),
        "assumed_input_unit": args.unit,
        "unit_scale_to_mm": unit_scale,
        "repair_applied": bool(args.repair),
        "before": before_stats,
        "after": after_stats,
        "notes": notes,
        "exit_code": EXIT_REMAINING_ISSUES if has_issues else EXIT_OK,
    }
    _emit(payload, args.output_json)
    return payload["exit_code"]


def main(raw_argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(extract_script_argv(raw_argv))
    return run_blender_pipeline(args)


if __name__ == "__main__":
    sys.exit(main())
