#!/usr/bin/env python3
"""
Script determinístico para converter uma imagem (logo/foto) em heightmap (.npy)
para geração posterior de relevo físico 3D em resina MSLA.

Etapa 1 do pipeline de "logo em relevo":
    imagem (jpg/png)  ->  [este script, no Blender]  ->  <prefixo>_heightmap.npy + <prefixo>_saturacao.npy + <prefixo>_relatorio.json
    ->  scripts/heightmap_para_stl.py  ->  STL estanque pronto para validar e fatiar.

O Blender decodifica o JPEG/PNG nativamente (sem depender de Pillow no .venv) e
fornece numpy embutido. A saída guarda:
  - luminância normalizada 0-1 (sRGB perceituai, linha 0 = base da imagem);
  - saturação 0-1 (para reforço opcional de cor no script seguinte);
  - relatório JSON com dimensões, percentis e caixa delimitadora do conteúdo.

Uso via Blender CLI (PowerShell):
  blender --background --python scripts\\imagem_para_heightmap.py -- "C:\\Downloads\\logo.jpg" "C:\\Downloads\\logo" --json

Códigos de saída:
  0 -> Heightmap e relatório gravados com sucesso
  1 -> Conteúdo não detectado (imagem vazia/quase toda uniforme)
  2 -> Erro de argumentos ou falha ao carregar a imagem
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
EXIT_EMPTY_CONTENT = 1
EXIT_INPUT_ERROR = 2
EXIT_MISSING_BLENDER = 3

# Limiar de luminância para estimar a área de conteúdo no relatório (informativo).
LIMIAR_CONTEUDO_PADRAO = 0.05


def extract_script_argv(raw_argv: list[str] | None = None) -> list[str]:
    """Retorna apenas os argumentos após '--' quando chamado pelo Blender."""
    args = sys.argv[1:] if raw_argv is None else list(raw_argv)
    if "--" in args:
        return args[args.index("--") + 1 :]
    return args


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="imagem_para_heightmap.py",
        description=(
            "Converte imagem (logo/foto) em heightmap .npy (luminância) + saturação .npy "
            "para geração de relevo físico via scripts/heightmap_para_stl.py. "
            "Executar dentro do Blender (--background --python)."
        ),
    )
    parser.add_argument(
        "entrada",
        type=str,
        help="Caminho da imagem de entrada (.jpg/.jpeg/.png).",
    )
    parser.add_argument(
        "prefixo_saida",
        type=str,
        help=(
            "Prefixo dos arquivos de saída: grava <prefixo>_heightmap.npy, "
            "<prefixo>_saturacao.npy e <prefixo>_relatorio.json (nunca sobrescreve a entrada)."
        ),
    )
    parser.add_argument(
        "--limiar-conteudo",
        type=float,
        default=LIMIAR_CONTEUDO_PADRAO,
        help="Limiar de luminância (0-1) para estimar a caixa do conteúdo no relatório (padrão: 0.05).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emite apenas o relatório JSON no stdout.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(extract_script_argv(argv))

    def emit(payload: dict[str, Any], exit_code: int) -> int:
        print(json.dumps(payload, ensure_ascii=False))
        return exit_code

    entrada = Path(args.entrada)
    prefixo = Path(args.prefixo_saida)

    try:
        import bpy  # noqa: PLC0415
        import numpy as np  # noqa: PLC0415
    except ImportError as exc:
        return emit(
            {
                "status": "missing_blender",
                "message": (
                    "Este script precisa do Python do Blender. Execute via: "
                    "blender --background --python scripts\\imagem_para_heightmap.py -- "
                    "<imagem> <prefixo_saida>"
                ),
                "error": str(exc),
            },
            EXIT_MISSING_BLENDER,
        )

    if not entrada.is_file():
        return emit(
            {"status": "input_error", "message": f"Imagem não encontrada: {entrada}"},
            EXIT_INPUT_ERROR,
        )
    if entrada.suffix.lower() not in {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}:
        return emit(
            {
                "status": "input_error",
                "message": f"Extensão não suportada (use jpg/png/bmp/tif): {entrada.suffix}",
            },
            EXIT_INPUT_ERROR,
        )

    prefixo.parent.mkdir(parents=True, exist_ok=True)

    try:
        imagem = bpy.data.images.load(str(entrada))
    except RuntimeError as exc:
        return emit(
            {"status": "input_error", "message": f"Falha ao carregar imagem: {exc}"},
            EXIT_INPUT_ERROR,
        )

    largura, altura = imagem.size
    pixels = np.array(imagem.pixels[:], dtype=np.float32).reshape(altura, largura, 4)
    bpy.data.images.remove(imagem)

    rgb = np.clip(pixels[:, :, :3], 0.0, 1.0)
    alfa = pixels[:, :, 3]
    # Transparência (PNG) conta como fundo: zera a luminância.
    rgb = rgb * (alfa >= 0.5).astype(np.float32)[:, :, None]

    # Luminância Rec. 709 nos valores sRGB armazenados (percepção de brilho).
    luminancia = (
        0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]
    ).astype(np.float32)

    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    # Guarda contra ruído de cor em pixels quase pretos: saturação de pixel
    # escuro é ruído JPEG (ex.: (0,002; 0,004; 0,003) -> "saturação" 0,5) e
    # contaminaria o reforço de cor no script de malha.
    confiavel = mx > 0.08
    saturacao = np.where(confiavel, (mx - mn) / np.maximum(mx, 1e-6), 0.0).astype(np.float32)

    np.save(str(prefixo) + "_heightmap.npy", luminancia)
    np.save(str(prefixo) + "_saturacao.npy", saturacao)

    # Relatório: percentis + caixa do conteúdo acima do limiar.
    limiar = float(args.limiar_conteudo)
    mascara = luminancia > limiar
    frac_conteudo = float(mascara.mean())
    relatorio: dict[str, Any] = {
        "status": "ok",
        "entrada": str(entrada),
        "heightmap": str(prefixo) + "_heightmap.npy",
        "saturacao": str(prefixo) + "_saturacao.npy",
        "imagem_px": {"largura": int(largura), "altura": int(altura)},
        "limiar_conteudo": limiar,
        "frac_conteudo": round(frac_conteudo, 4),
        "luminancia_percentis": {
            "p01": round(float(np.percentile(luminancia, 1)), 4),
            "p50": round(float(np.percentile(luminancia, 50)), 4),
            "p99": round(float(np.percentile(luminancia, 99)), 4),
            "max": round(float(luminancia.max()), 4),
        },
        "saturacao_media": round(float(saturacao.mean()), 4),
    }

    if frac_conteudo < 0.005:
        relatorio["status"] = "empty_content"
        relatorio["message"] = (
            "Conteúdo acima do limiar é inferior a 0,5% do quadro: imagem praticamente vazia "
            "ou fundo não é escuro. Ajuste --limiar-conteudo."
        )
        return emit(relatorio, EXIT_EMPTY_CONTENT)

    linhas = np.any(mascara, axis=1)
    colunas = np.any(mascara, axis=0)
    r0 = int(np.argmax(linhas))
    r1 = int(len(linhas) - np.argmax(linhas[::-1]))
    c0 = int(np.argmax(colunas))
    c1 = int(len(colunas) - np.argmax(colunas[::-1]))
    relatorio["conteudo_bbox_px"] = {
        # Coordenadas a partir do TOPO da imagem (leitura humana).
        "esq": c0,
        "dir": c1,
        "topo": int(altura - r1),
        "base": int(altura - r0),
        "largura": int(c1 - c0),
        "altura": int(r1 - r0),
    }

    return emit(relatorio, EXIT_OK)


if __name__ == "__main__":
    raise SystemExit(main())
