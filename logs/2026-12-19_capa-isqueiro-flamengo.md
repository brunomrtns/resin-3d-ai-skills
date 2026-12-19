# Registro de Preparo de Malha — Capa de Isqueiro BIC Flamengo `Flamengo_Bic_Sleeve_2.stl`

> Registro de **modelagem/reparo e validação geométrica** (peça ainda **não impressa**). Preenchido conforme `logs/TEMPLATE.md`.

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `2026-12-19` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | Capa de isqueiro BIC Flamengo — relevo frontal no mesmo lado (`-Y`) do rosto Ghostface original: escudo CRF, “MENGÃO”, “1895”, faixas e moldura |
| **Arquivo STL** | `capa de isqueiros\Flamengo_Bic_Sleeve_2.stl` |
| **Base utilizada** | `capa de isqueiros\Scream_Bic_Sleeve_2_LISO.stl` (v2, validada; original `Scream_Bic_Sleeve_2.stl` preservado) |
| **Resultado da validação STL** | **APROVADO** (`scripts/validar_stl.py`, saída `0`): watertight, 1 corpo, 0 arestas de borda, 0 non-manifold, 0 faces degeneradas, **0 autointerseções** |
| **Dimensões (X × Y × Z mm) / Volume (mL)** | `29.301 × 19.455 × 71.200 mm` — `10535.5 mm³` (`10.536 mL`) — volume confiável |
| **Resina utilizada** | `[VERIFICAR]` (não informada — peça ainda não impressa) |
| **Lote da resina** | `Não informado` |
| **Temperatura ambiente (°C)** | `Não informado` |
| **Película utilizada** | `[VERIFICAR]` |
| **Perfil de impressão** | `[VERIFICAR]` — conferir perfil CHITUBOX antes de fatiar (ver lembrete obrigatório no `AGENTS.md`) |
| **Resultado geral** | `Não impresso — modelagem/validação geométrica concluída em 2026-12-19` |

**Resumo em 1–2 linhas**:
- Relevo Flamengo gravado em relevo sobre a face frontal `-Y` da capa lisa; malha final validada com `pairs = 0`, previews em 4 ângulos em `previews/capa-flamengo/`.

---

## 2. Evidências por Critério (`scripts/validar_stl.py`)

| Critério | Status | Evidência |
| --- | --- | --- |
| Watertight / estanque | OK | `Watertight: SIM` |
| Componentes (corpos) | OK | `1` corpo |
| Arestas de borda | OK | `0` |
| Arestas non-manifold | OK | `0` |
| Faces degeneradas | OK | `0` |
| Autointerseções entre triângulos | OK | **`0` pares** |
| Winding / normais | OK | `Winding/Normais OK: SIM`, normais invertidas: `NÃO` |
| Volume válido | OK | `SIM` — `10535.5 mm³` (`10.536 mL`) [confiável] |
| Vértices / Faces | OK | `17.424 / 34.848` |
| Dimensões (mm) | OK | `29.301 × 19.455 × 71.200` |
| Número de Euler | OK | `0` |
| Envelope na Saturn 3 Ultra (218,88 × 122,88 × 260 mm) | OK | Cabe com folga (`29,301 × 19,455 × 71,200 mm`) |
| Fatiamento / impressão física | `NAO VERIFICADO` | Peça ainda não fatiada nem impressa |

**SHA-256**:
- Final `Flamengo_Bic_Sleeve_2.stl`: `1AF7D60D9BD39B0457BACE63664FAE7F0A2C589499C906F90B25CF60D6B5D37F`
- Base `Scream_Bic_Sleeve_2_LISO.stl`: `17F38FD8F4D48CB180F39A970C3AB65C4151C10AC873BEBF1C69F11456E39D04`
- Original `Scream_Bic_Sleeve_2.stl` preservado: `274176217F9BB6E88F4E3C3B05E123C583B6C282DAA7A7A0AF9EC1A112F8FE13`

---

## 3. Construção e Correções

| Etapa | Decisão / Resultado |
| --- | --- |
| Lado da arte | Confirmado pela malha original: o rosto Ghostface está na face `-Y`; o relevo Flamengo foi colocado na face `-Y` (frente), com leitura correta sem espelho em X |
| Relevo | Escudo CRF em 3 níveis (preto `0,68 mm`, vermelho `0,40 mm`, branco `0,12 mm`), moldura `0,32 mm`, textos “MENGÃO”/“1895” e faixas `0,20–0,45 mm`; embed `0,02 mm`; grade `0,07 mm` |
| Tentativa inicial (descartada) | Boolean `EXACT` do Blender em placa única gerou `152` autointerseções e `7` faces degeneradas (reprovado, saída `1`) |
| Solução final | Placa fechada gerada em Blender headless e unida ao corpo LISO via `manifold3d` (`status = No error`), seguida de `simplify(1e-4 mm)`; mantém cavidades, abertura oval, furo inferior e gravação interna “MPS” da base |
| Volume vs. base LISO | `+262,45 mm³` (`+2,55%`) — volume do relevo frontal; envelope Y passou de `18,796` para `19,455 mm` (relevo máximo `0,66 mm`) |
| Previews | `previews/capa-flamengo/Flamengo_Bic_Sleeve_2_preview_{frente,tras,perfil,inferior}.png` via `scripts/render_preview.py --views 4 --res 640`; `frente` exibe a arte Flamengo legível |

---

## 4. Próximos Passos (Fatiamento / Impressão)

- [ ] Conferir o perfil ativo no CHITUBOX conforme `AGENTS.md`:
  - `Ceramic Grey - CHAVEIROS NA MESA (Base 18s)` → **apenas** para chaveiros chapados direto na mesa (`0°`, sem suporte, micro-chanfro `0,4 mm`).
  - `Ceramic Grey - PECAS COM SUPORTE (Base 26s)` → para miniaturas, estatuetas, M4 18× ou qualquer peça sobre raft/suportes.
- [ ] Reabrir `Flamengo_Bic_Sleeve_2.stl` no CHITUBOX e confirmar `intersect = 0`.
- [ ] Definir orientação/suportes conforme `docs/regras-resina.md` (peça oca/tubo: verificar drenagem, suction cups e resin traps) e validar o `.goo`/`.ctb` com `scripts/validar_fatiado.py` antes de imprimir.
- [ ] Após imprimir, gerar/atualizar o log com `scripts/ler_fatiado.py --gerar-log` (resina, lote, temperatura, película, perfil, exposições e resultado real).
