# Registro de Preparo de Malha — Capa de Isqueiro BIC Flamengo v2 (`Flamengo_Bic_Sleeve_2*.stl`)

> Registro de **modelagem/reparo e validação geométrica** (peça ainda **não impressa**). Preenchido conforme `logs/TEMPLATE.md`.

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `2026-12-19` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | Capa de isqueiro BIC Flamengo **v2 (qualidade polida)** — frente (`-Y`) com escudo CRF, “MENGÃO”, “1895”, faixas e moldura; traseira (`+Y`) estilo camisa de time com nome e número **7** centralizado |
| **Arquivos STL** | `capa de isqueiros\Flamengo_Bic_Sleeve_2.stl` (sem nome)<br>`capa de isqueiros\Flamengo_Bic_Sleeve_2_Vitor_Luiz.stl`<br>`capa de isqueiros\Flamengo_Bic_Sleeve_2_Pelezin.stl` |
| **Base utilizada** | `capa de isqueiros\Scream_Bic_Sleeve_2_LISO.stl` (validada; original `Scream_Bic_Sleeve_2.stl` preservado, SHA-256 `27417621...F8FE13`) |
| **Resultado da validação STL** | **APROVADO nos 3 arquivos** (`scripts/validar_stl.py`, saída `0`): watertight, 1 corpo, 0 arestas de borda, 0 non-manifold, 0 faces degeneradas, **0 autointerseções (intersect = 0)** |
| **Dimensões / Volume** | Sem nome: `29.302 × 19.776 × 71.200 mm` — `10.681 mL`<br>VITOR LUIZ: `29.302 × 20.607 × 71.201 mm` — `10.893 mL`<br>PELEZIN: `29.302 × 20.607 × 71.201 mm` — `10.904 mL` |
| **Resina utilizada** | `[VERIFICAR]` (não informada — peça ainda não impressa) |
| **Lote da resina** | `Não informado` |
| **Temperatura ambiente (°C)** | `Não informado` |
| **Película utilizada** | `[VERIFICAR]` |
| **Perfil de impressão** | `[VERIFICAR]` — conferir perfil CHITUBOX antes de fatiar (ver lembrete obrigatório no `AGENTS.md`) |
| **Resultado geral** | `Não impresso — modelagem/validação geométrica v2 concluída em 2026-12-19` |

**Resumo em 1–2 linhas**:
- v2 poliu a qualidade a pedido do usuário: corpo refinado e liso (antes polígono de ~31 lados), escudo com bordas nítidas (NEAREST 960×1187) e relevos ~1,5× mais fundos — mantendo cavidade/encaixe, abertura e furo intactos e `intersect = 0`.

---

## 2. Evidências por Critério (`scripts/validar_stl.py`)

| Critério | Status | Evidência |
| --- | --- | --- |
| Watertight / estanque | OK | `Watertight: SIM` (3 arquivos) |
| Componentes (corpos) | OK | `1` corpo (3 arquivos) |
| Arestas de borda | OK | `0` |
| Arestas non-manifold | OK | `0` |
| Faces degeneradas | OK | `0` |
| Autointerseções entre triângulos | OK | **`0` pares** (3 arquivos) |
| Winding / normais | OK | `Winding/Normais OK: SIM`, normais invertidas: `NÃO` |
| Volume válido | OK | `SIM` — volumes confiáveis (tabela abaixo) |
| Número de Euler | OK | `0` |
| Envelope na Saturn 3 Ultra (218,88 × 122,88 × 260 mm) | OK | Cabe com folga |
| Cavidade interna (encaixe do isqueiro) | OK | Seções em z = 15/30/45/55: **25,73 × 14,50 mm / 292,8 mm² — idênticas** ao LISO e à v1 em todos os arquivos |
| Fatiamento / impressão física | `NAO VERIFICADO` | Peça ainda não fatiada nem impressa |

**Resultado por arquivo (v2)**:

| Arquivo | Vértices / Faces | Volume (mm³) | Autointerseções | Saída `validar_stl.py` |
| --- | --- | --- | --- | --- |
| `Flamengo_Bic_Sleeve_2.stl` | `104.900 / 209.800` | `10680,8` | `0` | `0` (APROVADO) |
| `Flamengo_Bic_Sleeve_2_Vitor_Luiz.stl` | `21.382 / 42.764` | `10893,2` | `0` | `0` (APROVADO) |
| `Flamengo_Bic_Sleeve_2_Pelezin.stl` | `21.002 / 42.004` | `10904,1` | `0` | `0` (APROVADO) |

**SHA-256 (v2)**:
- Sem nome `Flamengo_Bic_Sleeve_2.stl`: `A47AC11B9645A7495B2343BE1914FA65759930240BC8E78B4E0315D00BF63214`
- `Flamengo_Bic_Sleeve_2_Vitor_Luiz.stl`: `286EDFD3C9EF8352D1079FBD6951D32551DA81DDE6FBA3C4303B8D769C85BB61`
- `Flamengo_Bic_Sleeve_2_Pelezin.stl`: `8C1EC76565B35C8C661F27DD0A0548215E9E97B29DE309420B3F34907C2B8DAB`
- Base `Scream_Bic_Sleeve_2_LISO.stl` (intocada): `17F38FD8F4D48CB180F39A970C3AB65C4151C10AC873BEBF1C69F11456E39D04`

---

## 3. Construção e Correções (v2 — polish de qualidade)

| Etapa | Decisão / Resultado |
| --- | --- |
| Motivo da v2 | Usuário reportou “textura toda quadrada” e “gravações apagadas” nos previews da v1 |
| Diagnóstico | Corpo LISO era um polígono de **~31 lados** (perímetro 52,9 mm, arestas p90 3,45 mm, máx 7,16 mm); escudo usava downsample 250 px com interpolação **bilinear** (rampas suaves entre níveis = gravação “apagada”) e grade de 0,07 mm; relevos rasos (escudo 0,12–0,68 mm; traseira 0,53 mm) |
| Corpo refinado | `subdivide_to_size(0,30 mm)` + **Taubin mascarado** (40 pares, λ 0,5/μ −0,53): suaviza apenas a superfície externa lisa (z 12–64, normal radial); **cavidade, pé, topo e arestas vivas congelados**. Resultado: 1,68 M faces → `simplify(1e-3)` → **146.032 faces** com arestas máx 0,31 mm, dihedral p95 0,7°, volume −0,0006%, SI=0 |
| Escudo nítido | Downsample **//4 (960×1187 texels = 0,018 mm/texel)** + amostragem **NEAREST** (degraus discretos, sem rampas bilineares) sobre grade de 0,06 mm |
| Relevos mais fundos | Frente ~1,5×: escudo 1,00/0,65/0,25 mm, textos 0,68 mm, moldura 0,48 mm, faixas 0,68/0,30 mm; traseira 0,85 mm (efetivo 0,83) |
| União frontal | Corpo refinado + placa v2 via `manifold3d` + `simplify(1e-4)`: 209.800 faces, vol 10.680,8 mm³, SI=0 |
| União traseira | Nome/número subdivididos (0,30 mm) + conformados por raycast + `manifold3d`; união bruta tinha 4–10 pares de autointerseção nas paredes laterais das letras → `simplify(5e-3 mm = 5 µm, 10× menor que a camada de 0,05 mm)` zerou com variação de volume de **−0,002%** |
| Preservação física comprovada | Cavidade medida em 4 alturas (z 15/30/45/55): 25,73 × 14,50 mm / 292,8 mm² — **idêntica** em LISO, refinado, v1 e v2; bounds X/Z inalterados (29,3 × 71,2 mm) |
| Previews | 8 vistas 3/4 (`render_preview.py`) + 6 vistas retas com **luz rasante** (`render_ortho_v2.py`, temp) em `previews/capa-flamengo/`; entrega em `Desktop\Capa_Flamengo\` com `preview.html` e `LEIA-ME.txt` |
| Histórico v1 (superseded) | v1: corpo 31 lados, escudo 250 px bilinear, relevos 0,12–0,68 mm; malhas válidas (SI=0) mas com aparência facetada/apagada; backups em `Flamengo_Bic_Sleeve_2{,_Vitor_Luiz,_Pelezin}_v1.stl` (temp) |

---

## 4. Próximos Passos (Fatiamento / Impressão)

- [ ] Conferir o perfil ativo no CHITUBOX conforme `AGENTS.md`:
  - `Ceramic Grey - CHAVEIROS NA MESA (Base 18s)` → **apenas** para chaveiros chapados direto na mesa (`0°`, sem suporte, micro-chanfro `0,4 mm`).
  - `Ceramic Grey - PECAS COM SUPORTE (Base 26s)` → para miniaturas, estatuetas, M4 18× ou qualquer peça sobre raft/suportes.
- [ ] Reabrir o STL escolhido (`Flamengo_Bic_Sleeve_2_Vitor_Luiz.stl` ou `Flamengo_Bic_Sleeve_2_Pelezin.stl`) no CHITUBOX e confirmar `intersect = 0`.
- [ ] Definir orientação/suportes conforme `docs/regras-resina.md` (peça oca/tubo: verificar drenagem, suction cups e resin traps) e validar o `.goo`/`.ctb` com `scripts/validar_fatiado.py` antes de imprimir.
- [ ] Após imprimir, gerar/atualizar o log com `scripts/ler_fatiado.py --gerar-log` (resina, lote, temperatura, película, perfil, exposições e resultado real).
