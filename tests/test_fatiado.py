"""Testes automatizados para ler_fatiado.py, validar_fatiado.py e prep_malha_blender.py."""

from __future__ import annotations

import json
import struct
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import ler_fatiado  # noqa: E402
import prep_malha_blender  # noqa: E402
import validar_fatiado  # noqa: E402


def _pad_bytes(text: str, length: int) -> bytes:
    raw = text.encode("utf-8")[: length - 1]
    return raw + b"\x00" * (length - len(raw))


def build_synthetic_goo(path: Path) -> Path:
    """Constrói um arquivo .goo V3.0 binário válido conforme especificação ELEGOO / UVtools."""
    head = bytearray()
    head += b"V3.0"
    head += ler_fatiado.GOO_MAGIC
    head += _pad_bytes("CHITUBOX One", 32)
    head += _pad_bytes("1.4.1", 24)
    head += _pad_bytes("2026-12-15 00:00:00", 24)
    head += _pad_bytes("ELEGOO Saturn 3 Ultra", 32)
    head += _pad_bytes("LCD", 32)
    head += _pad_bytes("Standard Cinza 0.05mm", 32)
    head += struct.pack(">HHH", 4, 2, 1)  # AA, Grey, Blur
    head += b"\x00" * ler_fatiado.GOO_SMALL_PREVIEW_BYTES
    head += b"\x0d\x0a"
    head += b"\x00" * ler_fatiado.GOO_BIG_PREVIEW_BYTES
    head += b"\x0d\x0a"

    assert len(head) == ler_fatiado.GOO_HEADER_TAIL_OFFSET
    assert ler_fatiado.GOO_HEADER_TAIL_OFFSET + ler_fatiado.GOO_HEADER_TAIL_SIZE == 195477

    tail = struct.pack(
        ler_fatiado.GOO_HEADER_TAIL_FMT,
        600,  # layer_count
        11520,  # res_x
        5120,  # res_y
        True,  # mirror_x
        False,  # mirror_y
        218.88,  # display_w
        122.88,  # display_h
        260.0,  # machine_z
        0.05,  # layer_height
        2.6,  # exposure_time
        1,  # delay_mode (wait time)
        0.0,  # light_off_delay
        0.0,  # bottom_wait_after_cure
        0.0,  # bottom_wait_after_lift
        1.5,  # bottom_wait_before_cure
        0.0,  # wait_after_cure
        0.0,  # wait_after_lift
        1.0,  # wait_before_cure
        28.0,  # bottom_exposure_time
        5,  # bottom_layer_count
        3.0,  # bottom_lift_h1
        65.0,  # bottom_lift_s1
        3.0,  # lift_h1
        90.0,  # lift_s1
        5.5,  # bottom_retract_h1
        180.0,  # bottom_retract_s1
        5.5,  # retract_h1
        180.0,  # retract_s1
        4.0,  # bottom_lift_h2
        180.0,  # bottom_lift_s2
        4.0,  # lift_h2
        240.0,  # lift_s2
        1.5,  # bottom_retract_h2
        65.0,  # bottom_retract_s2
        1.5,  # retract_h2
        65.0,  # retract_s2
        255,  # bottom_light_pwm
        255,  # light_pwm
        False,  # per_layer_settings
        5430,  # print_time_s (1h 30m 30s)
        42500.0,  # volume_mm3 (42.5 mL)
        46.75,  # material_grams
        12.5,  # material_cost
        _pad_bytes("R$", 8),  # currency
        195477,  # layer_def_address
        1,  # grayscale_level
        6,  # transition_layers
    )
    path.write_bytes(bytes(head) + tail)
    return path


def build_synthetic_ctb(path: Path) -> Path:
    """Constrói um arquivo .ctb v4 binário mínimo válido conforme ChituboxFile.cs (UVtools)."""
    print_params_off = ler_fatiado.CTB_HEADER_SIZE
    slicer_off = print_params_off + ler_fatiado.CTB_PRINT_PARAMS_SIZE
    machine_name_bytes = b"ELEGOO Saturn 3 Ultra"
    machine_name_off = slicer_off + ler_fatiado.CTB_SLICER_INFO_SIZE

    header = struct.pack(
        ler_fatiado.CTB_HEADER_FMT,
        0x12FD0106,  # MAGIC_CTBv4
        4,  # version
        218.88,  # bed_x
        122.88,  # bed_y
        260.0,  # bed_z
        0,  # unk1
        0,  # unk2
        35.0,  # total_height
        0.05,  # layer_height
        2.4,  # exposure_s
        30.0,  # bottom_exposure_s
        0.0,  # light_off_delay
        4,  # bottom_layers
        11520,  # res_x
        5120,  # res_y
        0,  # preview_large_off
        0,  # layers_off
        700,  # layer_count
        0,  # preview_small_off
        4800,  # print_time_s
        1,  # projector_type (LCD)
        print_params_off,
        ler_fatiado.CTB_PRINT_PARAMS_SIZE,
        4,  # aa_level
        255,  # light_pwm
        255,  # bottom_light_pwm
        0,  # encryption_key
        slicer_off,
        ler_fatiado.CTB_SLICER_INFO_SIZE,
    )

    print_params = struct.pack(
        ler_fatiado.CTB_PRINT_PARAMS_FMT,
        3.0,  # bottom_lift_h1
        60.0,  # bottom_lift_s1
        3.0,  # lift_h1
        80.0,  # lift_s1
        180.0,  # retract_s1
        25.5,  # volume_ml
        28.1,  # weight_g
        7.5,  # cost
        0.0,  # bottom_light_off
        0.0,  # light_off
        4,  # bottom_layers
        0,
        0,
        0,
        0,
    )

    slicer_info = struct.pack(
        ler_fatiado.CTB_SLICER_INFO_FMT,
        4.0,  # bottom_lift_h2
        180.0,  # bottom_lift_s2
        4.0,  # lift_h2
        220.0,  # lift_s2
        1.5,  # retract_h2
        65.0,  # retract_s2
        0.0,  # rest_after_lift
        machine_name_off,
        len(machine_name_bytes),
        0x0F,  # aa_flag
        0,  # padding u16
        0x40,  # per_layer
        0,  # modified_ts
        4,  # aa_level
        0x01090000,  # sw version 1.9.0
        1.0,  # rest_after_retract
        0.0,  # rest_after_lift2
        5,  # transition_layers
        0,  # pp_v4_addr
        0,
        0,
    )

    path.write_bytes(header + print_params + slicer_info + machine_name_bytes)
    return path


def test_parse_goo_e_gerar_log(tmp_path: Path) -> None:
    goo_file = build_synthetic_goo(tmp_path / "mini_guerreiro.goo")
    logs_dir = tmp_path / "logs"

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "ler_fatiado.py"),
            str(goo_file),
            "--json",
            "--gerar-log",
            "--logs-dir",
            str(logs_dir),
            "--resina",
            "Elegoo ABS-Like 3.0 Cinza",
            "--temperatura",
            "25 °C",
            "--resultado",
            "Sucesso",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)

    assert data["format"] == "goo"
    assert data["machine"]["name"] == "ELEGOO Saturn 3 Ultra"
    assert data["machine"]["resolution_x"] == 11520
    assert data["print_parameters"]["layer_count"] == 600
    assert data["print_parameters"]["normal_exposure_s"] == pytest.approx(2.6, abs=0.001)
    assert data["print_parameters"]["bottom_exposure_s"] == pytest.approx(28.0, abs=0.001)
    assert data["print_parameters"]["transition_layer_count"] == 6
    assert data["print_parameters"]["wait_before_cure_s"] == pytest.approx(1.0, abs=0.001)
    assert data["estimates"]["resin_volume_ml"] == pytest.approx(42.5, abs=0.01)

    generated_log = Path(data["generated_log"])
    assert generated_log.exists()
    content = generated_log.read_text(encoding="utf-8")
    assert "Elegoo ABS-Like 3.0 Cinza" in content
    assert "`2.6 s`" in content
    assert "`42.5 mL" in content


def test_parse_ctb_v4(tmp_path: Path) -> None:
    ctb_file = build_synthetic_ctb(tmp_path / "xp2_teste.ctb")
    meta = ler_fatiado.parse_sliced_file(ctb_file)

    assert meta["format"] == "ctb_v4"
    assert meta["machine"]["name"] == "ELEGOO Saturn 3 Ultra"
    assert meta["print_parameters"]["layer_count"] == 700
    assert meta["print_parameters"]["normal_exposure_s"] == pytest.approx(2.4, abs=0.001)
    assert meta["print_parameters"]["bottom_exposure_s"] == pytest.approx(30.0, abs=0.001)
    assert meta["print_parameters"]["transition_layer_count"] == 5
    assert meta["print_parameters"]["wait_before_cure_s"] == pytest.approx(1.0, abs=0.001)
    assert meta["estimates"]["resin_volume_ml"] == pytest.approx(25.5, abs=0.01)


def test_validar_fatiado_sem_uvtools_retorna_codigo_3_com_cabecalho(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    goo_file = build_synthetic_goo(tmp_path / "peca.goo")
    monkeypatch.setattr(validar_fatiado, "find_uvtools_cmd", lambda _p=None: None)

    from io import StringIO
    from contextlib import redirect_stdout

    buf = StringIO()
    with redirect_stdout(buf):
        rc = validar_fatiado.main([str(goo_file), "--json"])

    assert rc == validar_fatiado.EXIT_MISSING_UVTOOLS
    data = json.loads(buf.getvalue())
    assert data["status"] == "missing_uvtools"
    assert data["header"]["print_parameters"]["normal_exposure_s"] == pytest.approx(2.6, abs=0.001)
    assert "setup_env.ps1" in data["install_hint"]


def test_validar_fatiado_com_mock_uvtools_detecta_ilhas_e_suction_cups(tmp_path: Path) -> None:
    goo_file = build_synthetic_goo(tmp_path / "com_problemas.goo")
    mock_cmd = tmp_path / "mock_uvtools.cmd"
    mock_cmd.write_text(
        "@echo off\r\n"
        "echo Opening file com_problemas.goo: Done in 0.10s\r\n"
        "echo Detecting issues: Done in 0.20s\r\n"
        "echo Issues: 3\r\n"
        "echo SuctionCup, 12-45, 5400px2, {X=100,Y=200,Width=80,Height=80}\r\n"
        "echo Island, 33, 42px2, {X=400,Y=300,Width=8,Height=6}\r\n"
        "echo Island, 88, 12px2, {X=410,Y=310,Width=4,Height=3}\r\n",
        encoding="utf-8",
    )

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "validar_fatiado.py"),
            str(goo_file),
            "--uvtools-path",
            str(mock_cmd),
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 1, proc.stderr
    data = json.loads(proc.stdout)
    assert data["status"] == "issues_found"
    assert data["uvtools"]["total_issues"] == 3
    assert data["uvtools"]["critical_issues_count"] == 3
    assert data["uvtools"]["counts_by_type"] == {"SuctionCup": 1, "Island": 2}


def test_validar_fatiado_com_mock_uvtools_aprovado(tmp_path: Path) -> None:
    goo_file = build_synthetic_goo(tmp_path / "limpo.goo")
    mock_cmd = tmp_path / "mock_uvtools_ok.cmd"
    mock_cmd.write_text(
        "@echo off\r\n"
        "echo Issues: 0\r\n",
        encoding="utf-8",
    )

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "validar_fatiado.py"),
            str(goo_file),
            "--uvtools-path",
            str(mock_cmd),
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["status"] == "ok"
    assert data["uvtools"]["critical_issues_count"] == 0


def test_validar_fatiado_auto_repair_gera_novo_arquivo_e_revalida(tmp_path: Path) -> None:
    goo_file = build_synthetic_goo(tmp_path / "com_ilha.goo")
    repaired_file = tmp_path / "com_ilha_reparado.goo"

    # Mock de UVtoolsCmd em Python embrulhado por .cmd para simular print-issues + run OperationRepairLayers
    mock_py = tmp_path / "mock_uvtools.py"
    mock_py.write_text(
        "import shutil, sys\n"
        "args = sys.argv[1:]\n"
        "if 'run' in args and 'OperationRepairLayers' in args:\n"
        "    in_f = args[args.index('run') + 1]\n"
        "    out_f = args[args.index('-o') + 1]\n"
        "    shutil.copyfile(in_f, out_f)\n"
        "    print('Operation 1: Repair layers: Done in 0.10s')\n"
        "elif 'print-issues' in args:\n"
        "    target = args[args.index('print-issues') + 1]\n"
        "    if '_reparado' in target:\n"
        "        print('Issues: 0')\n"
        "    else:\n"
        "        print('Issues: 1')\n"
        "        print('Island, 22, 18px2, {X=10,Y=20,Width=4,Height=4}')\n",
        encoding="utf-8",
    )
    mock_cmd = tmp_path / "mock_uvtools_repair.cmd"
    mock_cmd.write_text(
        f'@echo off\r\n"{sys.executable}" "{mock_py}" %*\r\n',
        encoding="utf-8",
    )

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "validar_fatiado.py"),
            str(goo_file),
            "--uvtools-path",
            str(mock_cmd),
            "--auto-repair",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["status"] == "ok"
    assert data["uvtools"]["critical_issues_count"] == 1
    assert data["auto_repair"]["executed"] is True
    assert Path(data["auto_repair"]["output_file"]) == repaired_file.resolve()
    assert repaired_file.exists()
    assert data["auto_repair"]["after_issues"]["critical_issues_count"] == 0


def test_prep_malha_blender_fora_do_blender_retorna_codigo_3(tmp_path: Path) -> None:
    assert prep_malha_blender.extract_script_argv(["--background", "--python", "script.py", "--", "a.stl", "b.stl"]) == [
        "a.stl",
        "b.stl",
    ]
    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "prep_malha_blender.py"),
            str(tmp_path / "in.stl"),
            str(tmp_path / "out.stl"),
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 3
    data = json.loads(proc.stdout)
    assert data["status"] == "missing_blender"
