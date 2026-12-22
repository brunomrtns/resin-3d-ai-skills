# Registro de Modelagem e Validação — Chaveiros Copi Center (2 tipos)

> Registro de **modelagem e validação geométrica** (peças ainda **não impressas**). Preenchido conforme `logs/TEMPLATE.md`.

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `2026-12-22` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | Chaveiros **Copi Center** — 2 tipos a partir das 2 imagens de referência do cliente (logo com "30 Anos" removido por estar incorreto) |
| **Arquivos STL** | `Desktop\Chaveiros Copi Center\CopiCenter_Selo_Redondo_70mm_CHAVEIRO.stl`<br>`Desktop\Chaveiros Copi Center\CopiCenter_Logo_Horizontal_108x46mm_CHAVEIRO.stl` |
| **Resultado da validação STL** | **APROVADO nos 2 arquivos** (`scripts/validar_stl.py`, saída `0`): watertight, 1 corpo, 0 arestas de borda, 0 non-manifold, 0 faces degeneradas, **0 autointerseções** |
| **Resina utilizada** | `[VERIFICAR]` (não informada — peças ainda não impressas) |
| **Temperatura / Película** | `Não informado` |
| **Perfil de impressão** | **`Ceramic Grey - CHAVEIROS NA MESA (Base 18s)`** (peça chapada a 0°, sem suporte) |
| **Resultado geral** | `Não impresso — modelagem/validação concluída em 2026-12-22` |

**Resumo em 1–2 linhas**:
- Tipo A (Selo Redondo): disco Ø 70 mm + aba, furo Ø 4,8 mm, arte do selo em relevo + texto **"MAIS DE 30 ANOS NO MERCADO"** no lugar do "30 Anos".
- Tipo B (Logo Horizontal): placa 108 × 46 mm, furo Ø 4,5 mm à esquerda, logo horizontal **sem o "30 Anos"**.

---

## 2. Evidências por Critério (`scripts/validar_stl.py`)

| Critério | Selo Redondo | Logo Horizontal | Evidência |
| --- | --- | --- | --- |
| Watertight / estanque | OK | OK | `Watertight: SIM` |
| Componentes (corpos) | OK | OK | `1` corpo |
| Arestas de borda | OK | OK | `0` |
| Arestas non-manifold | OK | OK | `0` |
| Faces degeneradas | OK | OK | `0` |
| Autointerseções | OK | OK | **`0` pares** |
| Winding / normais | OK | OK | `Sim`, normais invertidas `NÃO` |
| Volume válido | OK | OK | `16,56 mL` / `20,40 mL` |
| Número de Euler | OK | OK | `0` |
| Envelope Saturn 3 Ultra | OK | OK | `70 × 81 × 4,8 mm` / `108 × 46 × 4,8 mm` |
| Espessura (raycast) | ALERTA | ALERTA | pct5 `0,682` / `2,497` mm; mín `0,315` / `0,517` mm (`< 1,20 mm` apenas nos relevos finos do topo; base maciça de `4,0 mm`) |
| Fatiamento / impressão física | `NAO VERIFICADO` | `NAO VERIFICADO` | Peças ainda não fatiadas nem impressas |

**Resultado por arquivo**:

| Arquivo | Vértices / Faces | Volume (mm³) | Dimensões (mm) | Autointerseções | Saída |
| --- | --- | --- | --- | --- | --- |
| `CopiCenter_Selo_Redondo_70mm_CHAVEIRO.stl` | `44.162 / 88.324` | `16.562,1` | `70,000 × 81,000 × 4,800` | `0` | `0` (APROVADO) |
| `CopiCenter_Logo_Horizontal_108x46mm_CHAVEIRO.stl` | `25.538 / 51.076` | `20.400,7` | `108,000 × 46,000 × 4,800` | `0` | `0` (APROVADO) |

**SHA-256**:
- `CopiCenter_Selo_Redondo_70mm_CHAVEIRO.stl`: `9D17AB37CC14C82B4B17088AFF72813DB25E249B3AA05F76BDDC235C355AE238`
- `CopiCenter_Logo_Horizontal_108x46mm_CHAVEIRO.stl`: `D4F3DF7E22CFDBF7B3B313241CA5FA629DF41F30E66246C75DAEC6A366684DD6`

---

## 3. Design e Construção

| Etapa | Decisão / Resultado |
| --- | --- |
| Fonte da arte | `WhatsApp Image 2026-12-22 at 01.06.16.jpeg` (selo, 1080×787) e `...01.06.32.jpeg` (horizontal, 1080×560), carregadas via Blender e segmentadas em classes de cor (branco/vermelho/escuro) |
| Correção do "30 Anos" | Selo: removida a faixa do script (x 512–910, y 360–461) e adicionado **"MAIS DE 30 ANOS NO MERCADO"** (Arial Bold Italic, 56 × 2,61 mm, centrado entre barras e tagline). Horizontal: removida a região x ≥ 695, y 315–407 (script), sem substituto |
| Pipeline 2D→3D | Máscaras → contornos por *marching squares* → polígonos Shapely com furos por aninhamento → `simplify(0,03 mm)` → `manifold3d.CrossSection.extrude` + base com micro-chanfro por camadas de `offset` (`0,4 mm` base / `0,3 mm` topo) → união booleana |
| Alturas de relevo | Selo: brancos/texto `0,80 mm`, ícone do papel `0,55 mm`, sombras/acento `0,45 mm`. Horizontal: vermelho `0,80 mm`, preto `0,50 mm` |
| Espessuras para resina | Ícone do papel no horizontal (linhas de ~2 px ≈ 0,17 mm) dilatado 1 px (>= 0,4 mm); no selo as folgas entre lâminas (0,2–0,3 mm) foram mantidas e o relevo do ícone reduzido a 0,55 mm |
| Primeira validação do selo | REPROVADO com 40 pares de autointerseção: ruído JPEG escuro na tagline virou micro-sólidos dentro do relevo branco; `clean(150 px)` removeu → restaram 14 pares |
| Correção final do selo | As 3 classes escuras (sombras + acento) tocavam os brancos exatamente na parede vertical (distância 0); `buffer(-0,10 mm)` nas sombras → **0 pares** |
| Base e furos | Selo: disco Ø 70 + aba `16 × 16 mm` (raio topo 5), furo Ø 4,8 (parede ≥ 3,1 mm) | Horizontal: placa `108 × 46 mm` raio 4,5, furo Ø 4,5 em x=-46,5 (parede ≥ 5,2 mm) |
| Orientação | STLs já deitados para impressão direta na mesa (base plana em Z=0, relevo em +Z, sem suportes) |
| Previews | 4 vistas Blender (`scripts/render_preview.py --views 4`) por peça; `preview_selo.png` e `preview_horizontal.png` salvos junto aos STLs |

---

## 4. Próximos Passos (Fatiamento / Impressão)

1. Abrir o STL escolhido no CHITUBOX com o perfil **`Ceramic Grey - CHAVEIROS NA MESA (Base 18s)`** (não usar o perfil de peças com suporte).
2. Rodar `Detect/Repair` (esperado: 0 erros) e fatiar em `.goo`/`.ctb`.
3. Validar o fatiado com `scripts/validar_fatiado.py` e gerar o log com `scripts/ler_fatiado.py --gerar-log`.
