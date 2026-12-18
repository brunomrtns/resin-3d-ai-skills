# Registro de Impressão / Calibração — Capa de Isqueiro BIC `Scream_Bic_Sleeve_2_LISO.stl`

> Registro de **preparação e reparo de malha** (ainda não impresso). Preenchido conforme `logs/TEMPLATE.md`.

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `2026-12-18` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | `Capa de isqueiro BIC — versão lisa (sem o rosto Ghostface), reconstruída sem autointerseções` |
| **Arquivo STL / Fatiado** | `C:\Users\Bruno\Desktop\capa de isqueiros\Scream_Bic_Sleeve_2_LISO.stl` (original preservado: `Scream_Bic_Sleeve_2.stl`) |
| **Resultado da validação STL** | `Aprovado (scripts/validar_stl.py, saída 0): watertight, 1 corpo, 0 arestas de borda, 0 non-manifold, 0 faces degeneradas, 0 autointerseções` |
| **Dimensões (X × Y × Z mm) / Volume (mL)** | `29.301 × 18.796 × 71.200 mm | 10273.055 mm³ (10.273 mL) — volume confiável` |
| **Resina utilizada** | `[VERIFICAR]` (Não informado — peça ainda não impressa) |
| **Lote da resina** | `Não informado` |
| **Temperatura ambiente (°C)** | `Não informado` |
| **Película utilizada** | `[VERIFICAR]` |
| **Perfil de impressão** | `[VERIFICAR]` — conferir perfil CHITUBOX antes de fatiar (ver lembrete obrigatório no AGENTS.md) |
| **Resultado geral** | `Não impresso — somente reconstrução/validação geométrica concluída em 2026-12-18` |

---

## 2. Diagnóstico da Malha Anterior (LISO v1) e do Original

| Arquivo | Veredito | Vértices / Faces | Volume (mm³) | Integridade | Autointerseções |
| --- | --- | --- | --- | --- | --- |
| `Scream_Bic_Sleeve_2.stl` (original, intocado) | Reprovado (saída 1) | 12.680 / 25.502 | 9.648,61 (não confiável) | Não watertight; 66 arestas non-manifold; 191 faces degeneradas | 513 pares (detector novo) |
| `Scream_Bic_Sleeve_2_LISO.stl` v1 (superfície lisa gerada anteriormente) | Reprovado (saída 1) | — / 25.688 | 10.293,732 | Watertight, porém 125 faces degeneradas | 513 pares pelo detector novo; 269 pares por BVHTree do Blender |
| `Scream_Bic_Sleeve_2_LISO.stl` v2 (nova malha, atual) | **Aprovado (saída 0)** | 11.825 / 23.650 | **10.273,055** | Watertight; 0 non-manifold; 0 degeneradas; 1 corpo | **0 pares** (17.620 pares testados) |

- **Origem do problema no original/v1**: faces coplanares sobrepostas na base e no fundo (z = 0 e z ≈ 2,865–1,910 mm), além de triângulos muito longos (até ~22–34 mm de raio), que geravam erros de interseção no CHITUBOX (LISO v1 acusou >160 mil "intersect").
- **Solução aplicada**: reconstrução paramétrica completa da superfície externa (perfil Fourier + cones elípticos dos chanfros + tampas planas), cavidade interna (elipse + furo passante + rebaixo da gravação na parede traseira interna, em coordenadas (u,z) parametrizadas pela elipse), malha de alta qualidade via gmsh com continuidade de contorno (sem T-junctions) e remoção de duplicatas/degeneradas.
- **Preservação**: rosto Ghostface removido da superfície (cópia lisa); gravação interna estilizada “MPS” (2 componentes, 341 vértices) preservada; abertura oval, furo inferior e cavidades mantidos.
- **Observação**: o original `Scream_Bic_Sleeve_2.stl` não foi modificado (SHA-256 `274176217F9BB6E88F4E3C3B05E123C583B6C282DAA7A7A0AF9EC1A112F8FE13`); a v1 foi salva como backup temporário antes da substituição. A nova malha tem SHA-256 `17F38FD8F4D48CB180F39A970C3AB65C4151C10AC873BEBF1C69F11456E39D04`.
- **Diferença de volume vs. LISO v1**: `10.273,055 − 10.293,732 = −20,677 mm³ (−0,20%)`, atribuída a arredondamentos do perfil/elipses/gravação e à remoção de geometria defeituosa; envelope externo manteve-se em `29,301 × 18,796 × 71,200 mm` (vs. `29,300 × 18,800 × 71,200`).
- **Validação no fatiador**: `[VERIFICAR]` — reabrir a nova malha no CHITUBOX e confirmar que o contador de autointerseções ("intersect") zerou antes de fatiar/imprimir.

---

## 3. Melhoria Permanente no Validador (`scripts/validar_stl.py`)

- Adicionada checagem determinística de autointerseções embutida e **ativada por padrão**.
- Método: sweep-and-prune de AABBs no eixo X com filtro vetorizado em Y/Z (evita estouro de memória em malhas com triângulos longos) + exclusão de pares que compartilham vértice + Möller–Trumbore nas arestas + SAT coplanar para faces sobrepostas.
- Qualquer par de triângulos que se cruza reprova a malha (saída `1`); campo `geometry.self_intersections` no JSON e linha `Autointerseccoes` no relatório humano.
- Flag `--skip-self-intersections` disponível apenas para diagnóstico rápido; não deve ser usada para aprovar peça de impressão.
- Regra adicionada ao `AGENTS.md` (item 10): toda malha deve ser validada até `pairs = 0` antes do fatiamento.

---

## 4. Próximos Passos (Impressão)

- [ ] Conferir o perfil ativo no CHITUBOX conforme lembrete do `AGENTS.md`:
  - `Ceramic Grey - CHAVEIROS NA MESA (Base 18s)` → **apenas** para chaveiros chapados direto na mesa (`0°`, sem suporte, micro-chanfro `0,4 mm`).
  - `Ceramic Grey - PECAS COM SUPORTE (Base 26s)` → para miniaturas, estatuetas, M4 18× ou qualquer peça sobre raft/suportes.
- [ ] Reabrir a nova `Scream_Bic_Sleeve_2_LISO.stl` no CHITUBOX e confirmar `intersect = 0`.
- [ ] Definir orientação/suportes conforme `docs/regras-resina.md` (peça oca/tubo; verificar drenagem e suction cups) e registrar os parâmetros reais da impressão neste log.
- [ ] Após imprimir, atualizar este registro com resina, lote, temperatura, película, perfil, exposições e resultado.

---

## 5. Aprendizados

- Validar apenas com `trimesh.is_watertight`/`is_volume` **não** detecta autointerseções: uma malha pode ser fechada e ainda ter faces que se cruzam (caso da v1).
- O detector com cKDTree por raio de bbox estourava memória em malhas com triângulos muito longos; sweep-and-prune de AABBs resolveu com baixo tempo/memória.
- Reconstrução paramétrica com gmsh exige `setTransfiniteCurve(line, 2)` em cada segmento de contorno para evitar T-junctions e vazamentos.
