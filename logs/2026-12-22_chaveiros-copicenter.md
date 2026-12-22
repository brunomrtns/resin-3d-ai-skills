# Registro de Modelagem e Validação — Chaveiros Copi Center (2 tipos, revisão v3)

> Registro de **modelagem e validação geométrica** (peças ainda **não impressas**). Preenchido conforme `logs/TEMPLATE.md`.

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `2026-12-22` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | Chaveiros **Copi Center** — 2 tipos a partir das 2 imagens de referência do cliente (logo com "30 Anos" removido por estar incorreto) — **v3** com tagline vetorial afastada do aro (selo) e nome vetorial "Copi / center" + barras limpas (horizontal) |
| **Arquivos STL** | `Desktop\Chaveiros Copi Center\CopiCenter_Selo_Redondo_70mm_CHAVEIRO.stl`<br>`Desktop\Chaveiros Copi Center\CopiCenter_Logo_Silhueta_CHAVEIRO.stl` |
| **Resultado da validação STL** | **APROVADO nos 2 arquivos** (`scripts/validar_stl.py`, saída `0`): watertight, 1 corpo, 0 arestas de borda, 0 non-manifold, 0 faces degeneradas, **0 autointerseções**, Euler `0` (1 furo: argola) |
| **Resina utilizada** | `[VERIFICAR]` (não informada — peças ainda não impressas) |
| **Temperatura / Película** | `Não informado` |
| **Perfil de impressão** | **`Ceramic Grey - CHAVEIROS NA MESA (Base 18s)`** (peça chapada a 0°, sem suporte) |
| **Resultado geral** | `Não impresso — modelagem/validação concluída em 2026-12-22` |

**Resumo em 1–2 linhas**:
- Tipo A (Selo Redondo): disco Ø 70 mm + aba, furo Ø 4,8 mm, **aro/borda em relevo** (r 30,6–32,6 mm) emoldurando a arte (reduzida a 80%, raio máx. 27,56 mm, **folga 3,04 mm** até o aro) + "MAIS DE 30 ANOS NO MERCADO" na faixa livre + tagline **vetorial** "TUDO EM IMPRESSÃO / DIGITAL" (44 mm, 2 linhas).
- Tipo B (Logo Silhueta): base cortada na **silhueta do logo** (contorno do logo + 2,5 mm) com orelha R 5,6 mm **no topo** (x = −4,5 mm; centroide) e furo Ø 4,5 mm; wordmark **vetorial** "Copi" (1ª linha) + "center" (linha do antigo "30 Anos"), barras vermelha/preta redesenhadas sem o corte serrilhado.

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
| Winding / normais | OK | OK | `SIM`, normais invertidas `NÃO` |
| Volume válido | OK | OK | `16,645 mL` / `9,321 mL` |
| Número de Euler | OK | OK | `0` / `0` (1 furo cada: argola) |
| Envelope Saturn 3 Ultra | OK | OK | `70 × 81 × 4,8 mm` / `96,994 × 38,748 × 4,8 mm` |
| Espessura (raycast) | ALERTA | OK | pct5 `0,589` / `1,209` mm; mín `0,222` / `0,603` mm; mediana `4,000` mm (alerta só no selo, em quinas/relevos finos do topo; base maciça de 4,0 mm) |
| Fatiamento / impressão física | `NAO VERIFICADO` | `NAO VERIFICADO` | Peças ainda não fatiadas nem impressas |

**Resultado por arquivo**:

| Arquivo | Vértices / Faces | Volume (mm³) | Dimensões (mm) | Autointerseções | Saída |
| --- | --- | --- | --- | --- | --- |
| `CopiCenter_Selo_Redondo_70mm_CHAVEIRO.stl` | `46.022 / 92.044` | `16.645,0` | `70,000 × 81,000 × 4,800` | `0` | `0` (APROVADO) |
| `CopiCenter_Logo_Silhueta_CHAVEIRO.stl` | `36.271 / 72.542` | `9.321,3` | `96,994 × 38,748 × 4,800` | `0` | `0` (APROVADO) |

**SHA-256**:
- `CopiCenter_Selo_Redondo_70mm_CHAVEIRO.stl`: `E49E1C085BA2DBDD4EA3CC0BAFA782DC3D13ECEE3C0A0FC4AB6F102328D9A0D8` (4.602.284 bytes)
- `CopiCenter_Logo_Silhueta_CHAVEIRO.stl`: `3AAAFAC31A2597A68D6A49BB7B586D6ADDF9B5BBB2EA32C173BC68C648B7EDEE` (3.627.184 bytes)

---

## 3. Design e Construção

| Etapa | Decisão / Resultado |
| --- | --- |
| Fonte da arte | `WhatsApp Image 2026-12-22 at 01.06.16.jpeg` (selo, 1080×787) e `...01.06.32.jpeg` (horizontal, 1080×560), carregadas via Blender e segmentadas em classes de cor (branco/vermelho/escuro) |
| Correção do "30 Anos" | Selo: script removido e substituído por **"MAIS DE 30 ANOS NO MERCADO"** (Arial Bold Italic vetorial, 46 × 2,14 mm, na faixa livre y −5,73 a −12,40 mm). Horizontal: "30 Anos" removido e substituído por **"center"** vetorial na linha inferior direita |
| v1 → v2 | v1: selo sem aro (arte encostava na borda) e horizontal retangular. v2: aro em relevo + arte a 84,2% no selo; silhueta do logo com orelha à esquerda no horizontal |
| Feedback v3 — Selo | Tagline ainda perto do aro. Arte reduzida a **80%** (raio máx. **27,56 mm**; aro interno r 30,6 mm → **folga radial 3,04 mm**) e tagline **refeita em vetor** (Arial Bold Italic, "TUDO EM IMPRESSÃO / DIGITAL", 44 mm de largura, 9,03 mm de altura, topo em y = −12,40 mm, 2 linhas) |
| Feedback v3 — Horizontal | Wordmark rasterizado serrilhado e corte do "30 Anos" nas barras. **"Copi"** (Arial Bold Italic vetorial, 34 mm, condensação 0,86, baseline/topo em y = +2,0 mm; bbox x[−8,0; 21,56] y[−12,77; 2,0]) e **"center"** (29 mm, condensação 0,86, base em y = −15,6 mm; bbox x[22,82; 48,0] y[−15,6; −8,55]); traços engrossados `+0,16` / `+0,12 mm` por lado para leitura em resina. Barras vetoriais arredondadas (`buffer` round 0,7 mm): fita vermelha (−40,5, −8,5)→(20,5, −8,5)→(15,5, −12,9)→(−40,5, −12,9); sombra preta (−43,0, −10,8)→(18,0, −10,8)→(14,0, −14,2)→(−43,0, −14,2); barra preta inferior (−2,0, −15,4)→(49,0, −15,4)→(45,5, −17,6)→(1,5, −17,6) |
| Feedback v3 — Silhueta/Orelha | Orelha movida para o **topo** em (−4,5; 8,0) (alinhada ao centroide x do logo; peça pendura com inclinação ≈ −18° em vez de ficar deitada pela ponta), furo Ø 4,5 mm; contorno filtrado para manter **somente** o furo da argola (um micro-vazio de 0,58 mm² tinha surgido na união e dava Euler −2) → Euler `0` |
| Pipeline 2D→3D | Blender Text → malha → contornos (`loops`) para os textos; máscaras → *marching squares* → Shapely (`simplify` 0,03 mm) → `manifold3d.CrossSection.extrude` + base com micro-chanfro por camadas de `offset` (`0,4 mm` base / `0,3 mm` topo) → união booleana; folga `buffer(−0,10 mm)` entre classes de altura que se tocam |
| Alturas de relevo | Selo: aro e brancos/texto `0,80 mm`, ícone do papel `0,55 mm`, sombras/acento `0,45 mm`. Horizontal: vermelho `0,80 mm`, preto `0,50 mm` |
| Base e furos | Selo: disco Ø 70 + aba 16 mm no topo, furo Ø 4,8 (parede ≥ 3,1 mm). Horizontal: silhueta (área 2.166,2 mm², margem 2,5 mm) + orelha R 5,6 no topo, furo Ø 4,5 (parede ≥ 3,3 mm) |
| Orientação | STLs já deitados para impressão direta na mesa (base plana em Z=0, relevo em +Z, sem suportes) |
| Previews | 4 vistas Blender (`scripts/render_preview.py --views 4`) por peça; `preview_selo.png` e `preview_horizontal.png` salvos junto aos STLs |

---

## 4. Próximos Passos (Fatiamento / Impressão)

1. Abrir o STL escolhido no CHITUBOX com o perfil **`Ceramic Grey - CHAVEIROS NA MESA (Base 18s)`** (não usar o perfil de peças com suporte).
2. Rodar `Detect/Repair` (esperado: 0 erros) e fatiar em `.goo`/`.ctb`.
3. Validar o fatiado com `scripts/validar_fatiado.py` e gerar o log com `scripts/ler_fatiado.py --gerar-log`.
