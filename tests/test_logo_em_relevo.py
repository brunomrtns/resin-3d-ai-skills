"""Testes automatizados para o pipeline de logo em relevo (imagem -> heightmap -> STL)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import trimesh

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
SCRIPT_HEIGHTMAP = SCRIPTS_DIR / "imagem_para_heightmap.py"
SCRIPT_STL = SCRIPTS_DIR / "heightmap_para_stl.py"
SCRIPT_VALIDAR = SCRIPTS_DIR / "validar_stl.py"


def run_cli(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def heightmap_sintetico() -> np.ndarray:
    """60x80: fundo 0, retângulo 0.5 com núcleo 1.0 (conteúdo 20x30 px, aspecto 0,667).

    O aspecto é DIFERENTE do quadro (80/60 = 1,333) de propósito: se a máscara
    vazar para o fundo, a escala do emblema muda e o teste detecta.
    """
    h = np.zeros((60, 80), dtype=np.float32)
    h[15:45, 30:50] = 0.5
    h[20:40, 33:47] = 1.0
    return h


def test_imagem_para_heightmap_sem_blender_retorna_3(tmp_path: Path) -> None:
    proc = run_cli(SCRIPT_HEIGHTMAP, str(tmp_path / "logo.jpg"), str(tmp_path / "logo"), "--json")
    assert proc.returncode == 3
    data = json.loads(proc.stdout)
    assert data["status"] == "missing_blender"


def test_imagem_para_heightmap_parser_args() -> None:
    if str(SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_DIR))
    import imagem_para_heightmap as mod  # noqa: E402

    parsed = mod.build_arg_parser().parse_args(["logo.png", "prefixo", "--json"])
    assert parsed.entrada == "logo.png"
    assert parsed.prefixo_saida == "prefixo"
    assert parsed.json is True
    assert parsed.limiar_conteudo == pytest.approx(0.05)


def test_heightmap_para_stl_emblema_estanque_e_valido(tmp_path: Path) -> None:
    npy = tmp_path / "hm.npy"
    np.save(npy, heightmap_sintetico())
    stl = tmp_path / "emblema.stl"

    proc = run_cli(
        SCRIPT_STL,
        str(npy),
        str(stl),
        "--envelope-mm",
        "40,30",
        "--relevo-mm",
        "2",
        "--base-mm",
        "1",
        "--margem-mm",
        "4",
        "--pitch-mm",
        "1.0",
        "--json",
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    data = json.loads(proc.stdout)
    assert data["status"] == "ok"
    assert data["geometria"]["estanque"] is True
    assert data["geometria"]["winding_consistente"] is True
    assert data["geometria"]["volume_ml"] > 0

    mesh = trimesh.load(str(stl))
    assert mesh.is_watertight is True
    assert mesh.is_winding_consistent is True
    assert mesh.volume > 0

    x, y, z = mesh.extents
    # Conteúdo 20x30 px (aspecto 0,667) em envelope 40x30 com margem 4:
    # conteudo 14,67x22 mm -> emblema 22,67x30 mm. Se a máscara vazar para o
    # fundo (aspecto 1,333 do quadro), o emblema pularia para ~35 mm.
    assert x == pytest.approx(22.667, abs=0.8)
    assert y == pytest.approx(30.0, abs=0.5)
    # Núcleo com luminância 1.0 -> t=1 -> z_max = base + relevo = 3 mm.
    assert z == pytest.approx(3.0, abs=0.05)
    # Verso plano no z=0.
    assert mesh.bounds[0][2] == pytest.approx(0.0, abs=1e-6)

    # Validação de ponta a ponta com o validador oficial do repositório.
    val = run_cli(SCRIPT_VALIDAR, str(stl), "--json")
    assert val.returncode == 0, val.stdout + val.stderr
    val_data = json.loads(val.stdout)
    assert val_data["geometry"]["is_watertight"] is True
    assert val_data["geometry"]["self_intersections"]["pairs"] == 0


def test_heightmap_para_stl_suprime_specks_min_area(tmp_path: Path) -> None:
    h = heightmap_sintetico()
    h[4:6, 62:65] = 1.0  # speck 2x3 px (6 px, abaixo de min_area=12)
    npy = tmp_path / "hm_speck.npy"
    np.save(npy, h)
    stl = tmp_path / "emblema_speck.stl"

    proc = run_cli(
        SCRIPT_STL,
        str(npy),
        str(stl),
        "--envelope-mm",
        "40,30",
        "--relevo-mm",
        "2",
        "--base-mm",
        "1",
        "--margem-mm",
        "4",
        "--pitch-mm",
        "1.0",
        "--json",
    )
    assert proc.returncode == 0, proc.stdout
    data = json.loads(proc.stdout)
    mesh = trimesh.load(str(stl))
    x, _, z = mesh.extents
    # O speck de 6 px é descartado: a máscara (e o emblema ~22,67 x 30 mm) fica
    # idêntica ao teste principal. Duas regressões detectáveis: speck mantido
    # (bbox 35x41 px -> emblema ~26,8 mm) ou máscara vazada para o fundo
    # (aspecto 1,333 -> emblema ~35,3 mm).
    assert data["status"] == "ok"
    assert x == pytest.approx(22.667, abs=0.8)
    assert z == pytest.approx(3.0, abs=0.05)


def test_heightmap_para_stl_mascara_ignora_reforco_de_cor(tmp_path: Path) -> None:
    """Regressão: reforço de saturação não pode vazar o fundo para a máscara.

    Pixel quase preto tem "saturação" alta por ruído JPEG (ex. 0,9); somar
    0,12 x 0,9 = 0,108 à luminância 0 superaria o limiar 0,05 e expandiria a
    máscara de conteúdo para o fundo, mudando aspecto e escala do emblema.
    """
    h = np.zeros((60, 80), dtype=np.float32)
    h[15:45, 25:55] = 1.0  # conteúdo quadrado 30x30 px (aspecto 1,0)
    sat = np.zeros_like(h)
    sat[0:10, 0:10] = 0.9  # "saturação" alta em fundo escuro (ruído de cor)
    npy = tmp_path / "hm.npy"
    np.save(npy, h)
    satn = tmp_path / "sat.npy"
    np.save(satn, sat)
    stl = tmp_path / "emblema.stl"

    proc = run_cli(
        SCRIPT_STL,
        str(npy),
        str(stl),
        "--saturacao",
        str(satn),
        "--envelope-mm",
        "40,30",
        "--relevo-mm",
        "2",
        "--base-mm",
        "1",
        "--margem-mm",
        "4",
        "--pitch-mm",
        "1.0",
        "--json",
    )
    assert proc.returncode == 0, proc.stdout
    mesh = trimesh.load(str(stl))
    x, y, z = mesh.extents
    # Máscara correta (luminância pura): conteúdo quadrado 22x22 mm ->
    # emblema 30x30 mm (blob preenche a grade até a borda, com reflect).
    # Com o bug (máscara vazada pelo canto, aspecto ~1,22): x ~33,5 mm.
    assert x == pytest.approx(30.0, abs=0.8)
    assert y == pytest.approx(30.0, abs=0.5)
    assert z == pytest.approx(3.0, abs=0.05)


def test_heightmap_para_stl_erro_entrada_e_argumentos(tmp_path: Path) -> None:
    # Arquivo de entrada inexistente -> código 2 com JSON input_error.
    proc = run_cli(SCRIPT_STL, str(tmp_path / "nao_existe.npy"), str(tmp_path / "a.stl"), "--json")
    assert proc.returncode == 2
    assert json.loads(proc.stdout)["status"] == "input_error"

    # Envelope malformado -> código 2.
    npy = tmp_path / "hm.npy"
    np.save(npy, heightmap_sintetico())
    proc = run_cli(SCRIPT_STL, str(npy), str(tmp_path / "a.stl"), "--envelope-mm", "40", "--json")
    assert proc.returncode == 2
    assert json.loads(proc.stdout)["status"] == "input_error"

    # Relevo abaixo do mínimo físico -> código 2.
    proc = run_cli(SCRIPT_STL, str(npy), str(tmp_path / "a.stl"), "--relevo-mm", "0.1", "--json")
    assert proc.returncode == 2


def test_heightmap_para_stl_heightmap_sem_conteudo(tmp_path: Path) -> None:
    npy = tmp_path / "hm_vazio.npy"
    np.save(npy, np.zeros((60, 80), dtype=np.float32))
    proc = run_cli(SCRIPT_STL, str(npy), str(tmp_path / "a.stl"), "--json")
    assert proc.returncode == 2
    data = json.loads(proc.stdout)
    assert data["status"] == "input_error"
