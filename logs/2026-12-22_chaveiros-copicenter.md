# Registro de Modelagem e Validação — Chaveiros Copi Center (2 tipos, revisão v2)

> Registro de **modelagem e validação geométrica** (peças ainda **não impressas**). Preenchido conforme `logs/TEMPLATE.md`.

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `2026-12-22` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | Chaveiros **Copi Center** — 2 tipos a partir das 2 imagens de referência do cliente (logo com "30 Anos" removido por estar incorreto) — **v2** com aro no selo e corte em silhueta no horizontal (feedback do cliente) |
| **Arquivos STL** | `Desktop\Chaveiros Copi Center\CopiCenter_Selo_Redondo_70mm_CHAVEIRO.stl`<br>`Desktop\Chaveiros Copi Center\CopiCenter_Logo_Silhueta_CHAVEIRO.stl` |
| **Resultado da validação STL** | **APROVADO nos 2 arquivos** (`scripts/validar_stl.py`, saída `0`): watertight, 1 corpo, 0 arestas de borda, 0 non-manifold, 0 faces degeneradas, **0 autointerseções** |
| **Resina utilizada** | `[VERIFICAR]` (não informada — peças ainda não impressas) |
| **Temperatura / Película** | `Não informado` |
| **Perfil de impressão** | **`Ceramic Grey - CHAVEIROS NA MESA (Base 18s)`** (peça chapada a 0°, sem suporte) |
| **Resultado geral** | `Não impresso — modelagem/validação concluída em 2026-12-22` |

**Resumo em 1–2 linhas**:
- Tipo A (Selo Redondo): disco Ø 70 mm + aba, furo Ø 4,8 mm, **aro/borda em relevo** (r 30,2–32,2 mm) emoldurando a arte (reduzida a 84,2% para ficar dentro do aro) + texto **"MAIS DE 30 ANOS NO MERCADO"** (46 mm) centralizado na faixa livre entre as barras e a tagline.
- Tipo B (Logo Silhueta): base cortada no **formato da silhueta do logo** (contorno do logo + 2,5 mm, tipo adesivo recortado) com orelha à esquerda e furo Ø 4,5 mm; logo horizontal **sem o "30 Anos"**.

---

## 2. Evidências por Critério (`scripts/validar_stl.py`)

| Critério | Selo Redondo | Logo Silhueta | Evidência |
| --- | --- | --- | --- |
| Watertight / estanque | OK | OK | `Watertight: SIM` |
| Componentes (corpos) | OK | OK | `1` corpo |
| Arestas de borda | OK | OK | `0` |
| Arestas non-manifold | OK | OK | `0` |
| Faces degeneradas | OK | OK | `0` |
| Autointerseções | OK | OK | **`0` pares** |
| Winding / normais | OK | OK | `Sim`, normais invertidas `NÃO` |
| Volume válido | OK | OK | `16,68 mL` / `9,63 mL` |
| Número de Euler | OK | OK | `0` |
| Envelope Saturn 3 Ultra | OK | OK | `70 × 81 × 4,8 mm` / `103,1 × 37,3 × 4,8 mm` |
| Espessura (raycast) | ALERTA | ALERTA | pct5 `0,505` / `1,033` mm; mín `0,124` / `0,086` mm (`< 1,20 mm` apenas em quinas/relevos finos do topo; base maciça de `4,0 mm`, mediana `4,000 mm`) |
| Fatiamento / impressão física | `NAO VERIFICADO` | `NAO VERIFICADO` | Peças ainda não fatiadas nem impressas |

**Resultado por arquivo**:

| Arquivo | Vértices / Faces | Volume (mm³) | Dimensões (mm) | Autointerseções | Saída |
| --- | --- | --- | --- | --- | --- |
| `CopiCenter_Selo_Redondo_70mm_CHAVEIRO.stl` | `48.254 / 96.508` | `16.675,9` | `70,000 × 81,000 × 4,800` | `0` | `0` (APROVADO) |
| `CopiCenter_Logo_Silhueta_CHAVEIRO.stl` | `47.053 / 94.106` | `9.630,7` | `103,098 × 37,273 × 4,800` | `0` | `0` (APROVADO) |

**SHA-256**:
- `CopiCenter_Selo_Redondo_70mm_CHAVEIRO.stl`: `530692B7E4FDE39CE95BD7188038FF66D524AB739CE49D98399222A264857E77`
- `CopiCenter_Logo_Silhueta_CHAVEIRO.stl`: `D5DD94DC0C6ECD4865285AB2059F558F89BA75C21EE00AB82AB7B19E1DDDB743`

---

## 3. Design e Construção

| Etapa | Decisão / Resultado |
| --- | --- |
| Fonte da arte | `WhatsApp Image 2026-12-22 at 01.06.16.jpeg` (selo, 1080×787) e `...01.06.32.jpeg` (horizontal, 1080×560), carregadas via Blender e segmentadas em classes de cor (branco/vermelho/escuro) |
| Correção do "30 Anos" | Selo: removida a faixa do script (x 512–910, y 360–461) e adicionado **"MAIS DE 30 ANOS NO MERCADO"** (Arial Bold Italic, 46 × 2,14 mm, centrado na faixa livre y −6,03 a −12,14 mm do selo já reduzido). Horizontal: removida a região x ≥ 695, y 315–407 (script), sem substituto |
| Feedback v2 — Selo | Arte original enconstava na borda (raio máx. 34,45 mm em disco de 35 mm). Reduzida a **84,2%** (raio máx. 29,0 mm) e adicionado **aro em relevo** r 30,2–32,2 mm × 0,80 mm de altura (topo chanfrado 0,25 mm), folga ≥ 1,2 mm da arte |
| Feedback v2 — Horizontal | Retângulo 108 × 46 mm substituído pela **silhueta do logo**: união dos polígonos vermelho+preto + `buffer(2,5 mm)` (sem vazios internos), área 2.243 mm² (antes 4.935 mm²); orelha circular R 5,6 mm no ponto mais à esquerda (x = −45,5; y = −8,1) com furo Ø 4,5 mm (parede ≥ 3,3 mm) |
| Pipeline 2D→3D | Máscaras → contornos por *marching squares* → polígonos Shapely com furos por aninhamento → `simplify(0,03 mm)` → `manifold3d.CrossSection.extrude` + base com micro-chanfro por camadas de `offset` (`0,4 mm` base / `0,3 mm` topo) → união booleana |
| Alturas de relevo | Selo: aro e brancos/texto `0,80 mm`, ícone do papel `0,55 mm`, sombras/acento `0,45 mm`. Horizontal: vermelho `0,80 mm`, preto `0,50 mm` |
| Espessuras para resina | Ícone do papel no horizontal (linhas de ~2 px ≈ 0,17 mm) dilatado 1 px (>= 0,4 mm); no selo as folgas entre lâminas (0,2–0,3 mm) foram mantidas e o relevo do ícone reduzido a 0,55 mm |
| Primeira validação do selo (v1) | REPROVADO com 40 pares de autointerseção: ruído JPEG escuro na tagline virou micro-sólidos dentro do relevo branco; `clean(150 px)` removeu → restaram 14 pares |
| Correção final do selo (v1) | As 3 classes escuras (sombras + acento) tocavam os brancos exatamente na parede vertical (distância 0); `buffer(-0,10 mm)` nas sombras → **0 pares** |
| Base e furos | Selo: disco Ø 70 + aba `16 × 16 mm` (raio topo 5), furo Ø 4,8 (parede ≥ 3,1 mm). Horizontal: silhueta + orelha R 5,6, furo Ø 4,5 (parede ≥ 3,3 mm) |
| Orientação | STLs já deitados para impressão direta na mesa (base plana em Z=0, relevo em +Z, sem suportes) |
| Previews | 4 vistas Blender (`scripts/render_preview.py --views 4`) por peça; `preview_selo.png` e `preview_horizontal.png` salvos junto aos STLs |

---

## 4. Próximos Passos (Fatiamento / Impressão)

1. Abrir o STL escolhido no CHITUBOX com o perfil **`Ceramic Grey - CHAVEIROS NA MESA (Base 18s)`** (não usar o perfil de peças com suporte).
2. Rodar `Detect/Repair` (esperado: 0 erros) e fatiar em `.goo`/`.ctb`.
3. Validar o fatiado com `scripts/validar_fatiado.py` e gerar o log com `scripts/ler_fatiado.py --gerar-log`.
