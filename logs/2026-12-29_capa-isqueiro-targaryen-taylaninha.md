# Registro de Edição de Malha — Capa BIC Targaryen personalizada (`Targaryen_Bic_Sleeve_2_TAYLANINHA_DO_PODER.stl`)

> Registro de **edição geométrica e validação** (peça ainda **não fatiada/impressa**). Preenchido conforme `logs/TEMPLATE.md`.

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `2026-12-29` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | Cópia personalizada da capa Targaryen (Game of Thrones) — frente preservada; traseira reorganizada |
| **Arquivo original (intocado)** | `Capa_GameOfThrones\STL_PARA_IMPRIMIR\Targaryen_Bic_Sleeve_2.stl` |
| **Arquivo gerado** | `Capa_GameOfThrones\STL_PARA_IMPRIMIR\Targaryen_Bic_Sleeve_2_TAYLANINHA_DO_PODER.stl` |
| **Resultado da validação STL** | **APROVADO** (`scripts/validar_stl.py`, saída `0`): watertight, 1 corpo, 0 arestas de borda, 0 non-manifold, 0 faces degeneradas, **0 autointerseções** |
| **Resina utilizada** | `[VERIFICAR]` (peça ainda não impressa) |
| **Lote da resina** | `Não informado` |
| **Temperatura ambiente (°C)** | `Não informado` |
| **Película utilizada** | `[VERIFICAR]` |
| **Perfil de impressão** | `[VERIFICAR]` — conferir perfil CHITUBOX antes de fatiar (ver lembrete obrigatório no `AGENTS.md`) |
| **Resultado geral** | `Não impresso — edição/validação concluída em 2026-12-29` |

**Resumo em 1–2 linhas**:
- Frente (`-Y`) e cavidade interna idênticas à capa Targaryen original.
- Traseira (`+Y`): **TAYLANINHA DO PODER** no topo (mesma faixa z da frase antiga, 23,31 × 2,20 mm), **T** central reduzido a 92% (14,87 × 26,17 mm) e **FOGO E SANGUE** (tradução de FIRE AND BLOOD) na parte inferior (18,00 × 2,54 mm), em Impact com relevo 0,83 mm e espaçamentos simétricos de 7,83 mm.

---

## 2. Evidências por Critério (`scripts/validar_stl.py`)

| Critério | Status | Evidência |
| --- | --- | --- |
| Watertight / estanque | OK | `Watertight (estanque): SIM` |
| Componentes (corpos) | OK | `1` corpo |
| Arestas de borda | OK | `0` |
| Arestas non-manifold | OK | `0` |
| Faces degeneradas | OK | `0` |
| Autointerseções entre triângulos | OK | **`0` pares** |
| Winding / normais | OK | `Winding/Normais OK: SIM`, normais invertidas: `NÃO` |
| Volume válido | OK | `SIM` — `10.799.245 mm³` (`10,799 mL`), original `10.799.807 mm³` (`-0,005%`) |
| Número de Euler | OK | `0` |
| Envelope na Saturn 3 Ultra (218,88 × 122,88 × 260 mm) | OK | Cabe com folga |
| Espessura local (`--check-thickness`) | ALERTA (não crítico) | Pct5 `0,770 mm` / mediana `2,055 mm`; original também alerta (`Pct5 1,038 mm`, mínimo `0,012 mm`) por causa dos relevos finos das letras |
| Fatiamento / impressão física | `NAO VERIFICADO` | Peça ainda não fatiada nem impressa |

**Métricas da malha final**:
- Vértices / faces: `131.156 / 262.312` (original: `125.108 / 250.216`)
- Dimensões: `29,302 × 20,606 × 71,200 mm` (idênticas ao original)
- SHA-256: `DD64ADE44479EC8259DB9692DC7CC1C97BB490D11160B8BBA5DE4F949482449B`

---

## 3. Design e Construção

| Etapa | Decisão / Resultado |
| --- | --- |
| Remoção do relevo antigo (`+Y`) | Interseção booleana (`manifold3d`) da malha original com o semi-espaço conformado `y <= base(x)`, com `base(x)` extraído da seção externa da malha em `z = 18 mm` (região sem relevo; perfil extrudado em z). Removeu frase antiga + T até a superfície do corpo, sem tocar frente (`-Y`), cavidade ou bevels |
| Novos relevos | Glifos do Impact convertidos em polígonos 2D (Blender FONT → MESH → projeção XY → `unary_union` Shapely); sólidos de grade conformes `y = base(x) + 0,83 mm` (células de 0,06 mm nos textos e grade não uniforme no T), com paredes verticais e base enterrada `0,65 mm` no corpo; união via `manifold3d` + `simplify(1e-4)` |
| Layout traseiro (z de baixo para cima) | `FOGO E SANGUE`: z `10,73–13,27 mm` (18,00 mm largura); `T`: z `21,10–47,27 mm` (0,92× o original); `TAYLANINHA DO PODER`: z `55,10–57,30 mm` (23,31 mm largura). Folgas iguais de `7,83 mm` entre textos e T |
| Orientação do texto | Na face `+Y` (vista por fora), o texto precisa ser espelhado em X no espaço do modelo para ler corretamente; confirmado por render ortográfico da traseira antes de fechar |
| Preservação física | Frente (`-Y`), cavidade interna, abertura, furo e bevels preservados; bounds X/Y/Z e encaixe inalterados |
| Previews | `Targaryen_Bic_Sleeve_2_TAYLANINHA_orto_frente.png`, `..._orto_tras.png` e `..._preview_frente.png` / `..._preview_tras.png` entregues em `Capa_GameOfThrones\` |

---

## 4. Próximos Passos (Fatiamento / Impressão)

- [ ] Conferir o perfil ativo no CHITUBOX conforme `AGENTS.md`:
  - `Ceramic Grey - CHAVEIROS NA MESA (Base 18s)` → **apenas** para chaveiros chapados direto na mesa (`0°`, sem suporte, micro-chanfro `0,4 mm`).
  - `Ceramic Grey - PECAS COM SUPORTE (Base 26s)` → para miniaturas, estatuetas, M4 18× ou qualquer peça sobre raft/suportes.
- [ ] Abrir o STL no CHITUBOX e confirmar `intersect = 0`.
- [ ] Validar o `.goo`/`.ctb` com `scripts/validar_fatiado.py` antes de imprimir e registrar o resultado real após a impressão.
