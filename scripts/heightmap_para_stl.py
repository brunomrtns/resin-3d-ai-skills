#!/usr/bin/env python3
"""
Script determinístico para converter um heightmap (.npy de luminância 0-1) em
uma peça 3D de ALTO-RELEVO estanque, pronta para impressão em resina MSLA.

Etapa 2 do pipeline de "logo em relevo":
    scripts/imagem_para_heightmap.py (Blender)  ->  <prefixo>_heightmap.npy (+ _saturacao.npy)
    ->  [este script, no .venv]  ->  STL binário com:
        - base plana (verso) para imprimir direto na mesa;
        - relevo físico derivado da luminância (claro = alto, escuro = baixo);
        - emblema recortado: borda orgânica (dilatação suavizada) ao redor do
          conteúdo, com margem mínima configurável.

A malha é estanque por construção (heightfield + paredes verticais + fundo plano
com vértices compartilhados), sem booleanas.

Uso via PowerShell (.venv do repositório):
  .\\.venv\\Scripts\\python.exe scripts\\heightmap_para_stl.py "C:\\Downloads\\logo_heightmap.npy" ^
      "C:\\Downloads\\emblema_relevo.stl" --envelope-mm 100,66.7 --relevo-mm 4 --base-mm 2 ^
      --margem-mm 4 --saturacao "C:\\Downloads\\logo_saturacao.npy" --json

Códigos de saída:
  0 -> STL gerado e verificado (estanque, volume positivo)
  1 -> Malha resultante não estanque ou com volume não positivo
  2 -> Erro de argumentos/entrada (arquivo ausente, shape inválida, sem conteúdo)
  3 -> Dependências ausentes (trimesh/scipy) — instale no .venv
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

EXIT_OK = 0
EXIT_MESH_INVALID = 1
EXIT_INPUT_ERROR = 2
EXIT_MISSING_DEP = 3


# ----------------------------------------------------------------------------- utilidades


def extract_script_argv(raw_argv: list[str] | None = None) -> list[str]:
    args = sys.argv[1:] if raw_argv is None else list(raw_argv)
    if "--" in args:
        return args[args.index("--") + 1 :]
    return args


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="heightmap_para_stl.py",
        description=(
            "Converte heightmap .npy (luminância 0-1) em STL de alto-relevo com base plana "
            "e emblema recortado com borda orgânica. Estanque por construção."
        ),
    )
    parser.add_argument("entrada", type=str, help="Caminho do .npy de luminância (0-1).")
    parser.add_argument("saida", type=str, help="Caminho do .stl de saída (nunca sobrescreve a entrada).")
    parser.add_argument("--saturacao", type=str, default=None, help=".npy de saturação 0-1 opcional para reforço de cor.")
    parser.add_argument(
        "--envelope-mm",
        type=str,
        default="100,66.7",
        help="Envelope máximo do emblema 'largura,altura' em mm (padrão: 100,66.7).",
    )
    parser.add_argument("--relevo-mm", type=float, default=4.0, help="Altura máxima do relevo acima da base (padrão: 4.0).")
    parser.add_argument("--base-mm", type=float, default=2.0, help="Espessura da base plana (padrão: 2.0).")
    parser.add_argument(
        "--margem-mm",
        type=float,
        default=4.0,
        help="Margem mínima da borda orgânica até o conteúdo (padrão: 4.0).",
    )
    parser.add_argument(
        "--pitch-mm",
        type=float,
        default=0.15,
        help="Passo da malha em mm (menor = mais detalhe e arquivo maior; padrão: 0.15).",
    )
    parser.add_argument(
        "--limiar",
        type=float,
        default=0.05,
        help="Limiar de luminância para máscara de conteúdo e piso do relevo (padrão: 0.05).",
    )
    parser.add_argument(
        "--reforco-cor",
        type=float,
        default=0.12,
        help="Reforço de altura para pixels saturados (0 desliga; padrão: 0.12).",
    )
    parser.add_argument(
        "--antialias",
        type=float,
        default=0.4,
        help="Fator de anti-aliasing pré-amostragem (sigma = fator x px/célula; padrão: 0.4).",
    )
    parser.add_argument("--suavizacao", type=float, default=0.8, help="Sigma de suavização na grade, em células (padrão: 0.8).")
    parser.add_argument("--nitidez", type=float, default=0.4, help="Força de unsharp mask na grade (0 desliga; padrão: 0.4).")
    parser.add_argument(
        "--min-area-px",
        type=int,
        default=12,
        help="Componentes de conteúdo menores que esta área (px da imagem) viram base plana (padrão: 12).",
    )
    parser.add_argument("--json", action="store_true", help="Emite apenas o relatório JSON no stdout.")
    return parser


def falha_entrada(mensagem: str) -> None:
    """Emite JSON de erro de entrada e encerra com código 2."""
    print(json.dumps({"status": "input_error", "message": mensagem}, ensure_ascii=False))
    raise SystemExit(EXIT_INPUT_ERROR)


def parse_xy(texto: str, nome: str) -> tuple[float, float]:
    try:
        partes = [p.strip() for p in texto.split(",")]
        if len(partes) != 2:
            raise ValueError
        x, y = float(partes[0]), float(partes[1])
    except ValueError:
        falha_entrada(f"--{nome} deve estar no formato 'largura,altura' em mm: {texto!r}")
    if x <= 0 or y <= 0:
        falha_entrada(f"--{nome} deve ter valores positivos: {texto!r}")
    return x, y


def amostrar_bilinear(img: np.ndarray, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """Amostra img (H,W) em coordenadas contínuas (xs, ys), origem no canto
    superior esquerdo; fora do quadro retorna 0."""
    h, w = img.shape
    xs = np.asarray(xs, dtype=np.float64)
    ys = np.asarray(ys, dtype=np.float64)
    dentro = (xs >= 0) & (xs <= w - 1) & (ys >= 0) & (ys <= h - 1)
    x0 = np.floor(xs).astype(np.int64)
    y0 = np.floor(ys).astype(np.int64)
    fx = (xs - x0)
    fy = (ys - y0)
    x0c = np.clip(x0, 0, w - 1)
    y0c = np.clip(y0, 0, h - 1)
    x1c = np.clip(x0 + 1, 0, w - 1)
    y1c = np.clip(y0 + 1, 0, h - 1)
    v00 = img[y0c, x0c]
    v10 = img[y0c, x1c]
    v01 = img[y1c, x0c]
    v11 = img[y1c, x1c]
    v = v00 * (1 - fx) * (1 - fy) + v10 * fx * (1 - fy) + v01 * (1 - fx) * fy + v11 * fx * fy
    return np.where(dentro, v, 0.0).astype(np.float64)


# ----------------------------------------------------------------------------- pipeline


def carregar_entrada(args: argparse.Namespace) -> tuple[np.ndarray, np.ndarray | None]:
    caminho = Path(args.entrada)
    if not caminho.is_file():
        falha_entrada(f"Arquivo de entrada não encontrado: {caminho}")
    lum = np.load(str(caminho)).astype(np.float64)
    if lum.ndim != 2 or min(lum.shape) < 4:
        falha_entrada(f"Heightmap deve ser uma matriz 2D (>=4x4); shape recebida: {lum.shape}")
    lum = np.clip(lum, 0.0, 1.0)

    sat = None
    if args.saturacao:
        caminho_sat = Path(args.saturacao)
        if not caminho_sat.is_file():
            falha_entrada(f"Arquivo de saturação não encontrado: {caminho_sat}")
        sat = np.load(str(caminho_sat)).astype(np.float64)
        if sat.shape != lum.shape:
            falha_entrada(f"Saturação tem shape {sat.shape}, diferente do heightmap {lum.shape}")
        sat = np.clip(sat, 0.0, 1.0)
    return lum, sat


def limpar_mascara(mascara: np.ndarray, min_area_px: int) -> np.ndarray:
    """Remove componentes de conteúdo menores que min_area_px (ruído/specks).

    Fundo (rótulo 0) permanece fundo; componentes grandes ficam.
    """
    from scipy import ndimage

    rotulos, total = ndimage.label(mascara)
    if total <= 1:
        return mascara
    areas = np.bincount(rotulos.ravel())
    manter = np.zeros(total + 1, dtype=bool)
    manter[1:] = areas[1:] >= max(1, min_area_px)
    return manter[rotulos]


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(extract_script_argv(argv))

    try:
        import trimesh  # noqa: PLC0415
        from scipy import ndimage  # noqa: PLC0415
    except ImportError as exc:
        print(
            json.dumps(
                {
                    "status": "missing_dep",
                    "message": (
                        "Dependências faltando no Python atual. No .venv do repositório: "
                        "uv pip install --python .\\.venv\\Scripts\\python.exe trimesh numpy scipy"
                    ),
                    "error": str(exc),
                },
                ensure_ascii=False,
            )
        )
        return EXIT_MISSING_DEP

    envelope_w, envelope_h = parse_xy(args.envelope_mm, "envelope-mm")
    relevo = float(args.relevo_mm)
    base = float(args.base_mm)
    margem = float(args.margem_mm)
    pitch = float(args.pitch_mm)
    limiar = float(args.limiar)

    if relevo < 0.3:
        falha_entrada("--relevo-mm deve ser >= 0.3 (detalhe físico mínimo em resina)")
    if base < 1.0:
        falha_entrada("--base-mm deve ser >= 1.0")
    if margem < 1.0:
        falha_entrada("--margem-mm deve ser >= 1.0")
    if not (0.0 < pitch <= 1.0):
        falha_entrada("--pitch-mm deve estar entre 0 e 1")

    # 1) Entrada (flip para origem no TOPO, como leitura humana).
    lum, sat = carregar_entrada(args)
    h_base = np.flipud(lum)
    if sat is not None:
        # Reforço de cor vale apenas para a ALTURA, nunca para a máscara:
        # pixels quase pretos têm "saturação" alta por ruído JPEG e vazariam
        # o fundo escuro para dentro da máscara de conteúdo.
        h_img = np.clip(h_base + float(args.reforco_cor) * np.flipud(sat), 0.0, 1.0)
        relatorio_entrada = {"saturacao": True, "reforco_cor": float(args.reforco_cor)}
    else:
        h_img = h_base
        relatorio_entrada = {"saturacao": False}

    # 2) Máscara de conteúdo + limpeza de specks + caixa delimitadora.
    # Máscara SEMPRE pela luminância pura: fundo escuro fica fora dela.
    mascara = h_base > limiar
    if not mascara.any():
        print(json.dumps({"status": "input_error", "message": "Nenhum conteúdo acima do limiar no heightmap."}))
        return EXIT_INPUT_ERROR
    mascara = limpar_mascara(mascara, int(args.min_area_px))
    if not mascara.any():
        print(json.dumps({"status": "input_error", "message": "Conteúdo descartado pela limpeza de specks (--min-area-px alto demais?)."}))
        return EXIT_INPUT_ERROR

    linhas = np.any(mascara, axis=1)
    colunas = np.any(mascara, axis=0)
    r0 = int(np.argmax(linhas))
    r1 = int(len(linhas) - np.argmax(linhas[::-1]))
    c0 = int(np.argmax(colunas))
    c1 = int(len(colunas) - np.argmax(colunas[::-1]))
    cw_px = c1 - c0
    ch_px = r1 - r0
    if cw_px < 4 or ch_px < 4:
        print(json.dumps({"status": "input_error", "message": "Conteúdo detectado é pequeno demais (<4 px)."}))
        return EXIT_INPUT_ERROR
    aspecto_conteudo = cw_px / ch_px

    # 3) Escala: conteúdo cabe em (envelope - 2*margem) com proporção preservada.
    conteudo_w = min(envelope_w - 2 * margem, (envelope_h - 2 * margem) * aspecto_conteudo)
    if conteudo_w <= 0:
        print(
            json.dumps(
                {
                    "status": "input_error",
                    "message": "Envelope menor que 2x margem: reduza --margem-mm ou aumente o envelope.",
                }
            )
        )
        return EXIT_INPUT_ERROR
    conteudo_h = conteudo_w / aspecto_conteudo
    escala = conteudo_w / cw_px  # mm por pixel da imagem
    emblema_w = conteudo_w + 2 * margem
    emblema_h = conteudo_h + 2 * margem

    # 4) Grade da malha (passo exato por divisão, evita deriva de arredondamento).
    nx = max(2, int(round(emblema_w / pitch)))
    ny = max(2, int(round(emblema_h / pitch)))
    pitch_x = emblema_w / nx
    pitch_y = emblema_h / ny

    # 5) Anti-aliasing na resolução da imagem e amostragem bilinear na grade.
    px_por_celula = pitch_x / escala
    sigma_img = max(0.0, float(args.antialias)) * px_por_celula
    h_suave = ndimage.gaussian_filter(h_img, sigma=sigma_img) if sigma_img > 0 else h_img
    mascara_suave = ndimage.gaussian_filter(mascara.astype(np.float64), sigma=max(sigma_img, 1.0))

    xs_mm, ys_mm = np.meshgrid(np.arange(nx + 1) * pitch_x, np.arange(ny + 1) * pitch_y)
    img_x = c0 + (xs_mm - margem) / escala
    img_y = r0 + ((emblema_h - ys_mm) - margem) / escala

    h_grade = amostrar_bilinear(h_suave, img_x, img_y)
    m_soft = amostrar_bilinear(mascara_suave, img_x, img_y)

    # 6) Nitidez (unsharp) + piso + curva suave (alto-relevo com meios-tons vivos).
    if float(args.nitidez) > 0 and float(args.suavizacao) > 0:
        borrado = ndimage.gaussian_filter(h_grade, sigma=float(args.suavizacao))
        h_grade = np.clip(h_grade + float(args.nitidez) * (h_grade - borrado), 0.0, 1.0)
    h_grade = h_grade * m_soft  # specks e fundo viram base plana

    t = np.clip((h_grade - limiar) / max(1e-6, (1.0 - limiar)), 0.0, 1.0)
    t = t * t * (3.0 - 2.0 * t)  # smoothstep: separa fundo/meio/pico sem endurecer bordas
    z_top = base + t * relevo

    # 7) Borda orgânica: dilatação por distância + suavização + fechar buracos.
    m_grade = m_soft > 0.5
    dist = ndimage.distance_transform_edt(~m_grade, sampling=(pitch_y, pitch_x))
    blob_dil = dist <= margem
    sigma_blob = max(1.0, 0.6 * margem / min(pitch_x, pitch_y))
    blob = ndimage.gaussian_filter(blob_dil.astype(np.float64), sigma=sigma_blob) > 0.5
    blob = ndimage.binary_fill_holes(blob)

    # 8) Células presentes: os 4 cantos dentro do blob.
    presentes = blob[:-1, :-1] & blob[1:, :-1] & blob[:-1, 1:] & blob[1:, 1:]
    if not presentes.any():
        print(json.dumps({"status": "input_error", "message": "Blob do emblema vazio após suavização (margem pequena demais?)."}))
        return EXIT_INPUT_ERROR

    # 9) Malha estanque por construção: topo (heightfield) + fundo plano + paredes.
    nvt = (ny + 1) * (nx + 1)
    x_flat = xs_mm.ravel()
    y_flat = ys_mm.ravel()
    verts_topo = np.stack([x_flat, y_flat, z_top.ravel()], axis=1)
    verts_base = np.stack([x_flat, y_flat, np.zeros_like(x_flat)], axis=1)
    vertices = np.concatenate([verts_topo, verts_base]).astype(np.float32)

    jj, ii = np.nonzero(presentes)
    v00 = jj * (nx + 1) + ii
    v10 = v00 + 1
    v01 = (jj + 1) * (nx + 1) + ii
    v11 = v01 + 1
    b00 = v00 + nvt
    b10 = v10 + nvt
    b01 = v01 + nvt
    b11 = v11 + nvt

    faces_topo = np.concatenate(
        [np.stack([v00, v10, v11], axis=1), np.stack([v00, v11, v01], axis=1)]
    )
    faces_base = np.concatenate(
        [np.stack([b00, b11, b10], axis=1), np.stack([b00, b01, b11], axis=1)]
    )

    def vizinho(shift_j: int, shift_i: int) -> np.ndarray:
        """viz[j, i] = presentes[j+shift_j, i+shift_i]; fora da grade -> False."""
        viz = np.zeros_like(presentes)
        js0, js1 = max(0, -shift_j), min(ny, ny - shift_j)
        is0, is1 = max(0, -shift_i), min(nx, nx - shift_i)
        viz[js0:js1, is0:is1] = presentes[js0 + shift_j:js1 + shift_j, is0 + shift_i:is1 + shift_i]
        return viz

    paredes: list[np.ndarray] = []

    # Sul (externa = -y): A=(j,i), B=(j,i+1) -> (B,A,A'),(B,A',B')
    jj, ii = np.nonzero(presentes & ~vizinho(-1, 0))
    a = jj * (nx + 1) + ii
    b = a + 1
    paredes.append(np.concatenate([np.stack([b, a, a + nvt], axis=1), np.stack([b, a + nvt, b + nvt], axis=1)]))

    # Norte (externa = +y): A=(j+1,i), B=(j+1,i+1) -> (A,B,B'),(A,B',A')
    jj, ii = np.nonzero(presentes & ~vizinho(1, 0))
    a = (jj + 1) * (nx + 1) + ii
    b = a + 1
    paredes.append(np.concatenate([np.stack([a, b, b + nvt], axis=1), np.stack([a, b + nvt, a + nvt], axis=1)]))

    # Oeste (externa = -x): A=(j,i), B=(j+1,i) -> (A,B,B'),(A,B',A')
    jj, ii = np.nonzero(presentes & ~vizinho(0, -1))
    a = jj * (nx + 1) + ii
    b = a + (nx + 1)
    paredes.append(np.concatenate([np.stack([a, b, b + nvt], axis=1), np.stack([a, b + nvt, a + nvt], axis=1)]))

    # Leste (externa = +x): A=(j,i+1), B=(j+1,i+1) -> (B,A,A'),(B,A',B')
    jj, ii = np.nonzero(presentes & ~vizinho(0, 1))
    a = jj * (nx + 1) + ii + 1
    b = a + (nx + 1)
    paredes.append(np.concatenate([np.stack([b, a, a + nvt], axis=1), np.stack([b, a + nvt, b + nvt], axis=1)]))

    faces = np.concatenate([faces_topo, faces_base, *paredes]).astype(np.int64)
    malha = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)

    estanque = bool(malha.is_watertight)
    volume_ml = float(malha.volume / 1000.0)
    winding_ok = bool(malha.is_winding_consistent)

    saida = Path(args.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    malha.export(str(saida), file_type="stl")

    limites = malha.bounds
    relatorio: dict[str, Any] = {
        "status": "ok" if (estanque and winding_ok and volume_ml > 0) else "mesh_invalid",
        "stl": str(saida),
        "parametros": {
            "envelope_mm": [envelope_w, envelope_h],
            "relevo_mm": relevo,
            "base_mm": base,
            "margem_mm": margem,
            "pitch_mm": [round(pitch_x, 4), round(pitch_y, 4)],
            "limiar": limiar,
            "min_area_px": int(args.min_area_px),
            **relatorio_entrada,
        },
        "grade": {"celulas": [nx, ny], "vertices": int(len(vertices)), "triangulos": int(len(faces))},
        "dimensoes_mm": {
            "x": round(float(limites[1][0] - limites[0][0]), 3),
            "y": round(float(limites[1][1] - limites[0][1]), 3),
            "z_min": round(float(limites[0][2]), 3),
            "z_max": round(float(limites[1][2]), 3),
        },
        "conteudo_escalado_mm": {
            "largura": round(conteudo_w, 2),
            "altura": round(conteudo_h, 2),
            "mm_por_pixel": round(escala, 5),
        },
        "geometria": {
            "estanque": estanque,
            "winding_consistente": winding_ok,
            "volume_ml": round(volume_ml, 2),
        },
        "proximo_passo": (
            "Valide com: .\\.venv\\Scripts\\python.exe scripts\\validar_stl.py "
            f"\"{saida}\" --build-volume 218.88,122.88,260 --check-thickness"
        ),
    }

    print(json.dumps(relatorio, ensure_ascii=False))
    if not (estanque and winding_ok and volume_ml > 0):
        return EXIT_MESH_INVALID
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
