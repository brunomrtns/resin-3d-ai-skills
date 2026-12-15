#!/usr/bin/env python3
"""
Validador determinístico pós-fatiamento para arquivos .goo e .ctb (resina MSLA).

Combina:
1. Leitura nativa do cabeçalho binário (via scripts/ler_fatiado.py — sem dependências).
2. Detecção camada por camada via UVtoolsCmd.exe (ilhas sem suporte, suction cups,
   resin traps, limites da mesa, altura excedida e camadas vazias).

Códigos de saída:
  0 -> Fatiado aprovado (cabeçalho OK e zero problemas críticos no UVtools)
  1 -> Problemas críticos detectados (ilhas, suction cups, resin traps ou erro de envelope)
  2 -> Erro de entrada/arquivo (.goo/.ctb inexistente ou inválido)
  3 -> UVtoolsCmd não encontrado (cabeçalho ainda é retornado, mas sem análise de camadas)

Exemplos no Windows 11 (PowerShell):
  python scripts\\validar_fatiado.py "C:\\Fatiados\\peca.goo"
  python scripts\\validar_fatiado.py "C:\\Fatiados\\peca.ctb" --json
  python scripts\\validar_fatiado.py "C:\\Fatiados\\peca.goo" --include-overhangs --uvtools-path "C:\\Program Files\\UVtools\\UVtoolsCmd.exe"
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

# Garantir importação local de ler_fatiado.py independente do diretório de execução
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ler_fatiado import parse_sliced_file  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

EXIT_OK = 0
EXIT_ISSUES_FOUND = 1
EXIT_INPUT_ERROR = 2
EXIT_MISSING_UVTOOLS = 3

CRITICAL_ISSUE_TYPES = {
    "Island",
    "SuctionCup",
    "ResinTrap",
    "EmptyLayer",
    "PrintHeight",
}

ISSUE_LINE_RE = re.compile(
    r"^(?P<type>[A-Za-z][A-Za-z0-9_]+),\s*(?P<layer>[^,]+),\s*(?P<area>\d+)\s*px(?P<unit>[^\s,]*),\s*(?P<bbox>.+)$"
)
ISSUES_TOTAL_RE = re.compile(r"^Issues:\s*(\d+)\s*$")


def find_uvtools_cmd(explicit_path: str | None = None) -> Path | None:
    """Localiza UVtoolsCmd no caminho explícito, PATH ou diretórios padrão do Windows 11."""
    if explicit_path:
        p = Path(explicit_path)
        return p if p.exists() and p.is_file() else None

    for name in ("UVtoolsCmd", "UVtoolsCmd.exe"):
        found = shutil.which(name)
        if found:
            return Path(found)

    candidates: list[Path] = []
    for env_var in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        base = os.environ.get(env_var)
        if not base:
            continue
        b = Path(base)
        candidates.extend(
            [
                b / "UVtools" / "UVtoolsCmd.exe",
                b / "Programs" / "UVtools" / "UVtoolsCmd.exe",
            ]
        )

    for candidate in candidates:
        if candidate.exists() and candidate.is_file():
            return candidate
    return None


def parse_uvtools_issues_output(stdout: str, max_samples: int = 20) -> dict[str, Any]:
    """Interpreta a saída padrão de 'UVtoolsCmd print-issues'."""
    counts: Counter[str] = Counter()
    samples: list[dict[str, Any]] = []
    reported_total: int | None = None

    for raw_line in stdout.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        m_total = ISSUES_TOTAL_RE.match(line)
        if m_total:
            reported_total = int(m_total.group(1))
            continue
        m_issue = ISSUE_LINE_RE.match(line)
        if m_issue:
            issue_type = m_issue.group("type")
            counts[issue_type] += 1
            if len(samples) < max_samples:
                samples.append(
                    {
                        "type": issue_type,
                        "layer": m_issue.group("layer").strip(),
                        "area_px": int(m_issue.group("area")),
                        "bbox": m_issue.group("bbox").strip(),
                    }
                )

    total_issues = reported_total if reported_total is not None else sum(counts.values())
    critical_count = sum(v for k, v in counts.items() if k in CRITICAL_ISSUE_TYPES)
    return {
        "total_issues": total_issues,
        "critical_issues_count": critical_count,
        "counts_by_type": dict(counts),
        "top_samples": samples,
    }


def run_uvtools_print_issues(
    uvtools_exe: Path,
    sliced_path: Path,
    *,
    include_overhangs: bool = False,
    group_islands: bool = True,
    timeout_seconds: int = 300,
) -> tuple[dict[str, Any], str]:
    """Executa UVtoolsCmd print-issues e retorna métricas estruturadas."""
    cmd = [
        str(uvtools_exe),
        "--no-progress",
        "print-issues",
        str(sliced_path),
        "-i",  # islands
        "-r",  # resin traps
        "-s",  # suction cups
        "-t",  # touching bounds
        "-p",  # print height
        "-e",  # empty layers
        "--sort-area",
    ]
    if include_overhangs:
        cmd.append("-o")
    if group_islands:
        cmd.append("--group-islands")

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_seconds,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"UVtoolsCmd retornou código {proc.returncode}. stderr: {proc.stderr.strip() or '(vazio)'}"
        )

    parsed = parse_uvtools_issues_output(proc.stdout)
    parsed["uvtools_executable"] = str(uvtools_exe)
    parsed["command"] = cmd
    return parsed, proc.stdout


def run_uvtools_auto_repair(
    uvtools_exe: Path,
    sliced_path: Path,
    output_path: Path,
    *,
    timeout_seconds: int = 300,
) -> dict[str, Any]:
    """Executa UVtoolsCmd run OperationRepairLayers para corrigir ilhas/ventosas sem sobrescrever o original."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(uvtools_exe),
        "--no-progress",
        "run",
        str(sliced_path),
        "OperationRepairLayers",
        "-o",
        str(output_path),
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_seconds,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"UVtoolsCmd OperationRepairLayers retornou código {proc.returncode}. "
            f"stderr: {proc.stderr.strip() or '(vazio)'}"
        )
    return {
        "executed": True,
        "output_file": str(output_path),
        "command": cmd,
        "stdout_tail": proc.stdout.strip().splitlines()[-8:],
    }


def header_sanity_warnings(meta: dict[str, Any]) -> list[str]:
    warnings: list[str] = []
    p = meta["print_parameters"]
    if (p.get("normal_exposure_s") or 0) <= 0:
        warnings.append("Exposição normal zerada ou não detectada no cabeçalho.")
    if (p.get("bottom_exposure_s") or 0) <= 0:
        warnings.append("Exposição base zerada ou não detectada no cabeçalho.")
    if (p.get("layer_height_mm") or 0) <= 0 or (p.get("layer_height_mm") or 0) > 0.2:
        warnings.append(f"Altura de camada atípica para MSLA: {p.get('layer_height_mm')} mm.")
    if (p.get("layer_count") or 0) <= 0:
        warnings.append("Total de camadas zerado no cabeçalho.")
    if (p.get("wait_before_cure_s") or 0) == 0 and (p.get("light_off_delay_s") or 0) == 0:
        warnings.append(
            "Tempo de repouso antes da cura (Wait Before Print / Rest Time After Retract) está em 0s; "
            "para peças médias/grandes ou resinas viscosas, considere 0.5s–1.5s."
        )
    return warnings


def print_human_report(report: dict[str, Any]) -> None:
    status = report.get("status")
    print("=" * 72)
    print("RELATORIO DE VALIDACAO POS-FATIAMENTO (.GOO / .CTB)")
    print("=" * 72)
    if status == "input_error":
        print(report.get("message", "Erro de entrada."))
        print("=" * 72)
        return

    meta = report["header"]
    p = meta["print_parameters"]
    e = meta["estimates"]
    print(f"Arquivo           : {meta['file']}")
    print(f"Formato           : {meta['format'].upper()} ({meta['format_version']})")
    print(f"Camadas / Altura  : {p['layer_count']} x {p['layer_height_mm']} mm (total ~{p['total_height_mm']} mm)")
    print(f"Exposicao         : Normal {p['normal_exposure_s']} s | Base {p['bottom_layer_count']}x @ {p['bottom_exposure_s']} s")
    print(f"Estimativas       : {e['resin_volume_ml']} mL | {e['print_time_human']}")
    print("-" * 72)

    if status == "missing_uvtools":
        print("UVtoolsCmd        : NAO ENCONTRADO (analise de ilhas/suction cups nao executada)")
        print(f"Como instalar     : {report['install_hint']}")
    else:
        uv = report["uvtools"]
        veredito = (
            "APROVADO (SEM PROBLEMAS CRITICOS)"
            if status == "ok"
            else "REPROVADO / REVISAR ANTES DE IMPRIMIR"
        )
        print(f"Veredito UVtools  : {veredito}")
        print(f"Total de alertas  : {uv['total_issues']} (criticos: {uv['critical_issues_count']})")
        if uv["counts_by_type"]:
            for k, v in sorted(uv["counts_by_type"].items()):
                tag = "[CRITICO]" if k in CRITICAL_ISSUE_TYPES else "[ALERTA] "
                print(f"  {tag} {k}: {v}")
        if uv["top_samples"]:
            print("-" * 72)
            print("PRINCIPAIS OCORRENCIAS (ordenadas por area)")
            for item in uv["top_samples"][:10]:
                print(f"  - {item['type']} | camada {item['layer']} | {item['area_px']} px | {item['bbox']}")

    if report.get("auto_repair"):
        ar = report["auto_repair"]
        print("-" * 72)
        print("AUTO-REPARO UVTOOLS (OperationRepairLayers)")
        print(f"  Arquivo reparado  : {ar['output_file']}")
        after = ar.get("after_issues")
        if after is not None:
            print(
                f"  Apos reparo       : {after['total_issues']} alertas "
                f"(criticos: {after['critical_issues_count']})"
            )

    if report.get("warnings"):
        print("-" * 72)
        print("ALERTAS DE CABECALHO")
        for w in report["warnings"]:
            print(f"  [ALERTA] {w}")

    print("=" * 72)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="validar_fatiado.py",
        description="Valida arquivos fatiados .goo/.ctb (cabeçalho nativo + UVtoolsCmd para ilhas, suction cups e resin traps).",
    )
    parser.add_argument("arquivo", type=str, help="Caminho do arquivo fatiado (.goo ou .ctb).")
    parser.add_argument(
        "--uvtools-path",
        type=str,
        default=None,
        help="Opcional: caminho explícito para UVtoolsCmd.exe.",
    )
    parser.add_argument(
        "--include-overhangs",
        action="store_true",
        help="Inclui detecção de overhangs no UVtoolsCmd (pode gerar mais avisos em miniaturas).",
    )
    parser.add_argument(
        "--auto-repair",
        action="store_true",
        help=(
            "Se houver problemas críticos, executa automaticamente 'UVtoolsCmd run OperationRepairLayers' "
            "salvando um novo arquivo ('<nome>_reparado.<ext>') e revalida em seguida."
        ),
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Opcional: caminho de saída para --auto-repair (nunca sobrescreve o original).",
    )
    parser.add_argument("--json", action="store_true", dest="output_json", help="Emite relatório completo em JSON.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    sliced_path = Path(args.arquivo)

    if not sliced_path.exists() or not sliced_path.is_file():
        payload = {"status": "input_error", "message": f"Arquivo não encontrado: {sliced_path}"}
        print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
        return EXIT_INPUT_ERROR

    try:
        header_meta = parse_sliced_file(sliced_path)
    except Exception as exc:
        payload = {"status": "input_error", "file": str(sliced_path), "message": f"Falha ao ler arquivo fatiado: {exc}"}
        print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
        return EXIT_INPUT_ERROR

    warnings = header_sanity_warnings(header_meta)
    uvtools_exe = find_uvtools_cmd(args.uvtools_path)

    if uvtools_exe is None:
        report: dict[str, Any] = {
            "status": "missing_uvtools",
            "header": header_meta,
            "uvtools": None,
            "warnings": warnings,
            "install_hint": (
                "Rode '.\\scripts\\setup_env.ps1 -InstallUVtools' (winget install --id sn4k3.UVtools -e) "
                "ou baixe em https://github.com/sn4k3/UVtools/releases"
            ),
            "exit_code": EXIT_MISSING_UVTOOLS,
        }
        if args.output_json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print_human_report(report)
        return EXIT_MISSING_UVTOOLS

    try:
        uv_result, _raw = run_uvtools_print_issues(
            uvtools_exe,
            sliced_path,
            include_overhangs=args.include_overhangs,
        )
    except Exception as exc:
        payload = {"status": "input_error", "file": str(sliced_path), "message": f"Erro ao executar UVtoolsCmd: {exc}"}
        print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
        return EXIT_INPUT_ERROR

    has_critical = uv_result["critical_issues_count"] > 0
    auto_repair_info: dict[str, Any] | None = None

    if args.auto_repair and has_critical:
        default_out = sliced_path.with_name(f"{sliced_path.stem}_reparado{sliced_path.suffix}")
        repair_out = Path(args.output).resolve() if args.output else default_out.resolve()
        if repair_out == sliced_path.resolve():
            payload = {
                "status": "input_error",
                "message": "Segurança: --output em --auto-repair não pode sobrescrever o arquivo original.",
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
            return EXIT_INPUT_ERROR
        try:
            auto_repair_info = run_uvtools_auto_repair(uvtools_exe, sliced_path, repair_out)
            if repair_out.exists():
                after_issues, _ = run_uvtools_print_issues(
                    uvtools_exe,
                    repair_out,
                    include_overhangs=args.include_overhangs,
                )
                auto_repair_info["after_issues"] = after_issues
                has_critical = after_issues["critical_issues_count"] > 0
        except Exception as exc:
            payload = {
                "status": "input_error",
                "file": str(sliced_path),
                "message": f"Erro no auto-reparo UVtoolsCmd: {exc}",
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2) if args.output_json else payload["message"])
            return EXIT_INPUT_ERROR

    exit_code = EXIT_ISSUES_FOUND if has_critical else EXIT_OK
    report = {
        "status": "issues_found" if has_critical else "ok",
        "header": header_meta,
        "uvtools": uv_result,
        "auto_repair": auto_repair_info,
        "warnings": warnings,
        "exit_code": exit_code,
    }
    if args.output_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_human_report(report)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
