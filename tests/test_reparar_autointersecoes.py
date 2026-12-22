"""Testes automatizados para scripts/reparar_autointersecoes.py (self-union booleana manifold3d)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import trimesh

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"

# Reaproveita a mesma rotina determinística de autointerseções do validar_stl.py
sys.path.insert(0, str(SCRIPTS_DIR))
from validar_stl import detect_self_intersections  # noqa: E402


def _mesh_with_pairs(path: Path) -> trimesh.Trimesh:
    mesh = trimesh.load(str(path), force="mesh", process=True)
    mesh.merge_vertices()
    return mesh


def test_reparar_autointersecoes_zera_cruzamentos_preservando_volume(tmp_path: Path) -> None:
    in_stl = tmp_path / "cruzado.stl"
    out_stl = tmp_path / "unificado.stl"

    # Dois cubos de 10 mm que se atravessam (faces cruzam de verdade)
    box1 = trimesh.creation.box(extents=(10.0, 10.0, 10.0))
    box2 = trimesh.creation.box(extents=(10.0, 10.0, 10.0))
    box2.apply_translation((8.0, 5.0, 0.0))
    combined = trimesh.util.concatenate([box1, box2])
    combined.export(in_stl)

    # Sanity: a entrada realmente possui autointerseções
    src = _mesh_with_pairs(in_stl)
    assert detect_self_intersections(src.vertices, src.faces)["pairs"] > 0

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "reparar_autointersecoes.py"),
            str(in_stl),
            str(out_stl),
            "--verificar",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)

    assert data["status"] == "ok"
    assert data["after"]["is_watertight"] is True
    assert data["pairs_before"] > 0
    assert data["pairs_after"] == 0

    # A saída também passa na checagem independente (via validar_stl.py)
    out = _mesh_with_pairs(out_stl)
    assert out.is_watertight
    assert detect_self_intersections(out.vertices, out.faces)["pairs"] == 0

    # Uniao booleana de 2 cubos de 1 mL com overlap de 100 mm^3 -> 1.9 mL
    assert out.volume / 1000.0 == pytest.approx(1.9, abs=0.01)
    assert out.extents[0] == pytest.approx(18.0, abs=0.1)
    assert out_stl.exists()


def test_reparar_autointersecoes_recusa_sobrescrever_entrada(tmp_path: Path) -> None:
    in_stl = tmp_path / "cubo.stl"
    trimesh.creation.box(extents=(5.0, 5.0, 5.0)).export(in_stl)

    proc = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "reparar_autointersecoes.py"), str(in_stl), str(in_stl)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 2


def test_reparar_autointersecoes_remove_geometria_interna_redundante(tmp_path: Path) -> None:
    """Membrana fechada enterrada dentro do sólido (watertight, winding ok) é descartada
    e a superfície externa sai idêntica (o artefato real do M4: ~1 mi de faces internas)."""
    in_stl = tmp_path / "com_membrana_interna.stl"
    out_stl = tmp_path / "sem_membrana_interna.stl"

    outer = trimesh.creation.box(extents=(20.0, 20.0, 20.0))
    membrane = trimesh.creation.box(extents=(5.0, 5.0, 0.04))  # placa interna redundante
    membrane.apply_translation((0.0, 0.0, 0.0))  # enterrada no centro do cubo
    combined = trimesh.util.concatenate([outer, membrane])
    combined.export(in_stl)

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "reparar_autointersecoes.py"),
            str(in_stl),
            str(out_stl),
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["status"] == "ok"
    assert data["after"]["is_watertight"] is True
    assert data["after"]["faces"] < data["before"]["faces"]  # membrana interna descartada

    out = _mesh_with_pairs(out_stl)
    assert out.is_watertight
    assert detect_self_intersections(out.vertices, out.faces)["pairs"] == 0
    # Superficie externa preservada: o cubo de 20 mm continua medindo 20 mm e ~8 mL
    assert out.extents[0] == pytest.approx(20.0, abs=0.1)
    assert out.volume / 1000.0 == pytest.approx(8.0, abs=0.05)
    assert out_stl.exists()
