#!/usr/bin/env python3
"""
Leitor determinístico de cabeçalhos de arquivos fatiados (.goo e .ctb)
e gerador automático de logs em Markdown (sem dependências externas).

Suporta:
- ELEGOO .goo (V3.0, Big-Endian)
- CHITUBOX .ctb / .cbddlp (v2/v3/v4/v5, Little-Endian)

Códigos de saída:
  0 -> Leitura (e geração opcional de log) concluída com sucesso
  2 -> Erro de arquivo, formato inválido ou arquivo truncado

Exemplos no Windows 11 (PowerShell):
  python scripts\\ler_fatiado.py "C:\\Fatiados\\peca.goo"
  python scripts\\ler_fatiado.py "C:\\Fatiados\\peca.ctb" --json
  python scripts\\ler_fatiado.py "C:\\Fatiados\\peca.goo" --gerar-log --resina "Elegoo Standard Cinza" --resultado "Sucesso"
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import struct
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

EXIT_OK = 0
EXIT_INPUT_ERROR = 2

GOO_MAGIC = bytes([0x07, 0x00, 0x00, 0x00, 0x44, 0x4C, 0x50, 0x00])
GOO_SMALL_PREVIEW_BYTES = 116 * 116 * 2  # 26_912
GOO_BIG_PREVIEW_BYTES = 290 * 290 * 2  # 168_200
GOO_HEADER_TAIL_OFFSET = 4 + 8 + 32 + 24 + 24 + 32 + 32 + 32 + 6 + GOO_SMALL_PREVIEW_BYTES + 2 + GOO_BIG_PREVIEW_BYTES + 2
GOO_HEADER_TAIL_FMT = ">IHH??fffffBffffffffIffffffffffffffffHH?Ifff8sIBH"
GOO_HEADER_TAIL_SIZE = struct.calcsize(GOO_HEADER_TAIL_FMT)

CTB_MAGICS = {
    0x12FD0019: "cbddlp",
    0x12FD0086: "ctb",
    0x12FD0106: "ctb_v4",
    0xFF220810: "ctb_v4_gktwo",
}
CTB_HEADER_FMT = "<IIfffIIfffffIIIIIIIIIIIIHHIII"
CTB_HEADER_SIZE = struct.calcsize(CTB_HEADER_FMT)
CTB_PRINT_PARAMS_FMT = "<ffffffffffIIIII"
CTB_PRINT_PARAMS_SIZE = struct.calcsize(CTB_PRINT_PARAMS_FMT)
CTB_SLICER_INFO_FMT = "<fffffffIIBHBI I I f f I I II".replace(" ", "")
CTB_SLICER_INFO_SIZE = struct.calcsize(CTB_SLICER_INFO_FMT)


def _decode_cstr(raw: bytes) -> str:
    return raw.split(b"\x00", 1)[0].decode("utf-8", errors="replace").strip()


def _format_duration(seconds: int | None) -> str:
    if seconds is None or seconds < 0:
        return "Não informado"
    hours, rem = divmod(int(seconds), 3600)
    minutes, secs = divmod(rem, 60)
    if hours > 0:
        return f"{hours}h {minutes:02d}min ({seconds}s)"
    return f"{minutes}min {secs:02d}s ({seconds}s)"


def _slugify(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", text.strip().lower()).strip("-")
    return cleaned or "impressao"


def _round_opt(value: float | None, digits: int = 3) -> float | None:
    if value is None:
        return None
    return round(float(value), digits)


def parse_goo(path: Path) -> dict[str, Any]:
    """Lê o cabeçalho binário de um arquivo ELEGOO .goo (V3.0, Big-Endian)."""
    min_size = GOO_HEADER_TAIL_OFFSET + GOO_HEADER_TAIL_SIZE
    data = path.read_bytes()
    if len(data) < min_size:
        raise ValueError(
            f"Arquivo .goo truncado ou inválido ({len(data)} bytes; mínimo esperado para cabeçalho V3.0: {min_size} bytes)."
        )

    version = _decode_cstr(data[0:4])
    magic = data[4:12]
    if magic != GOO_MAGIC:
        raise ValueError(f"Assinatura mágica .goo inválida: {magic.hex()} (esperado: {GOO_MAGIC.hex()}).")

    software_name = _decode_cstr(data[12:44])
    software_version = _decode_cstr(data[44:68])
    file_create_time = _decode_cstr(data[68:92])
    machine_name = _decode_cstr(data[92:124])
    machine_type = _decode_cstr(data[124:156])
    profile_name = _decode_cstr(data[156:188])
    aa_level, grey_level, blur_level = struct.unpack_from(">HHH", data, 188)

    unpacked = struct.unpack_from(GOO_HEADER_TAIL_FMT, data, GOO_HEADER_TAIL_OFFSET)
    (
        layer_count,
        res_x,
        res_y,
        mirror_x,
        mirror_y,
        display_w,
        display_h,
        machine_z,
        layer_height,
        exposure_time,
        delay_mode,
        light_off_delay,
        bottom_wait_after_cure,
        bottom_wait_after_lift,
        bottom_wait_before_cure,
        wait_after_cure,
        wait_after_lift,
        wait_before_cure,
        bottom_exposure_time,
        bottom_layer_count,
        bottom_lift_h1,
        bottom_lift_s1,
        lift_h1,
        lift_s1,
        bottom_retract_h1,
        bottom_retract_s1,
        retract_h1,
        retract_s1,
        bottom_lift_h2,
        bottom_lift_s2,
        lift_h2,
        lift_s2,
        bottom_retract_h2,
        bottom_retract_s2,
        retract_h2,
        retract_s2,
        bottom_light_pwm,
        light_pwm,
        per_layer_settings,
        print_time_s,
        volume_mm3,
        material_grams,
        material_cost,
        currency_raw,
        layer_def_address,
        grayscale_level,
        transition_layers,
    ) = unpacked

    volume_ml = volume_mm3 / 1000.0 if volume_mm3 > 0 else 0.0

    return {
        "format": "goo",
        "format_version": version,
        "file": str(path.resolve()),
        "file_name": path.name,
        "file_size_bytes": len(data),
        "software": {
            "name": software_name or None,
            "version": software_version or None,
            "profile_name": profile_name or None,
            "created_at": file_create_time or None,
        },
        "machine": {
            "name": machine_name or None,
            "type": machine_type or None,
            "resolution_x": int(res_x),
            "resolution_y": int(res_y),
            "bed_size_mm": {
                "x": _round_opt(display_w, 2),
                "y": _round_opt(display_h, 2),
                "z": _round_opt(machine_z, 2),
            },
            "mirror_x": bool(mirror_x),
            "mirror_y": bool(mirror_y),
        },
        "print_parameters": {
            "layer_count": int(layer_count),
            "layer_height_mm": _round_opt(layer_height, 4),
            "total_height_mm": _round_opt(layer_count * layer_height, 2),
            "bottom_layer_count": int(bottom_layer_count),
            "bottom_exposure_s": _round_opt(bottom_exposure_time, 3),
            "transition_layer_count": int(transition_layers),
            "normal_exposure_s": _round_opt(exposure_time, 3),
            "delay_mode": "wait_time" if delay_mode == 1 else "light_off_delay",
            "light_off_delay_s": _round_opt(light_off_delay, 3),
            "wait_before_cure_s": _round_opt(wait_before_cure, 3),
            "wait_after_cure_s": _round_opt(wait_after_cure, 3),
            "wait_after_lift_s": _round_opt(wait_after_lift, 3),
            "bottom_wait_before_cure_s": _round_opt(bottom_wait_before_cure, 3),
            "lift_distance_mm": [_round_opt(lift_h1, 2), _round_opt(lift_h2, 2)],
            "lift_speed_mm_min": [_round_opt(lift_s1, 1), _round_opt(lift_s2, 1)],
            "bottom_lift_distance_mm": [_round_opt(bottom_lift_h1, 2), _round_opt(bottom_lift_h2, 2)],
            "bottom_lift_speed_mm_min": [_round_opt(bottom_lift_s1, 1), _round_opt(bottom_lift_s2, 1)],
            "retract_distance_mm": [_round_opt(retract_h1, 2), _round_opt(retract_h2, 2)],
            "retract_speed_mm_min": [_round_opt(retract_s1, 1), _round_opt(retract_s2, 1)],
            "anti_aliasing_level": int(aa_level),
            "grey_level": int(grey_level),
            "blur_level": int(blur_level),
            "light_pwm": int(light_pwm),
            "bottom_light_pwm": int(bottom_light_pwm),
            "per_layer_settings": bool(per_layer_settings),
            "grayscale_mode": int(grayscale_level),
        },
        "estimates": {
            "print_time_seconds": int(print_time_s),
            "print_time_human": _format_duration(int(print_time_s)),
            "resin_volume_ml": _round_opt(volume_ml, 3),
            "resin_volume_mm3": _round_opt(volume_mm3, 2),
            "resin_weight_g": _round_opt(material_grams, 2),
            "material_cost": _round_opt(material_cost, 2),
            "currency": _decode_cstr(currency_raw) or None,
        },
        "debug": {
            "layer_def_address": int(layer_def_address),
        },
    }


def _decode_ctb_sw_version(raw: int) -> str:
    major = (raw >> 24) & 0xFF
    minor = (raw >> 16) & 0xFF
    patch = (raw >> 8) & 0xFF
    build = raw & 0xFF
    return f"{major}.{minor}.{patch}.{build}" if build else f"{major}.{minor}.{patch}"


def parse_ctb(path: Path) -> dict[str, Any]:
    """Lê o cabeçalho binário de um arquivo CHITUBOX .ctb/.cbddlp (Little-Endian)."""
    data = path.read_bytes()
    if len(data) < CTB_HEADER_SIZE:
        raise ValueError(
            f"Arquivo .ctb truncado ou inválido ({len(data)} bytes; mínimo esperado: {CTB_HEADER_SIZE} bytes)."
        )

    header = struct.unpack_from(CTB_HEADER_FMT, data, 0)
    (
        magic,
        version,
        bed_x,
        bed_y,
        bed_z,
        _unk1,
        _unk2,
        total_height,
        layer_height,
        exposure_s,
        bottom_exposure_s,
        light_off_delay,
        bottom_layers,
        res_x,
        res_y,
        _preview_large_off,
        _layers_off,
        layer_count,
        _preview_small_off,
        print_time_s,
        projector_type,
        print_params_off,
        print_params_size,
        aa_level,
        light_pwm,
        bottom_light_pwm,
        encryption_key,
        slicer_off,
        slicer_size,
    ) = header

    if magic not in CTB_MAGICS:
        raise ValueError(f"Assinatura mágica .ctb desconhecida: 0x{magic:08X}.")

    bottom_lift_h1 = bottom_lift_s1 = lift_h1 = lift_s1 = retract_s1 = None
    volume_ml = weight_g = cost = None
    if print_params_off > 0 and print_params_off + CTB_PRINT_PARAMS_SIZE <= len(data):
        pp = struct.unpack_from(CTB_PRINT_PARAMS_FMT, data, print_params_off)
        (
            bottom_lift_h1,
            bottom_lift_s1,
            lift_h1,
            lift_s1,
            retract_s1,
            volume_ml,
            weight_g,
            cost,
            _bottom_light_off,
            _pp_light_off,
            _pp_bottom_layers,
            *_pad,
        ) = pp

    bottom_lift_h2 = bottom_lift_s2 = lift_h2 = lift_s2 = retract_h2 = retract_s2 = None
    rest_after_lift = rest_after_retract = None
    transition_layers = None
    machine_name = None
    software_version = None
    slicer_aa_level = aa_level

    if slicer_off > 0 and slicer_off + CTB_SLICER_INFO_SIZE <= len(data):
        si = struct.unpack_from(CTB_SLICER_INFO_FMT, data, slicer_off)
        (
            bottom_lift_h2,
            bottom_lift_s2,
            lift_h2,
            lift_s2,
            retract_h2,
            retract_s2,
            rest_after_lift,
            machine_name_addr,
            machine_name_size,
            _aa_flag,
            _pad_u16,
            _per_layer,
            _mod_ts,
            si_aa_level,
            sw_ver_raw,
            rest_after_retract,
            _rest_after_lift2,
            transition_layers,
            _pp_v4_addr,
            _pad2,
            _pad3,
        ) = si
        if si_aa_level:
            slicer_aa_level = si_aa_level
        if sw_ver_raw:
            software_version = _decode_ctb_sw_version(sw_ver_raw)
        if machine_name_addr > 0 and 0 < machine_name_size <= 256 and machine_name_addr + machine_name_size <= len(data):
            machine_name = _decode_cstr(data[machine_name_addr : machine_name_addr + machine_name_size])

    return {
        "format": CTB_MAGICS[magic],
        "format_version": f"v{version}",
        "file": str(path.resolve()),
        "file_name": path.name,
        "file_size_bytes": len(data),
        "software": {
            "name": "CHITUBOX (ou compatível CTB)",
            "version": software_version,
            "profile_name": None,
            "created_at": None,
        },
        "machine": {
            "name": machine_name,
            "type": "MSLA/LCD" if projector_type == 1 else "DLP/Normal",
            "resolution_x": int(res_x),
            "resolution_y": int(res_y),
            "bed_size_mm": {
                "x": _round_opt(bed_x, 2),
                "y": _round_opt(bed_y, 2),
                "z": _round_opt(bed_z, 2),
            },
            "mirror_x": None,
            "mirror_y": None,
        },
        "print_parameters": {
            "layer_count": int(layer_count),
            "layer_height_mm": _round_opt(layer_height, 4),
            "total_height_mm": _round_opt(total_height if total_height > 0 else layer_count * layer_height, 2),
            "bottom_layer_count": int(bottom_layers),
            "bottom_exposure_s": _round_opt(bottom_exposure_s, 3),
            "transition_layer_count": int(transition_layers) if transition_layers is not None else None,
            "normal_exposure_s": _round_opt(exposure_s, 3),
            "delay_mode": "wait_time" if (rest_after_retract or 0) > 0 else "light_off_delay",
            "light_off_delay_s": _round_opt(light_off_delay, 3),
            "wait_before_cure_s": _round_opt(rest_after_retract, 3),
            "wait_after_cure_s": None,
            "wait_after_lift_s": _round_opt(rest_after_lift, 3),
            "bottom_wait_before_cure_s": None,
            "lift_distance_mm": [_round_opt(lift_h1, 2), _round_opt(lift_h2, 2)],
            "lift_speed_mm_min": [_round_opt(lift_s1, 1), _round_opt(lift_s2, 1)],
            "bottom_lift_distance_mm": [_round_opt(bottom_lift_h1, 2), _round_opt(bottom_lift_h2, 2)],
            "bottom_lift_speed_mm_min": [_round_opt(bottom_lift_s1, 1), _round_opt(bottom_lift_s2, 1)],
            "retract_distance_mm": [None, _round_opt(retract_h2, 2)],
            "retract_speed_mm_min": [_round_opt(retract_s1, 1), _round_opt(retract_s2, 1)],
            "anti_aliasing_level": int(slicer_aa_level),
            "grey_level": None,
            "blur_level": None,
            "light_pwm": int(light_pwm),
            "bottom_light_pwm": int(bottom_light_pwm),
            "per_layer_settings": None,
            "encrypted": bool(encryption_key),
        },
        "estimates": {
            "print_time_seconds": int(print_time_s),
            "print_time_human": _format_duration(int(print_time_s)),
            "resin_volume_ml": _round_opt(volume_ml, 3),
            "resin_volume_mm3": _round_opt(volume_ml * 1000.0, 2) if volume_ml is not None else None,
            "resin_weight_g": _round_opt(weight_g, 2),
            "material_cost": _round_opt(cost, 2),
            "currency": None,
        },
        "debug": {
            "magic_hex": f"0x{magic:08X}",
            "print_params_offset": int(print_params_off),
            "print_params_size": int(print_params_size),
            "slicer_offset": int(slicer_off),
            "slicer_size": int(slicer_size),
        },
    }


def parse_sliced_file(path: Path) -> dict[str, Any]:
    ext = path.suffix.lower()
    if ext == ".goo":
        return parse_goo(path)
    if ext in (".ctb", ".cbddlp"):
        return parse_ctb(path)
    raise ValueError(f"Formato não suportado ('{ext}'). Use arquivos .goo ou .ctb.")


def _fmt_pair(pair: list[float | None], unit: str) -> str:
    vals = [v for v in pair if v is not None]
    if not vals:
        return "Não informado"
    if len(vals) == 2 and vals[1] not in (0, 0.0):
        return f"{vals[0]} + {vals[1]} {unit}"
    return f"{vals[0]} {unit}"


def render_log_markdown(
    metadata: dict[str, Any],
    *,
    date_str: str,
    resina: str,
    temperatura: str,
    pelicula: str,
    resultado: str,
    notas: str,
) -> str:
    p = metadata["print_parameters"]
    m = metadata["machine"]
    s = metadata["software"]
    e = metadata["estimates"]

    slicer_desc = " / ".join(filter(None, [s.get("name"), s.get("version"), s.get("profile_name")])) or "Não informado"
    aa_desc = f"AA={p.get('anti_aliasing_level')}"
    if p.get("grey_level") is not None:
        aa_desc += f" / Grey={p.get('grey_level')}"
    if p.get("blur_level") is not None:
        aa_desc += f" / Blur={p.get('blur_level')}"

    wait_val = p.get("wait_before_cure_s")
    if wait_val is None or wait_val == 0:
        wait_str = f"Light-off: {p.get('light_off_delay_s')} s" if p.get("light_off_delay_s") is not None else "Não informado"
    else:
        wait_str = f"{wait_val} s (antes da cura)"

    vol_str = f"{e['resin_volume_ml']} mL" if e.get("resin_volume_ml") is not None else "Não informado"
    if e.get("resin_weight_g"):
        vol_str += f" (~{e['resin_weight_g']} g)"

    return f"""# Registro Rápido de Impressão — {metadata['file_name']}

> Gerado automaticamente a partir do cabeçalho de `{metadata['file_name']}` via `scripts/ler_fatiado.py`.

## 1. Resumo Rápido (preencher o que faltou)

| Campo | Valor |
| --- | --- |
| **Data** | `{date_str}` |
| **Impressora** | `{m.get('name') or 'Elegoo Saturn 3 Ultra 12K [VERIFICAR]'}` |
| **Arquivo fatiado** | `{metadata['file_name']}` (`{metadata['format']}` {metadata['format_version']}) |
| **Resina utilizada** | `{resina}` |
| **Temperatura ambiente** | `{temperatura}` |
| **Película no tanque** | `{pelicula}` |
| **Resultado geral** | `{resultado}` |

---

## 2. Parâmetros Extraídos Automaticamente do Fatiado

| Parâmetro | Valor |
| --- | --- |
| **Fatiador / Perfil** | `{slicer_desc}` |
| **Resolução / Mesa** | `{m['resolution_x']} × {m['resolution_y']} px` (`{m['bed_size_mm']['x']} × {m['bed_size_mm']['y']} × {m['bed_size_mm']['z']} mm`) |
| **Camadas / Altura total** | `{p['layer_count']} camadas` (`{p['total_height_mm']} mm`) |
| **Altura de camada** | `{p['layer_height_mm']} mm` |
| **Camadas base / Exposição base** | `{p['bottom_layer_count']} camadas` / `{p['bottom_exposure_s']} s` |
| **Camadas de transição** | `{p['transition_layer_count'] if p['transition_layer_count'] is not None else 'Não informado'}` |
| **Exposição normal** | `{p['normal_exposure_s']} s` |
| **Lift Distance** | `{_fmt_pair(p['lift_distance_mm'], 'mm')}` |
| **Lift Speed** | `{_fmt_pair(p['lift_speed_mm_min'], 'mm/min')}` |
| **Retract Speed** | `{_fmt_pair(p['retract_speed_mm_min'], 'mm/min')}` |
| **Repouso / Wait Before Cure** | `{wait_str}` |
| **Anti-Aliasing** | `{aa_desc}` |
| **Volume / Tempo estimado** | `{vol_str}` · `{e['print_time_human']}` |

---

## 3. Observações / Foto / Próximo Ajuste

- **Notas observadas**: {notas}
- **Diagnóstico / ajuste para próxima tentativa**: `[Opcional — preencher se houve falha ou calibração]`
"""


def print_human_report(meta: dict[str, Any]) -> None:
    m = meta["machine"]
    p = meta["print_parameters"]
    e = meta["estimates"]
    s = meta["software"]

    print("=" * 72)
    print(f"METADADOS DO ARQUIVO FATIADO ({meta['format'].upper()} {meta['format_version']})")
    print("=" * 72)
    print(f"Arquivo           : {meta['file']}")
    print(f"Tamanho em disco  : {meta['file_size_bytes']:,} bytes")
    print(f"Maquina           : {m.get('name') or 'Nao informado'} ({m['resolution_x']} x {m['resolution_y']} px)")
    print(
        f"Mesa (X x Y x Z)  : {m['bed_size_mm']['x']} x {m['bed_size_mm']['y']} x {m['bed_size_mm']['z']} mm"
    )
    print(f"Fatiador / Perfil : {s.get('name') or '-'} {s.get('version') or ''} | {s.get('profile_name') or '-'}")
    print("-" * 72)
    print("PARAMETROS DE IMPRESSAO")
    print(f"  Camadas         : {p['layer_count']} ({p['layer_height_mm']} mm/camada | altura ~{p['total_height_mm']} mm)")
    print(f"  Base            : {p['bottom_layer_count']} camadas @ {p['bottom_exposure_s']} s")
    print(f"  Transicao       : {p['transition_layer_count'] if p['transition_layer_count'] is not None else 'Nao informado'}")
    print(f"  Exposicao normal: {p['normal_exposure_s']} s")
    print(f"  Lift Distance   : {_fmt_pair(p['lift_distance_mm'], 'mm')}")
    print(f"  Lift Speed      : {_fmt_pair(p['lift_speed_mm_min'], 'mm/min')}")
    print(f"  Retract Speed   : {_fmt_pair(p['retract_speed_mm_min'], 'mm/min')}")
    print(f"  Wait / Off Delay: wait_before={p['wait_before_cure_s']} s | light_off={p['light_off_delay_s']} s")
    print("-" * 72)
    print("ESTIMATIVAS")
    print(f"  Tempo estimado  : {e['print_time_human']}")
    print(f"  Resina estimada : {e['resin_volume_ml']} mL (peso ~{e['resin_weight_g']} g)")
    print("=" * 72)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ler_fatiado.py",
        description="Extrai parâmetros de impressão de arquivos .goo/.ctb e opcionalmente gera log em Markdown.",
    )
    parser.add_argument("arquivo", type=str, help="Caminho do arquivo fatiado (.goo ou .ctb).")
    parser.add_argument("--json", action="store_true", dest="output_json", help="Imprime metadados em JSON.")
    parser.add_argument(
        "--gerar-log",
        action="store_true",
        help="Cria automaticamente um arquivo de log preenchido em logs/AAAA-MM-DD_<slug>.md.",
    )
    parser.add_argument("--logs-dir", type=str, default="logs", help="Diretório destino dos logs (padrão: logs).")
    parser.add_argument("--slug", type=str, default=None, help="Slug customizado para o nome do arquivo de log.")
    parser.add_argument("--resina", type=str, default="[VERIFICAR]", help="Marca/modelo/cor da resina.")
    parser.add_argument("--temperatura", type=str, default="Não informado", help="Temperatura ambiente (ex.: 24 °C).")
    parser.add_argument("--pelicula", type=str, default="[VERIFICAR]", help="Película instalada (ACF / PFA / FEP).")
    parser.add_argument(
        "--resultado",
        type=str,
        default="Em andamento / Aguardando resultado",
        help="Resultado geral (ex.: Sucesso, Sucesso Parcial, Falha).",
    )
    parser.add_argument("--notas", type=str, default="Nenhuma observação registrada ainda.", help="Observação rápida.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    file_path = Path(args.arquivo)

    if not file_path.exists() or not file_path.is_file():
        payload = {"status": "input_error", "message": f"Arquivo não encontrado: {file_path}"}
        print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
        return EXIT_INPUT_ERROR

    try:
        meta = parse_sliced_file(file_path)
    except Exception as exc:
        payload = {"status": "input_error", "file": str(file_path), "message": f"Erro ao ler cabeçalho: {exc}"}
        print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
        return EXIT_INPUT_ERROR

    log_path_str: str | None = None
    if args.gerar_log:
        today = dt.date.today().isoformat()
        slug = _slugify(args.slug or file_path.stem)
        logs_dir = Path(args.logs_dir)
        logs_dir.mkdir(parents=True, exist_ok=True)
        candidate = logs_dir / f"{today}_{slug}.md"
        counter = 2
        while candidate.exists():
            candidate = logs_dir / f"{today}_{slug}_{counter}.md"
            counter += 1
        md = render_log_markdown(
            meta,
            date_str=today,
            resina=args.resina,
            temperatura=args.temperatura,
            pelicula=args.pelicula,
            resultado=args.resultado,
            notas=args.notas,
        )
        candidate.write_text(md, encoding="utf-8")
        log_path_str = str(candidate.resolve())

    meta["status"] = "ok"
    if log_path_str:
        meta["generated_log"] = log_path_str

    if args.output_json:
        print(json.dumps(meta, ensure_ascii=False, indent=2))
    else:
        print_human_report(meta)
        if log_path_str:
            print(f"Log gerado automaticamente em: {log_path_str}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
