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
| **Resultado da validação STL** | **APROVADO** (`scripts/validar_stl.py`, saída `0`): watertight, 1 corpo, 0 arestas de borda, 0 non-manifold, 0 faces degeneradas, **0 autointerseções** e **sem alerta de espessura** |
| **Resina utilizada** | `[VERIFICAR]` (peça ainda não impressa) |
| **Lote da resina** | `Não informado` |
| **Temperatura ambiente (°C)** | `Não informado` |
| **Película utilizada** | `[VERIFICAR]` |
| **Perfil de impressão** | `[VERIFICAR]` — conferir perfil CHITUBOX antes de fatiar (ver lembrete obrigatório no `AGENTS.md`) |
| **Resultado geral** | `Não impresso — edição/validação concluída em 2026-12-29` |

**Resumo em 1–2 linhas**:
- Frente (`-Y`), cavidade interna, bevels e encaixe preservados; alteração restrita à traseira (`+Y`).
- Traseira (`+Y`): **TAYLANINHA DO PODER** no topo, **T** central reduzido a 92% e **FOGO E SANGUE** na parte inferior, em Impact, com topo dos glifos a 0,83 mm acima da superfície original e placas conformadas de 0,60 mm sob as duas linhas de texto para eliminar o alerta de espessura fina.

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
| Volume válido | OK | `SIM` — `10.782,563 mm³` (`10,783 mL`), original `10.799,807 mm³` (`-0,16%`) |
| Número de Euler | OK | `0` |
| Envelope na Saturn 3 Ultra (218,88 × 122,88 × 260 mm) | OK | Cabe com folga |
| Espessura local (`--check-thickness`) | **OK (sem alerta)** | Min / Pct5 / Mediana: `0,082 / 1,633 / 2,055 mm` (limiar `1,20 mm`, 600/600 raios); original: Pct5 `1,038 mm` (já alertava) |
| Fatiamento / impressão física | `NAO VERIFICADO` | Peça ainda não fatiada nem impressa |

**Métricas da malha final**:
- Vértices / faces: `53.266 / 106.532` (original: `125.108 / 250.216`; versão anterior com slivers: `131.156 / 262.312`)
- Dimensões: `29,301 × 20,606 × 71,200 mm` (idênticas ao original)
- Qualidade de malha: `59` faces com área `< 1e-4 mm²` (original tinha `63`), menor área `2,05e-6 mm²`, menor aresta `1,05e-3 mm`, `0` arestas `< 1e-3 mm`
- SHA-256 do STL final: `A1C6E4D516E73BC0D24F1698D9E2460715231D019E99A9D01C5A2BE155E06786`
- SHA-256 do STL original (intocado): `46A476D686E8B1A1F856B0DA00F6305D93B1D57B10F4D464D45F759C03775C9C`

---

## 3. Design e Construção

| Etapa | Decisão / Resultado |
| --- | --- |
| Remoção do relevo antigo (`+Y`) | Perfil externo `base(x)` extraído da seção em `z = 18 mm` e simplificado com `LineString.simplify(0,002)` (375 → 62 nós, erro máximo ~0,0016 mm). Interseção booleana (`manifold3d`) com semi-espaço conformado recuado em `δ = 0,03 mm`: fronteira em `y = base(x) - 0,03` (nunca coplanar à superfície traseira), extrudada de `z = -1` a `72,2 mm`. Removeu frase e T antigos sem tocar frente, cavidade ou bevels |
| Correção dos slivers / `intersect` | A versão anterior usava fronteira exatamente em `y = base(x)`, gerando coplanaridade, retriangulação e `2.125` faces `< 1e-4 mm²` (`166` arestas `< 1e-3 mm`). Com o recuo `δ = 0,03 mm` + `simplify(5e-5)` no corpo e `simplify(0,001)` na união final, a malha caiu para `106.532` faces e `59` faces minúsculas, sem autointerseções |
| Novos relevos | Glifos do Impact convertidos em polígonos 2D e simplificados (`0,003 mm`, topologia preservada); `NAME` e `PHRASE` extrudados como prismas (`CrossSection`) com base enterrada `0,65 mm`; `T` construído em grade conforme de 33 células. União via `manifold3d` (`+`) e `simplify(0,001)` |
| Correção do alerta de espessura fina | Paredes verticais dos textos têm espessura aparente de 0,3–0,8 mm no raycast e, somadas aos relevos finos originais da frente, derrubavam o Pct5 para `0,770 mm`. Foram adicionadas **placas conformadas de 0,60 mm** sob cada linha de texto (`TAYLANINHA DO PODER` e `FOGO E SANGUE`), com margem de `0,25 mm` ao redor da caixa do texto; o topo dos glifos permanece em `0,83 mm` acima da superfície original (ou seja, `0,26 mm` acima da placa). O `T` (traços largos) não recebeu placa e permanece com `0,83 mm`. Pct5 subiu para `1,633 mm` sem alerta |
| Layout traseiro (z de baixo para cima) | `FOGO E SANGUE`: z `10,73–13,27 mm` (18,00 mm largura); `T`: z `21,10–47,27 mm` (0,92× o original); `TAYLANINHA DO PODER`: z `55,10–57,30 mm` (23,31 mm largura). Folgas iguais de `7,83 mm` entre textos e T |
| Orientação do texto | Na face `+Y` (vista por fora), o texto é espelhado em X no espaço do modelo para ler corretamente; confirmado por render ortográfico da traseira e preview 3/4 |
| Preservação física | Frente (`-Y`), cavidade interna, abertura, furo e bevels preservados; bounds X/Y/Z e encaixe inalterados. O envelope `Y` máximo (`10,228 mm`) coincide com o original |
| Previews | `Targaryen_Bic_Sleeve_2_TAYLANINHA_orto_frente.png`, `..._orto_tras.png` e `..._preview_frente.png` / `..._preview_tras.png` atualizados em `Capa_GameOfThrones\` |

---

## 4. Próximos Passos (Fatiamento / Impressão)

- [ ] Conferir o perfil ativo no CHITUBOX conforme `AGENTS.md`:
  - `Ceramic Grey - CHAVEIROS NA MESA (Base 18s)` → **apenas** para chaveiros chapados direto na mesa (`0°`, sem suporte, micro-chanfro `0,4 mm`).
  - `Ceramic Grey - PECAS COM SUPORTE (Base 26s)` → para miniaturas, estatuetas, M4 18× ou qualquer peça sobre raft/suportes.
- [ ] Abrir o STL no CHITUBOX e confirmar `intersect = 0`.
- [ ] Validar o `.goo`/`.ctb` com `scripts/validar_fatiado.py` antes de imprimir e registrar o resultado real após a impressão.
