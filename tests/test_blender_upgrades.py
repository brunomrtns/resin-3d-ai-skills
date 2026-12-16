"""Testes unitários para suporte .glb/.gltf em prep_malha_blender e --views 4 em render_preview."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prep_malha_blender as prep  # noqa: E402
import render_preview as preview  # noqa: E402


def test_prep_malha_blender_aceita_glb_e_gltf() -> None:
    assert ".glb" in prep.SUPPORTED_INPUT_EXTS
    assert ".gltf" in prep.SUPPORTED_INPUT_EXTS

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "prep_malha_blender.py"),
            "entrada.glb",
            "saida.stl",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 3
    data = json.loads(proc.stdout)
    assert data["status"] == "missing_blender"


def test_render_preview_suporta_views_4_e_valida_argumento(tmp_path: Path) -> None:
    parser = preview.build_arg_parser()
    parsed = parser.parse_args(["peca.glb", "--out-dir", str(tmp_path), "--views", "4"])
    assert parsed.views == 4

    parsed_default = parser.parse_args(["peca.stl"])
    assert parsed_default.views == 2

    with pytest.raises(SystemExit):
        parser.parse_args(["peca.glb", "--views", "3"])

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "render_preview.py"),
            str(tmp_path / "peca.glb"),
            "--out-dir",
            str(tmp_path),
            "--views",
            "4",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 3
    data = json.loads(proc.stdout)
    assert data["status"] == "missing_blender"
