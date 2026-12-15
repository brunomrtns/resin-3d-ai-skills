"""Testes automatizados para scripts/reparar_stl.py, scripts/render_preview.py e raycast de espessura."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import trimesh

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"


def test_validar_stl_detecta_peca_fina_por_raycast(tmp_path: Path) -> None:
    thin_stl = tmp_path / "placa_fina.stl"
    # Placa 30 x 30 x 0.6 mm (muito fina para resina < 1.2 mm)
    plate = trimesh.creation.box(extents=(30.0, 30.0, 0.6))
    plate.export(thin_stl)

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "validar_stl.py"),
            str(thin_stl),
            "--check-thickness",
            "--min-thickness-mm",
            "1.2",
            "--thickness-samples",
            "300",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    tc = data["thickness_check"]
    assert tc["available"] is True
    assert tc["pct5_mm"] == pytest.approx(0.6, abs=0.05)
    assert any("Espessura fina detectada" in w for w in data["warnings"])


def test_reparar_stl_fecha_buraco_e_descarta_fragmento_ruido(tmp_path: Path) -> None:
    broken_stl = tmp_path / "quebrado.stl"
    fixed_stl = tmp_path / "reparado.stl"

    # Esfera principal com buraco (2 faces removidas) + fragmento pequeno de 12 faces (ruído)
    sphere = trimesh.creation.icosphere(subdivisions=3, radius=15.0)
    open_sphere = trimesh.Trimesh(vertices=sphere.vertices, faces=sphere.faces[:-2], process=False)
    noise = trimesh.creation.box(extents=(1.0, 1.0, 1.0))
    noise.apply_translation((40.0, 0.0, 0.0))
    combined = trimesh.util.concatenate([open_sphere, noise])
    combined.export(broken_stl)

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "reparar_stl.py"),
            str(broken_stl),
            str(fixed_stl),
            "--min-comp-faces",
            "100",
            "--target-height-mm",
            "60",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)

    assert data["status"] == "ok"
    assert data["components_kept"] == 1
    assert data["components_dropped"] == 1
    assert data["before"]["is_watertight"] is False
    assert data["after"]["is_watertight"] is True
    assert data["after"]["dimensions_mm"]["z"] == pytest.approx(60.0, abs=0.5)
    assert fixed_stl.exists()


def test_reparar_stl_oco_e_dreno_em_peca_geometrica_leve(tmp_path: Path) -> None:
    solid_stl = tmp_path / "cubo_30mm.stl"
    hollow_stl = tmp_path / "cubo_oco.stl"
    box = trimesh.creation.box(extents=(30.0, 30.0, 30.0))
    box.export(solid_stl)

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "reparar_stl.py"),
            str(solid_stl),
            str(hollow_stl),
            "--min-comp-faces",
            "4",
            "--hollow-wall-mm",
            "3.0",
            "--drain-hole-mm",
            "4.0",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)

    assert data["status"] == "ok"
    assert data["hollow"]["applied"] is True
    assert data["after"]["is_watertight"] is True
    # Volume sólido era 27 mL; oco com parede de 3 mm deve ser bem menor (~13 mL)
    assert data["after"]["volume_ml"] < 18.0
    assert data["after"]["volume_ml"] > 8.0


def test_render_preview_fora_do_blender_retorna_codigo_3(tmp_path: Path) -> None:
    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "render_preview.py"),
            str(tmp_path / "peca.stl"),
            "--out-dir",
            str(tmp_path),
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 3
    data = json.loads(proc.stdout)
    assert data["status"] == "missing_blender"
