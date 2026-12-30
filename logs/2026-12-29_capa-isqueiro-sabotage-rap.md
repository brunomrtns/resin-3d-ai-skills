# Registro de Modelagem e Validação — Capas de Isqueiro BIC Sabotage (stencil) e RAP/SABOTAGE

> Registro de **modelagem e validação geométrica** (peças ainda **não fatiadas/impressas**). Preenchido conforme padrão de `logs/TEMPLATE.md`.

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `2026-12-29` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | Capa 1: frente `-Y` com retrato stencil (homem com coroa de espinhos e corrente) + traseira `+Y` com frase “QUE O DINHEIRO NUNCA COMPRE SUA POSTURA”<br>Capa 2: frente `-Y` com silhueta “RAP É COMPROMISSO NÃO É VAGEM” + traseira `+Y` com palavra **SABOTAGE** na vertical (rotação 90° horário, de cima para baixo) |
| **Arquivos gerados** | `capa de isqueiros\Sabotage_Stencil_Bic_Sleeve_2.stl`<br>`capa de isqueiros\Sabotage_RapCompromisso_Bic_Sleeve_2.stl`<br>Previews em `capa de isqueiros\previews_sabotage\` (4 vistas ortográficas com luz rasante + 4 vistas 3/4) |
| **Base utilizada** | `capa de isqueiros\liso.stl` (SHA-256 `17F38FD8...E39D04`, idêntico ao antigo `Scream_Bic_Sleeve_2_LISO.stl`) + corpo polido derivado do mesmo LISO (`subdivide_to_size` 0,30 mm + Taubin mascarado, 146.032 faces, cavidade congelada, já usado na Flamengo v2) |
| **Artes de origem** | `imagens para capas\Sabotage.jpg` (640×480) → retrato (recorte 221×408 px) e frase (198×283 px); `imagens para capas\sabota\rap e compromisso.jpg` (415×738, arte útil 376×416 px); `imagens para capas\sabota\sabotage escrita.png` (447×447, arte útil 393×127 px). Pôster dourado descartado a pedido do usuário |
| **Resultado da validação STL** | **APROVADO nas duas capas** (`scripts/validar_stl.py`, saída `0`): watertight, 1 corpo, 0 arestas de borda, 0 non-manifold, 0 faces degeneradas, **0 autointerseções**; `--check-thickness` sem alerta na Capa 2 e com alerta não crítico na Capa 1 |
| **Dimensões / Volume** | Capa 1: `30,360 × 20,396 × 71,200 mm` — `11,321 mL`<br>Capa 2: `30,594 × 20,396 × 71,200 mm` — `10,954 mL` |
| **Resina utilizada** | `[VERIFICAR]` (não informada — peças ainda não impressas) |
| **Lote da resina** | `Não informado` |
| **Temperatura ambiente (°C)** | `Não informado` |
| **Película utilizada** | `[VERIFICAR]` |
| **Perfil de impressão** | `[VERIFICAR]` — conferir perfil CHITUBOX antes de fatiar (ver lembrete obrigatório no `AGENTS.md`) |
| **Resultado geral** | `Não impresso — modelagem/validação geométrica concluída em 2026-12-29` |

**Resumo em 1–2 linhas**:
- Relevo único de `0,80 mm` (borda com chanfro suave de `0,12 mm`) conformado na seção real do corpo por **comprimento de arco + normal local**, unido ao corpo via `manifold3d` + `simplify(1e-4)`; arte raster tratada como SDF 4× (fechamento de contornos finos + engrossamento de traços).
- Frase traseira da Capa 1 ocupa praticamente toda a largura da traseira (`±83,1°`, 34,9 × 49,9 mm); na Capa 2 a silhueta ocupa `35,6 × 39,4 mm` (`±84,4°`) e a palavra SABOTAGE corre na vertical em `62,5 × 20,2 mm` (`±53,9°`).

---

## 2. Evidências por Critério (`scripts/validar_stl.py`)

| Critério | Status | Evidência |
| --- | --- | --- |
| Watertight / estanque | OK | `Watertight: SIM` nas 2 capas |
| Componentes (corpos) | OK | `1` corpo nas 2 capas |
| Arestas de borda / non-manifold / faces degeneradas | OK | `0 / 0 / 0` nas 2 capas |
| Autointerseções entre triângulos | OK | **`0` pares** nas 2 capas |
| Winding / normais | OK | `Winding/Normais OK: SIM`, normais invertidas: `NÃO` |
| Volume válido / Número de Euler | OK | `SIM` / `0` nas 2 capas |
| Envelope na Saturn 3 Ultra (218,88 × 122,88 × 260 mm) | OK | Cabe com folga (com e sem rotação) |
| Espessura local (`--check-thickness`, limiar 1,20 mm) | OK / ALERTA NÃO CRÍTICO | Capa 2: `0,427 / 1,491 / 2,064 mm` (mín/pct5/mediana) — **sem alerta**.<br>Capa 1: `0,210 / 0,885 / 2,076 mm` — alerta de Pct5 < 1,20 mm causado pelas **paredes finas dos próprios traços do relevo** (espinhos da coroa, cantos da frase; larguras ~0,5–0,9 mm, altura 0,8 mm). A parede do corpo (1,8–2,1 mm) não foi alterada e nenhum traço tem risco estrutural relevante |
| Cavidade interna (encaixe do isqueiro) | OK | Seções em z = 15/30/45/55: `25,725 × 14,498 mm` e áreas `292,78 / 292,61 / 292,78 / 292,63 mm²` — **idênticas** ao `liso.stl` original |
| Fatiamento / impressão física | `NAO VERIFICADO` | Peças ainda não fatiadas nem impressas |

**Resultado por arquivo**:

| Arquivo | Vértices / Faces | Volume (mm³) | Dimensões X × Y × Z (mm) | Autointerseções | Saída `validar_stl.py` |
| --- | --- | --- | --- | --- | --- |
| `Sabotage_Stencil_Bic_Sleeve_2.stl` | `153.848 / 307.696` | `11.321,2` | `30,360 × 20,396 × 71,200` | `0` | `0` (APROVADO; alerta de espessura em traços do relevo) |
| `Sabotage_RapCompromisso_Bic_Sleeve_2.stl` | `126.764 / 253.528` | `10.953,8` | `30,594 × 20,396 × 71,200` | `0` | `0` (APROVADO; sem alertas) |

**SHA-256**:
- `Sabotage_Stencil_Bic_Sleeve_2.stl`: `5315B06B2DA32E133F0B74A64F4127E906E8B03B81A29C4AB5539C8DE9C98A2C`
- `Sabotage_RapCompromisso_Bic_Sleeve_2.stl`: `AAD28222DBB383657228C8358E1DC64253690503D9A954F38D67D1923E18FFB1`

---

## 3. Construção

| Etapa | Decisão / Resultado |
| --- | --- |
| Extração da superfície | Seção real do corpo polido em z = 36 mm (1 laço externo de 686 segmentos, `x ±14,651`, `y ±9,398`); parede prismática confirmada em z = 2–69,4 mm (letreiros/bevel só abaixo de 2 e acima de 69,5 mm). Tabela `α → P(x,y), normal externa, arco s` por face (`-Y` frente, `+Y` traseira) |
| Mapeamento da arte | Arte normalizada `(u,p)` → `(s,z)` por **comprimento de arco** (sem projeção planar que achata as laterais); vértice = `P(s) + n(s) × deslocamento` (relevo medido na normal local, não em Y). Na traseira `+Y`, `u` é invertido em relação a `s` (espelhamento em X no espaço do modelo) para leitura correta por fora; palavra SABOTAGE girada 90° horário |
| Preparo da arte (SDF 4×) | Upscale cúbico 4× da luminância → limiar 0,5 → remoção de specks < 9 px → SDF com EDT; operações morfológicas via SDF e amostragem bilinear com `smoothstep` de 0,12 mm na borda do relevo |
| Parâmetros por arte | Retrato: dilatação 0,12 mm; 221×408 px → `34,125 × 63,0 mm` (`0,1544 mm/px`, z 4,10–67,10, α ±81,6°).<br>Frase: fechamento 0,21 mm + dilatação 0,08 mm; 198×283 px → `34,9 × 49,88 mm` (`0,1763 mm/px`, z 10,66–60,54, α ±83,1°).<br>Silhueta RAP: dilatação 0,09 mm; 376×416 px → `35,59 × 39,38 mm` (`0,0947 mm/px`, z 15,91–55,29, α ±84,4°).<br>SABOTAGE: dilatação 0,09 mm, girada 90°; 393×127 px → `62,5 × 20,20 mm` (`0,1590 mm/px`, z 4,35–66,85, α ±53,9°) |
| Placa de relevo | Grade de `0,07 mm` em `(s,z)`; relevo único de `0,80 mm`; sem relevo o topo afunda `0,25 mm` e o fundo fica `0,40 mm` dentro do corpo (parede externa 1,8–2,1 mm — não toca a cavidade); placa fechada watertight validada antes da união |
| União e simplificação | `manifold3d` (`base + placa_frente + placa_traseira`) + `simplify(1e-4)`: Capa 1 `201k → 308k` faces após 2 placas; Capa 2 `254k` faces; volume e bounds consistentes; zero autointerseções sem pós-processamento extra |
| Dimensões e envelope | Bases preservadas em Z (`71,200 mm`); X passou de 29,30 para 30,36/30,59 mm e Y de 18,80 para 20,40 mm apenas pelo relevo que envolve as laterais (±81–84° nos extremos da arte). Cabe na Saturn 3 Ultra com folga |
| Previews | 4 vistas ortográficas retas com luz rasante (`render_face.py`, temp) + 4 vistas 3/4 (`scripts/render_preview.py`) em `capa de isqueiros\previews_sabotage\`; leitura, orientação e ausência de espelhamento conferidas visualmente nas 4 faces |
| Observações de arte | O `Sabotage.jpg` tem só 640 px: retrato mantém olhos, boca, corrente e cruz após dilatação 0,12 mm; a frase foi solidificada (fechamento 0,21 mm) preservando a fonte estilizada original e ficou legível; na silhueta RAP os dizeres “RAP É COMPROMISSO NÃO É VAGEM” permanecem legíveis com 0,8 mm de relevo |

---

## 4. Próximos Passos (Fatiamento / Impressão)

- [ ] Conferir o perfil ativo no CHITUBOX conforme `AGENTS.md`:
  - `Ceramic Grey - CHAVEIROS NA MESA (Base 18s)` → **apenas** para chaveiros chapados direto na mesa (`0°`, sem suporte, micro-chanfro `0,4 mm`).
  - `Ceramic Grey - PECAS COM SUPORTE (Base 26s)` → para miniaturas, estatuetas, M4 18× ou qualquer peça sobre raft/suportes.
- [ ] Abrir cada STL no CHITUBOX e confirmar `intersect = 0`; conferir orientação/drenagem da peça oca e validar o `.goo`/`.ctb` com `scripts/validar_fatiado.py` antes de imprimir.
- [ ] Se quiser inverter o sentido da palavra SABOTAGE (ler de baixo para cima), basta girar a arte em 90° anti-horário e regerar; mesma coisa para ajustar tamanho da frase (reduzir α máximo alivia a compressão visual das letras nas bordas da traseira).
- [ ] Após imprimir, registrar resultado real com `scripts/ler_fatiado.py --gerar-log` (resina, lote, temperatura, película, exposição e resultado).

---

## 5. Correção de Erros (2ª rodada, 2026-12-29) - Espessura + Micro-Slivers

> Escaneamento pedido pelo usuário: "escanear e corrigir os erros" das capas Taylaninha + 2 Sabotage. Arquivos movidos pelo usuário para `capa de isqueiros\sabotage\` (hashes conferidos: originais intactos).

### Diagnóstico (auditoria rtree + Shapely + cKDTree, além do `validar_stl.py`)

| Capa | Erros encontrados |
| --- | --- |
| `Targaryen_Bic_Sleeve_2_TAYLANINHA_DO_PODER.stl` | **Nenhum** (já corrigida na 1ª rodada: SI=0, 0 sobreposições coplanares, 0 arestas `< 1e-3 mm`, Pct5 1,633 mm sem alerta) - nenhum arquivo alterado |
| `Sabotage_Stencil_Bic_Sleeve_2.stl` | **[ALERTA] Espessura fina** (Pct5 `0,885 mm < 1,20 mm` pelas paredes dos traços do relevo 0,80 mm); `8.166` faces `< 1e-4 mm²`; menor aresta `61 µm`; `44` arestas `< 1e-3 mm`; `22` pares de vértices `< 1e-3 mm` (1 par `< 0,1 µm`) |
| `Sabotage_RapCompromisso_Bic_Sleeve_2.stl` | Sem alerta oficial, mas `5.049` faces `< 1e-4 mm²`, menor aresta `266 µm`, `16` arestas `< 1e-3 mm`, `8` pares de vértices `< 1e-3 mm` |

As 3 malhas tinham **0 autointerseções e 0 sobreposições coplanares reais** (auditoria rtree 3D + teste exato por Mõller-Trumbore/Shapely em ~2 milhões de pares candidatos cada) - os micro-slivers são herança do `simplify(1e-4)` float32 do pipeline conformal curvo.

### Correções aplicadas

1. **Capa Stencil - alerta de espessura**: relevo rebaixado de `0,80` para `0,65 mm` (maior relevo que passa no critério com folga: varredura 0,80→Pct5 `1,064` [alerta], 0,75→`0,943` [alerta], 0,70→`1,145` [alerta], **0,65→`1,417` [aprovado]**, 0,60→`1,332`). Regeração pelo mesmo pipeline (SDFs e mapeamento idênticos; frente, traseira, cavidade e bevels preservados).
2. **Micro-slivers (2 capas)**: solda de micro-clusters `cKDTree`+DSU com limiar `0,012 mm` (12 µm, 10× abaixo da menor feição da grade de 0,07 mm) + dedup de faces + maior componente + `pymeshfix` para fechar micro-buracos. Varredura de limiares com checagem de SI por limiar: `0,004`→SI=1, `0,006`→SI=0, `0,008`→SI=0, `0,010`→SI=1 (retriangulação azarada do pymeshfix), **`0,012`→SI=0 (escolhido)**.
3. Tentativa **rejeitada**: `scripts\reparar_autointersecoes.py` (self-union) sobre a malha soldada com 1 par de sliver cruzando: piorou para `13` pares + não-watertight - self-union resolve sobreposição coplanar/membranas duplicadas (caso M4), não sliver perpendicular cruzando a superfície.

### Resultado final (validado com `scripts/validar_stl.py --check-thickness` + auditoria)

| Arquivo | Vértices/Faces | Volume (mm³) | Dimensões (mm) | SI / Sobrepos. | Espessura mín/Pct5/med | Tiny `< 1e-4` | Menor aresta | SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `sabotage\Sabotage_Stencil_Bic_Sleeve_2.stl` | 147.314 / 294.628 | 11.118,7 | 30,072 × 20,096 × 71,200 | 0 / 0 | 0,312 / **1,405** / 2,087 (sem alerta) | 4.363 (era 8.166) | 12 µm, 0 arestas `< 0,01 mm` | `627D06BD5A3E91723330EA3CE2AD01C6056DCF0D71ECD4D9309F2F8BE979CDCF` |
| `sabotage\Sabotage_RapCompromisso_Bic_Sleeve_2.stl` | 123.538 / 247.076 | 10.953,8 | 30,594 × 20.396 × 71,200 | 0 / 0 | 0,231 / **1,306** / 2.064 (sem alerta) | 2.995 (era 5.049) | 12 µm, 0 arestas `< 0,01 mm` | `7363B5EC8FD440C28471ACE9C986D57EA3319716511EDB6D13C2B116C6738FA9` |

- Volumes: Stencil `-0,015%` vs regeração 0,65 mm (solda remove ~1,6 mm³ de slivers); Rap `-0,0006%` vs original. Cavidade do encaixe e encaixe preservados (dims X/Y/Z idênticas).
- Originais preservados em `%TEMP%\opencode\capas_fix\backup\` (`5315B06B...` Stencil / `AAD28222...` Rap).
- Previews regenerados em `capa de isqueiros\previews_sabotage\` (ortográficas frente/trás + 3/4). O relevo da Stencil agora é `0,65 mm` (antes 0,80) - diferença visual mínima, exigida para eliminar o alerta de espessura.
- Taylaninha (`Capa_GameOfThrones\STL_PARA_IMPRIMIR\Targaryen_Bic_Sleeve_2_TAYLANINHA_DO_PODER.stl`): **sem alteração** (SHA `A1C6E4D5...` inalterado).
