# Registro de Modelagem e Validação - Capa de Isqueiro BIC ANTI-SYSTEM ACTION / NO FEAR

> Registro de **modelagem e validação geométrica** (peça ainda **não fatiada/impressa**). Preenchido conforme padrão de `logs/TEMPLATE.md`.

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `2026-12-29` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | Capa BIC personalizada: frente (`-Y`) com logo circular **ANTI-SYSTEM ACTION** (8 setas + círculo + letras); traseira (`+Y`) com arte **NO FEAR** (cerca de arame farpado, fuzil, rosto encapuzado e frase "NO FEAR" em arco) |
| **Arquivo gerado** | `capa de isqueiros\AntiSystem_NoFear_Bic_Sleeve_2.stl` |
| **Previews** | `capa de isqueiros\previews_antisy_nofear\` (2 vistas ortográficas com luz rasante + 2 vistas 3/4 em Cycles) |
| **Base utilizada** | `capa de isqueiros\liso.stl` → corpo polido `flamengo_corpo_refinado_s.stl` (mesmo corpo das capas Flamengo/Sabotage: 73.016 vértices, 146.032 faces, 10.273,2 mm³, cavidade congelada) |
| **Artes de origem** | `imagens para capas\firee\783626403958979640.jpg` (736×736, logo ANTI-SYSTEM ACTION); `imagens para capas\firee\Aswain Falintil.jpg` (736×996, NO FEAR com meio-tom/ruído) |
| **Resultado da validação STL** | **APROVADO** (`scripts/validar_stl.py`, saída `0`): watertight, 1 corpo, 0 arestas de borda, 0 non-manifold, 0 faces degeneradas, **0 autointerseções**; `--check-thickness` **sem alerta** |
| **Dimensões / Volume** | `29,588 × 20,195 × 71,200 mm` — `10.884,8 mm³` (`10,885 mL`) |
| **Resina utilizada** | `[VERIFICAR]` (não informada — peça ainda não impressa) |
| **Lote da resina** | `Não informado` |
| **Temperatura ambiente (°C)** | `Não informado` |
| **Película utilizada** | `[VERIFICAR]` |
| **Perfil de impressão** | `[VERIFICAR]` — conferir perfil CHITUBOX antes de fatiar (ver lembrete obrigatório no `AGENTS.md`) |
| **Resultado geral** | `Não impresso - modelagem/validação geométrica concluída em 2026-12-29` |

**Resumo em 1-2 linhas**:
- Relevo único de `0,70 mm` (borda com chanfro suave de `0,12 mm`) conformado na seção real do corpo por **comprimento de arco + normal local**, unido ao corpo via `manifold3d` + `simplify(1e-4)`; artes raster tratadas como SDF 4× (segunda arte recebeu blur 0,65 px + fechamento 0,12 mm + dilatação 0,15 mm para eliminar o meio-tom e engrossar os traços).
- Relevo reduzido de `0,80` para `0,70 mm` porque em `0,80 mm` o Pct5 de espessura caía para `1,064 mm` (alerta); com `0,70 mm` o Pct5 ficou em `1,377 mm` sem alerta, mantendo a leitura das duas artes.

---

## 2. Evidências por Critério (`scripts/validar_stl.py`)

| Critério | Status | Evidência |
| --- | --- | --- |
| Watertight / estanque | OK | `Watertight (estanque): SIM` |
| Componentes (corpos) | OK | `1` corpo |
| Arestas de borda / non-manifold / faces degeneradas | OK | `0 / 0 / 0` |
| Autointerseções entre triângulos | OK | **`0` pares (0 = OK)** |
| Winding / normais | OK | `Winding/Normais OK: SIM`, normais invertidas: `NÃO` |
| Volume válido / Número de Euler | OK | `SIM` / `0` |
| Envelope na Saturn 3 Ultra (218,88 × 122,88 × 260 mm) | OK | Cabe com folga (com e sem rotação) |
| Espessura local (`--check-thickness`, limiar 1,20 mm) | OK | `0,023 / 1,377 / 2,082 mm` (mín / Pct5 / mediana), `600/600` raios — **sem alerta** |
| Cavidade interna (encaixe do isqueiro) | OK | Seções em z = 15/30/45/55: `25,725 × 14,498 mm` e áreas `292,78 / 292,61 / 292,78 / 292,63 mm²` — **idênticas** ao `liso.stl` original |
| Fatiamento / impressão física | `NAO VERIFICADO` | Peça ainda não fatiada nem impressa |

**Resultado do arquivo**:

| Arquivo | Vértices / Faces | Volume (mm³) | Dimensões X × Y × Z (mm) | Autointerseções | Saída `validar_stl.py` |
| --- | --- | --- | --- | --- | --- |
| `AntiSystem_NoFear_Bic_Sleeve_2.stl` | `139.276 / 278.552` | `10.884,8` | `29,588 × 20,195 × 71,200` | `0` | `0` (APROVADO; sem alertas) |

**SHA-256**:
- `AntiSystem_NoFear_Bic_Sleeve_2.stl`: `0FE830C614E893033C4FD7DFD759C39718E67328E387FA9C99B09930EB618ACA`

**Auditoria de slivers (informativa, comparável às capas Sabotage)**:
- `6.330` faces `< 1e-4 mm²` (Sabotage Stencil: `8.166`; Sabotage RAP: `5.049`), menor área `8,61e-8 mm²`, menor aresta `2,35e-4 mm`, `18` arestas `< 1e-3 mm`; `validar_stl.py` acusa `0` faces degeneradas e `0` autointerseções. O `simplify(1e-4)` deixa micro-faces normais do pipeline conformal, já presente nos arquivos Sabotage aprovados.

---

## 3. Construção

| Etapa | Decisão / Resultado |
| --- | --- |
| Extração da superfície | Seção real do corpo polido em z = 36 mm (1 laço externo de 686 segmentos, `x ±14,651`, `y ±9,398`); tabelas `α → P(x,y), normal externa, arco s` para frente (`-Y`) e traseira (`+Y`); arte de 33,0 mm ocupa `α = ±79,37°` |
| Mapeamento da arte | Arte normalizada `(u,p) → (s,z)` por **comprimento de arco**; vértice = `P(s) + n(s) × deslocamento`. Na traseira `+Y`, `u` é invertido em relação a `s` (espelhamento em X no espaço do modelo) para leitura correta por fora |
| Preparo ANTI-SYSTEM ACTION (frente) | Cinza → limiar 0,5 → SDF 4× (upscale cúbico) → remoção de componentes < 9 px (escala original) → erosão discreta de `0,04 mm` (abre os vãos brancos internos entre anéis/letras); 5 componentes (logo + 4 micro-detalhes), tinta `350,1 mm²`; 736×729 px → `33,00 × 32,69 mm` (`0,04484 mm/px`); grade `482 × 478` |
| Limpeza NO FEAR (traseira) | Arte original com forte meio-tom/ruído (`2.992` componentes conexos em limiar 0,5). Tratamento: blur gaussiano `0,65 px` (escala original) → limiar 0,5 em SDF 4× → descarte de componentes < 25 px → fechamento `0,12 mm` → **dilatação `0,15 mm`** (engrossa fios/traços finos da cerca, fuzil e rosto) → novo descarte < 25 px → preenchimento de micro-furos ≤ `0,03 mm²`. Resultado: **6 componentes**, tinta `513,9 mm²`, largura de traço mediana `0,72 mm` (p25 `0,35` / p75 `1,39 mm`), sem micro-pontos; 715×862 px → `33,00 × 39,78 mm` (`0,04615 mm/px`); grade `482 × 579` |
| Parâmetros de relevo | Grade `0,07 mm` em `(s,z)`; **relevo único de `0,70 mm`**; sem relevo o topo afunda `0,25 mm` e o fundo fica `0,40 mm` dentro do corpo; placa fechada watertight validada antes da união; `smoothstep` de `0,12 mm` na borda do relevo |
| Varredura de relevo (Pct5 de espessura) | `0,80 mm` → `1,064 mm` (**alerta**, limiar 1,20); `0,70 mm` → `1,377 mm` (aprovado); `0,65 mm` → `1,498 mm` (aprovado); `0,60 mm` → `1,423 mm` (aprovado). Escolhido **`0,70 mm`** por ser o maior relevo aprovado com margem confortável |
| União e simplificação | `manifold3d` (`base + placa_frente 0,507 mL + placa_traseira 0,702 mL`) + `simplify(1e-4)`: `285.304 → 278.552` faces; 0 autointerseções; volume `10.273,20 → 10.884,77 mm³` |
| Dimensões e envelope | Base preservada em Z (`71,200 mm`) e na cavidade; X passou de 29,301 para 29,588 mm e Y de 18,796 para 20,195 mm apenas pelo relevo que envolve as laterais até ±79,37° |
| Previews | 2 vistas ortográficas retas com luz rasante (`render_face.py`, temp) + 2 vistas 3/4 (`scripts/render_preview.py --res 800`) em `capa de isqueiros\previews_antisy_nofear\`; leitura conferida visualmente: frente lê "ANTI-SYSTEM ACTION" e traseira lê "NO FEAR" (sem espelhamento) |
| Observações de arte | O logo ANTI-SYSTEM ACTION é vetorial/limpo e não precisou de dilatação; preservou o "A" central, os 8 setores/anéis, as 8 setas e os dizeres. Na arte NO FEAR o tratamento eliminou o fundo hachurado e transformou o rosto/fuzil/cerca em massas stencil legíveis, com traços grossos adequados a 0,70 mm de relevo; a leitura é de stencil (não fotográfica), coerente com o estilo da arte original |

---

## 4. Próximos Passos (Fatiamento / Impressão)

- [ ] Conferir o perfil ativo no CHITUBOX conforme `AGENTS.md`:
  - `Ceramic Grey - CHAVEIROS NA MESA (Base 18s)` → **apenas** para chaveiros chapados direto na mesa (`0°`, sem suporte, micro-chanfro `0,4 mm`).
  - `Ceramic Grey - PECAS COM SUPORTE (Base 26s)` → para miniaturas, estatuetas, M4 18× ou qualquer peça sobre raft/suportes.
- [ ] Abrir o STL no CHITUBOX e confirmar `intersect = 0`; conferir orientação/drenagem e validar o `.goo`/`.ctb` com `scripts/validar_fatiado.py` antes de imprimir.
- [ ] Se a leitura do NO FEAR sair "gorda" demais na resina, reduzir a dilatação de `0,15` para `0,12 mm` e regerar; se faltar detalhe no rosto, testar blur `0,55 px`.
- [ ] Após imprimir, registrar resultado real com `scripts/ler_fatiado.py --gerar-log` (resina, lote, temperatura, película, exposição e resultado).
