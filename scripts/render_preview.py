#!/usr/bin/env python3
"""
Gerador de preview padronizado em 2 ou 4 ângulos via Blender headless (Windows 11 nativo, Cycles CPU).

Permite que o usuário ou o agente de IA inspecione visualmente qualquer arquivo
.stl / .obj / .ply / .glb / .fbx (3/4 frontal, 3/4 traseiro e, com --views 4,
perfil lateral e vista inferior de overhangs) antes de decidir orientação,
suportes ou confirmar o resultado de um reparo/edição de malha.

Uso via PowerShell no Windows 11:
  blender --background --python scripts\\render_preview.py -- "C:\\Modelos\\peca.stl" --out-dir "C:\\Temp\\previews"
  blender --background --python scripts\\render_preview.py -- "C:\\Modelos\\peca.stl" --out-dir "C:\\Temp\\previews" --views 4 --json
  blender --background --python scripts\\render_preview.py -- "C:\\Modelos\\peca.stl" --out1 frente.png --out2 tras.png --res 640 --json

Códigos de saída:
  0 -> Imagens PNG geradas com sucesso
  2 -> Erro de arquivo ou argumentos
  3 -> Executado fora do Blender (módulo 'bpy' indisponível)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

EXIT_OK = 0
EXIT_INPUT_ERROR = 2
EXIT_MISSING_BLENDER = 3

SUPPORTED_EXTS = {".stl", ".obj", ".ply", ".glb", ".gltf", ".fbx"}


def extract_script_argv(raw_argv: list[str] | None = None) -> list[str]:
    args = sys.argv[1:] if raw_argv is None else list(raw_argv)
    if "--" in args:
        return args[args.index("--") + 1 :]
    return args


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="render_preview.py",
        description="Renderiza 2 vistas padronizadas (3/4 frontal e 3/4 traseira) em PNG via Blender headless (Cycles CPU).",
    )
    parser.add_argument("entrada", type=str, help="Caminho do modelo 3D (.stl, .obj, .ply, .glb, .fbx).")
    parser.add_argument(
        "--out-dir",
        type=str,
        default=None,
        help="Pasta de saída para gerar '<nome>_frente.png' e '<nome>_tras.png'.",
    )
    parser.add_argument("--out1", type=str, default=None, help="Caminho explícito do PNG da vista 3/4 frontal.")
    parser.add_argument("--out2", type=str, default=None, help="Caminho explícito do PNG da vista 3/4 traseira.")
    parser.add_argument(
        "--views",
        type=int,
        choices=[2, 4],
        default=2,
        help="Número de vistas padronizadas: 2 (frente/trás) ou 4 (+ perfil lateral e vista inferior para overhangs).",
    )
    parser.add_argument("--res", type=int, default=640, help="Resolução quadrada em pixels (padrão: 640).")
    parser.add_argument("--samples", type=int, default=24, help="Amostras Cycles CPU (padrão: 24; rápido e limpo com denoiser).")
    parser.add_argument("--json", action="store_true", dest="output_json", help="Emite saída em JSON.")
    return parser


def _emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    if payload.get("status") != "ok":
        print(payload.get("message", "Erro ao gerar preview."))
        return
    print("=" * 72)
    print("PREVIEW 3D GERADO (BLENDER HEADLESS - CYCLES CPU)")
    print("=" * 72)
    print(f"Modelo  : {payload['input_file']}")
    print(f"Frente  : {payload['outputs']['front_3_4']}")
    print(f"Traseira: {payload['outputs']['back_3_4']}")
    if "side_profile" in payload["outputs"]:
        print(f"Perfil  : {payload['outputs']['side_profile']}")
    if "bottom_overhangs" in payload["outputs"]:
        print(f"Inferior: {payload['outputs']['bottom_overhangs']}")
    print("=" * 72)


def _import_mesh(bpy: Any, path: Path) -> list[Any]:
    ext = path.suffix.lower()
    p = str(path)
    if ext == ".stl":
        if hasattr(bpy.ops.wm, "stl_import"):
            bpy.ops.wm.stl_import(filepath=p)
        else:
            bpy.ops.import_mesh.stl(filepath=p)
    elif ext == ".obj":
        if hasattr(bpy.ops.wm, "obj_import"):
            bpy.ops.wm.obj_import(filepath=p)
        else:
            bpy.ops.import_scene.obj(filepath=p)
    elif ext == ".ply":
        if hasattr(bpy.ops.wm, "ply_import"):
            bpy.ops.wm.ply_import(filepath=p)
        else:
            bpy.ops.import_mesh.ply(filepath=p)
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=p)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=p)
    else:
        raise ValueError(f"Formato não suportado: {ext}")
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not objs:
        raise RuntimeError("Nenhuma malha encontrada no arquivo.")
    return objs


def run_render(args: argparse.Namespace) -> int:
    try:
        import bpy
        from mathutils import Vector
    except ImportError:
        _emit(
            {
                "status": "missing_blender",
                "message": (
                    "Este script precisa rodar dentro do Blender (módulo 'bpy' ausente). "
                    'Execute: blender --background --python scripts\\render_preview.py -- "<modelo.stl>" --out-dir "<pasta>"'
                ),
            },
            args.output_json,
        )
        return EXIT_MISSING_BLENDER

    input_path = Path(args.entrada).resolve()
    if not input_path.exists() or not input_path.is_file():
        _emit({"status": "input_error", "message": f"Arquivo não encontrado: {input_path}"}, args.output_json)
        return EXIT_INPUT_ERROR

    if input_path.suffix.lower() not in SUPPORTED_EXTS:
        _emit(
            {
                "status": "input_error",
                "message": f"Extensão não suportada ('{input_path.suffix}'). Use: {', '.join(sorted(SUPPORTED_EXTS))}",
            },
            args.output_json,
        )
        return EXIT_INPUT_ERROR

    out_dir = Path(args.out_dir).resolve() if args.out_dir else input_path.parent
    if args.out1 and args.out2:
        out1 = Path(args.out1).resolve()
        out2 = Path(args.out2).resolve()
    else:
        out1 = out_dir / f"{input_path.stem}_preview_frente.png"
        out2 = out_dir / f"{input_path.stem}_preview_tras.png"

    view_specs: list[tuple[str, float, float, Path]] = [
        ("front_3_4", 35.0, 25.0, out1),
        ("back_3_4", 145.0, 18.0, out2),
    ]
    if args.views == 4:
        out3 = out_dir / f"{input_path.stem}_preview_perfil.png"
        out4 = out_dir / f"{input_path.stem}_preview_inferior.png"
        view_specs.append(("side_profile", 90.0, 12.0, out3))
        view_specs.append(("bottom_overhangs", 35.0, -35.0, out4))

    for _, _, _, out_path in view_specs:
        out_path.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs = _import_mesh(bpy, input_path)

    # Juntar, normalizar escala para caber no enquadramento padrão e apoiar em Z=0
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Material cinza resina neutro
    mat = bpy.data.materials.new("resin_preview_gray")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        bsdf.inputs["Base Color"].default_value = (0.72, 0.74, 0.78, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.48
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True

    max_dim = max(obj.dimensions)
    scale = 1.6 / max_dim if max_dim > 0 else 1.0
    obj.scale = (scale, scale, scale)
    bpy.ops.object.transform_apply(scale=True)

    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    cx = (min(v.x for v in corners) + max(v.x for v in corners)) / 2.0
    cy = (min(v.y for v in corners) + max(v.y for v in corners)) / 2.0
    zmin = min(v.z for v in corners)
    obj.location = (obj.location.x - cx, obj.location.y - cy, obj.location.z - zmin)
    bpy.context.view_layer.update()

    target_z = max(0.2, float(obj.dimensions.z) / 2.0)
    target = Vector((0.0, 0.0, target_z))

    # Câmera com Track To + iluminação de estúdio (key + rim light)
    cam_data = bpy.data.cameras.new("preview_cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("preview_cam", cam_data)
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    empty = bpy.data.objects.new("preview_target", None)
    empty.location = target
    bpy.context.collection.objects.link(empty)
    con = cam.constraints.new(type="TRACK_TO")
    con.target = empty

    sun_key = bpy.data.lights.new("sun_key", type="SUN")
    sun_key.energy = 3.2
    sun_key_obj = bpy.data.objects.new("sun_key", sun_key)
    sun_key_obj.rotation_euler = (math.radians(45), math.radians(15), math.radians(30))
    bpy.context.collection.objects.link(sun_key_obj)

    sun_fill = bpy.data.lights.new("sun_fill", type="SUN")
    sun_fill.energy = 1.2
    sun_fill_obj = bpy.data.objects.new("sun_fill", sun_fill)
    sun_fill_obj.rotation_euler = (math.radians(55), math.radians(-20), math.radians(-145))
    bpy.context.collection.objects.link(sun_fill_obj)

    world = bpy.data.worlds.new("preview_world")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs[0].default_value = (0.06, 0.06, 0.08, 1.0)
    bpy.context.scene.world = world

    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = max(4, int(args.samples))
    sc.cycles.use_denoising = True
    sc.render.resolution_x = max(128, int(args.res))
    sc.render.resolution_y = max(128, int(args.res))
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"

    radius = 3.4
    outputs: dict[str, str] = {}
    for key, azim_deg, elev_deg, out_file in view_specs:
        az = math.radians(azim_deg)
        el = math.radians(elev_deg)
        cam.location = target + radius * Vector(
            (math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el))
        )
        sc.render.filepath = str(out_file)
        bpy.ops.render.render(write_still=True)
        outputs[key] = str(out_file)

    payload = {
        "status": "ok",
        "blender_version": bpy.app.version_string,
        "input_file": str(input_path),
        "resolution": int(args.res),
        "views": int(args.views),
        "outputs": outputs,
        "exit_code": EXIT_OK,
    }
    _emit(payload, args.output_json)
    return EXIT_OK


def main(raw_argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(extract_script_argv(raw_argv))
    return run_render(args)


if __name__ == "__main__":
    sys.exit(main())
