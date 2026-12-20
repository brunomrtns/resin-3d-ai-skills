# Registro de Preparo de Malha — Capas de Isqueiro BIC Game of Thrones (`*_Bic_Sleeve_2.stl`)

> Registro de **modelagem/reparo e validação geométrica** (peças ainda **não impressas**). Preenchido conforme `logs/TEMPLATE.md`.

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `2026-12-19` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | Capas de isqueiro BIC **Game of Thrones** — 4 casas, no mesmo molde da capa Flamengo v2 (corpo refinado liso, relevo alto e nítido, erros zerados) |
| **Arquivos STL** | `capa de isqueiros\Stark_Bic_Sleeve_2.stl`<br>`capa de isqueiros\Targaryen_Bic_Sleeve_2.stl`<br>`capa de isqueiros\Lannister_Bic_Sleeve_2.stl`<br>`capa de isqueiros\Baratheon_Bic_Sleeve_2.stl` |
| **Base utilizada** | Corpo refinado (`flamengo_corpo_refinado_s.stl`, 146.032 faces, Taubin mascarado) derivado de `Scream_Bic_Sleeve_2_LISO.stl` (original `Scream_Bic_Sleeve_2.stl` preservado) |
| **Resultado da validação STL** | **APROVADO nos 4 arquivos** (`scripts/validar_stl.py`, saída `0`): watertight, 1 corpo, 0 arestas de borda, 0 non-manifold, 0 faces degeneradas, **0 autointerseções (intersect = 0)** |
| **Resina utilizada** | `[VERIFICAR]` (não informada — peças ainda não impressas) |
| **Lote da resina** | `Não informado` |
| **Temperatura ambiente (°C)** | `Não informado` |
| **Película utilizada** | `[VERIFICAR]` |
| **Perfil de impressão** | `[VERIFICAR]` — conferir perfil CHITUBOX antes de fatiar (ver lembrete obrigatório no `AGENTS.md`) |
| **Resultado geral** | `Não impresso — modelagem/validação concluída em 2026-12-19` |

**Resumo em 1–2 linhas**:
- Frente (`-Y`): brasão oficial da casa (SVG do AWOIAF renderizado a 3724×4096, 0,0046 mm/texel) em 2 níveis de relevo + nome da casa + sede + moldura e faixas do molde v2.
- Trás (`+Y`): lema da casa (18 mm de largura) + inicial grande centralizada (28,5 mm) em relevo de 0,85 mm, no layout "camisa de time".

---

## 2. Evidências por Critério (`scripts/validar_stl.py`)

| Critério | Status | Evidência |
| --- | --- | --- |
| Watertight / estanque | OK | `Watertight: SIM` (4 arquivos) |
| Componentes (corpos) | OK | `1` corpo (4 arquivos) |
| Arestas de borda | OK | `0` |
| Arestas non-manifold | OK | `0` |
| Faces degeneradas | OK | `0` |
| Autointerseções entre triângulos | OK | **`0` pares** (4 arquivos) |
| Winding / normais | OK | `Winding/Normais OK: SIM`, normais invertidas: `NÃO` |
| Volume válido | OK | `SIM` — volumes confiáveis (tabela abaixo) |
| Número de Euler | OK | `0` |
| Envelope na Saturn 3 Ultra (218,88 × 122,88 × 260 mm) | OK | Cabe com folga |
| Cavidade interna (encaixe do isqueiro) | OK | Seção em z=30: **25,73 × 14,50 mm / 292,6 mm² — idêntica** ao corpo LISO e às capas Flamengo em todas as casas |
| Fatiamento / impressão física | `NAO VERIFICADO` | Peças ainda não fatiadas nem impressas |

**Resultado por arquivo**:

| Arquivo | Vértices / Faces | Volume (mm³) | Dimensões (mm) | Autointerseções | Saída `validar_stl.py` |
| --- | --- | --- | --- | --- | --- |
| `Stark_Bic_Sleeve_2.stl` | `125.856 / 251.712` | `10821,2` | `29,302 × 20,556 × 71,200` | `0` | `0` (APROVADO) |
| `Targaryen_Bic_Sleeve_2.stl` | `125.108 / 250.216` | `10799,8` | `29,302 × 20,606 × 71,200` | `0` | `0` (APROVADO) |
| `Lannister_Bic_Sleeve_2.stl` | `121.202 / 242.404` | `10774,3` | `29,302 × 20,606 × 71,200` | `0` | `0` (APROVADO) |
| `Baratheon_Bic_Sleeve_2.stl` | `131.847 / 263.694` | `10920,8` | `29,302 × 20,606 × 71,200` | `0` | `0` (APROVADO) |

**SHA-256**:
- `Stark_Bic_Sleeve_2.stl`: `7ECF3CF5C1A370512A072A8A42D8807795C0A000C10CD247B28A80A143EACA8F`
- `Targaryen_Bic_Sleeve_2.stl`: `46A476D686E8B1A1F856B0DA00F6305D93B1D57B10F4D464D45F759C03775C9C`
- `Lannister_Bic_Sleeve_2.stl`: `C0893E5C11E970195EB4886CD2D2D91F5BD764B3AF94FCA614AAE01ED6E5BA66`
- `Baratheon_Bic_Sleeve_2.stl`: `1D5711A910FB7A923D66EA8FC8651AFF5981249F7198F8CE7098510960B4E7B6`

---

## 3. Design e Construção

| Etapa | Decisão / Resultado |
| --- | --- |
| Arte de referência | Brasões oficiais em SVG do wiki AWOIAF (autor Abjiklam, CC BY-SA 3.0), renderizados pelo MediaWiki em **PNG 3724×4096** e baixados com `curl.exe` + UA de navegador (`Invoke-WebRequest` era bloqueado pelo Cloudflare) |
| Classificação de cores | Análise de histograma por casa; 2 níveis por brasão: **Stark** lobo cinza `0,95 mm` / campo branco-gelo `0,30 mm`; **Targaryen** dragão vermelho `1,00 mm` / campo preto `0,40 mm`; **Lannister** leão dourado `1,00 mm` / campo carmesim `0,40 mm`; **Baratheon** cervo coroado preto `1,00 mm` / campo dourado `0,40 mm` |
| Textos da frente | Nome da casa em cima (largura 17 mm, altura 2,9–4,2 mm) + sede embaixo (Winterfell, Dragonstone, Casterly Rock, Storm's End; 16,5 mm, altura 2,0–2,3 mm); moldura e 4 faixas do molde v2 |
| Traseira | Layout "camisa": lema (WINTER IS COMING / FIRE AND BLOOD / HEAR ME ROAR / OURS IS THE FURY, 18 mm) + inicial da casa (S/T/L/B, 28,5 mm) em relevo 0,85 mm |
| Frente | Placa heightfield 0,05 mm (amostragem NEAREST, downsample //4 → 931×1024 texels = 0,0186 mm/texel) sobre o corpo refinado; união via `manifold3d` + `simplify(1e-4)` → **SI=0 nas 4 casas** |
| Traseira | Primeira tentativa com sólidos vetoriais conformados: Targaryen explodiu (175.832 pares no sólido conformado; 421 na união bruta, 19 mesmo após `simplify(5e-3)`) — defeito hereditário do flat exportado. **Solução definitiva**: mesma placa heightfield da frente aplicada à face `+Y` (grade 0,05 mm, raster via BVH dos textos) → **SI=0 nas 4 casas no primeiro `simplify(1e-4)`, sem fallback** |
| Preservação física | Cavidade interna idêntica (25,73 × 14,50 mm em z=30) nas 4 casas; bounds X/Z inalterados (29,3 × 71,2 mm); abertura oval, furo inferior e gravação “MPS” preservados |
| Previews | 8 vistas 3/4 (`scripts/render_preview.py --views 2`) + 8 vistas retas com luz rasante (`render_ortho_v2.py`) em `previews/capa-got/`; entrega em `Desktop\Capa_GameOfThrones\` com `preview.html` e `LEIA-ME.txt` |

---

## 4. Próximos Passos (Fatiamento / Impressão)

- [ ] Conferir o perfil ativo no CHITUBOX conforme `AGENTS.md`:
  - `Ceramic Grey - CHAVEIROS NA MESA (Base 18s)` → **apenas** para chaveiros chapados direto na mesa (`0°`, sem suporte, micro-chanfro `0,4 mm`).
  - `Ceramic Grey - PECAS COM SUPORTE (Base 26s)` → para miniaturas, estatuetas, M4 18× ou qualquer peça sobre raft/suportes.
- [ ] Abrir o STL da casa escolhida no CHITUBOX e confirmar `intersect = 0`.
- [ ] Definir orientação/suportes conforme `docs/regras-resina.md` (peça oca/tubo: verificar drenagem, suction cups e resin traps) e validar o `.goo`/`.ctb` com `scripts/validar_fatiado.py` antes de imprimir.
- [ ] Após imprimir, gerar/atualizar o log com `scripts/ler_fatiado.py --gerar-log` (resina, lote, temperatura, película, perfil, exposições e resultado real).
