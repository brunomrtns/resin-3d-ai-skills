"""Testes automatizados para scripts/validar_stl.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import trimesh

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "validar_stl.py"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def test_box_valida_e_volume_exato(tmp_path: Path) -> None:
    stl_file = tmp_path / "cubo_20mm.stl"
    mesh = trimesh.creation.box(extents=(20.0, 20.0, 20.0))
    mesh.export(stl_file)

    proc = run_cli(str(stl_file), "--build-volume", "218.88,122.88,260", "--json")
    assert proc.returncode == 0, proc.stderr

    data = json.loads(proc.stdout)
    assert data["status"] == "ok"
    assert data["geometry"]["is_watertight"] is True
    assert data["geometry"]["normals_inverted"] is False
    assert data["geometry"]["self_intersections"]["checked"] is True
    assert data["geometry"]["self_intersections"]["pairs"] == 0
    assert data["volume"]["reliable"] is True
    assert data["volume"]["ml"] == pytest.approx(8.0, abs=0.01)
    assert data["build_volume_check"]["fits_current_orientation"] is True
    assert data["build_volume_check"]["fits_with_axis_rotation"] is True


def test_build_volume_bug_comparacao_elemento_a_elemento(tmp_path: Path) -> None:
    """Regressão: peça 10x50x300 mm NÃO cabe em 218.88x122.88x260 mm."""
    stl_file = tmp_path / "barra_300mm.stl"
    mesh = trimesh.creation.box(extents=(10.0, 50.0, 300.0))
    mesh.export(stl_file)

    proc = run_cli(str(stl_file), "--build-volume", "218.88,122.88,260", "--json")
    assert proc.returncode == 0
    data = json.loads(proc.stdout)

    assert data["build_volume_check"]["fits_current_orientation"] is False
    assert data["build_volume_check"]["fits_with_axis_rotation"] is False
    assert any("excedem o volume útil" in w for w in data["warnings"])


def test_build_volume_cabe_apenas_rotacionado(tmp_path: Path) -> None:
    """Peça 250x100x50 mm não cabe em X (218.88), mas cabe rotacionada para Z (260)."""
    stl_file = tmp_path / "peca_rotacionavel.stl"
    mesh = trimesh.creation.box(extents=(250.0, 100.0, 50.0))
    mesh.export(stl_file)

    proc = run_cli(str(stl_file), "--build-volume", "218.88,122.88,260", "--json")
    assert proc.returncode == 0
    data = json.loads(proc.stdout)

    assert data["build_volume_check"]["fits_current_orientation"] is False
    assert data["build_volume_check"]["fits_with_axis_rotation"] is True


def test_malha_aberta_nao_dispara_falso_positivo_normais_invertidas(tmp_path: Path) -> None:
    """Malha aberta (sem uma face) deve falhar watertight/boundary, mas não normals_inverted."""
    stl_file = tmp_path / "cubo_aberto.stl"
    box = trimesh.creation.box(extents=(20.0, 20.0, 20.0))
    # Remove 2 faces e inverte winding artificialmente para forçar volume negativo em malha aberta
    open_faces = box.faces[:-2][:, ::-1]
    open_mesh = trimesh.Trimesh(vertices=box.vertices, faces=open_faces, process=False)
    open_mesh.export(stl_file)

    proc = run_cli(str(stl_file), "--json")
    assert proc.returncode == 1
    data = json.loads(proc.stdout)

    assert data["geometry"]["is_watertight"] is False
    assert data["geometry"]["boundary_edges"] > 0
    assert data["geometry"]["normals_inverted"] is False
    assert data["volume"]["reliable"] is False


def test_malha_fechada_com_normais_invertidas(tmp_path: Path) -> None:
    stl_file = tmp_path / "cubo_invertido.stl"
    box = trimesh.creation.box(extents=(20.0, 20.0, 20.0))
    inverted = trimesh.Trimesh(vertices=box.vertices, faces=box.faces[:, ::-1], process=False)
    inverted.export(stl_file)

    proc = run_cli(str(stl_file), "--json")
    assert proc.returncode == 1
    data = json.loads(proc.stdout)

    assert data["geometry"]["is_watertight"] is True
    assert data["geometry"]["normals_inverted"] is True
    assert any("normais da malha provavelmente estão invertidas" in c for c in data["critical_issues"])


def test_multiplos_corpos_desconexos_sem_scipy(tmp_path: Path) -> None:
    stl_file = tmp_path / "dois_cubos.stl"
    box1 = trimesh.creation.box(extents=(10.0, 10.0, 10.0))
    box2 = trimesh.creation.box(extents=(10.0, 10.0, 10.0))
    box2.apply_translation((30.0, 0.0, 0.0))
    combined = trimesh.util.concatenate([box1, box2])
    combined.export(stl_file)

    proc = run_cli(str(stl_file), "--json")
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)

    assert data["geometry"]["body_count"] == 2
    assert any("2 componentes desconexos" in w for w in data["warnings"])


def test_autointersecao_reprova_malha(tmp_path: Path) -> None:
    """Duas caixas sobrepostas: cada casca é fechada, mas as superfícies se cruzam."""
    stl_file = tmp_path / "caixas_sobrepostas.stl"
    box1 = trimesh.creation.box(extents=(10.0, 10.0, 10.0))
    box2 = trimesh.creation.box(extents=(10.0, 10.0, 10.0))
    box2.apply_translation((5.0, 0.0, 0.0))
    combined = trimesh.util.concatenate([box1, box2])
    combined.export(stl_file)

    proc = run_cli(str(stl_file), "--json")
    assert proc.returncode == 1, proc.stderr
    data = json.loads(proc.stdout)

    si = data["geometry"]["self_intersections"]
    assert si["checked"] is True
    assert si["pairs"] > 0
    assert any("autointerseções" in c for c in data["critical_issues"])

    skipped = run_cli(str(stl_file), "--skip-self-intersections", "--json")
    assert skipped.returncode == 0, skipped.stderr
    skip_data = json.loads(skipped.stdout)
    assert skip_data["geometry"]["self_intersections"]["checked"] is False
    assert skip_data["geometry"]["self_intersections"]["pairs"] is None
