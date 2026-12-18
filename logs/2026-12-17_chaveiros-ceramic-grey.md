# Registro de Impressão / Calibração — Chaveiros Alacran / Gelato (ELEGOO Ceramic Grey)

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `2026-12-17` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | `Chaveiros Alacran (Brasão 60mm, Folha 62mm) + Frozen Gelato Tag 55mm` |
| **Arquivo STL / Fatiado** | `Chaveiro_Alacran_Brasao_60mm corrigido.stl`, `Chaveiro_Alacran_Folha_62mm corrigido.stl`, `01_frozen_gelato_tag_55mm.stl` |
| **Resultado da validação STL** | `Aprovado (todos watertight=True, 1 corpo, base plana Z=0.000)` |
| **Dimensões (X × Y × Z mm) / Volume (mL)** | `Brasão 50.65×59.99×4.96mm (6.76mL) / Folha 53.48×61.98×4.80mm (6.02mL) / Tag 54.91×31.58×4.70mm (3.95mL)` |
| **Resina utilizada** | `ELEGOO Water Washable Ceramic Grey` |
| **Lote da resina** | `Não informado` |
| **Temperatura ambiente (°C)** | `~23 °C` |
| **Película utilizada** | `[VERIFICAR] (original Saturn 3 Ultra / FEP-ACF)` |
| **Perfil de impressão** | `CHITUBOX 2025 — perfil [16] "water washable polypolimer reisn grey ceramic"` |
| **Resultado geral** | `Tentativa 1: Falha (retângulo inteiro no tanque após Tank Clean de 60s) | Tentativa 2: Sucesso com adesão excessiva à plataforma` |

---

## 2. Parâmetros Relevantes de Fatiamento (Perfil `[16]` CHITUBOX)

| Parâmetro | Valor (Tentativa 2 — Sucesso, difícil de remover) | Ajuste Aprovado (Próxima Rodada) |
| --- | --- | --- |
| **Altura de camada (mm)** | `0.05` | `0.05` (mantido) |
| **Camadas base (Bottom Layers)** | `3` | `3` (mantido) |
| **Exposição base (s)** | `32.0` | **`24.0`** *(reduzido para facilitar remoção na mesa gravada a laser)* |
| **Camadas de transição** | `4` | `4` (mantido) |
| **Exposição normal (s)** | `3.10` | `3.10` (mantido — chaveiro saiu perfeito) |
| **Lift Distance (mm)** | `3.0 + 4.0` (`7.0 mm` total) | `3.0 + 4.0` (mantido) |
| **Lift Speed (mm/min)** | `90 / 320` | `90 / 320` (mantido) |
| **Rest Time After Retract (s)** | `1.0` | `1.0` (mantido) |
| **Orientação** | `Deitados direto na mesa (0°, sem suporte)` | `Deitados direto na mesa (0°, sem suporte)` |

---

## 3. Problemas Identificados

- [x] Resina curada presa na película (Tentativa 1: retângulo inteiro liso após ciclo de Tank Clean de 1 minuto)
- [x] Outro: Adesão excessivamente forte à plataforma gravada a laser na Tentativa 2 (`32.0 s` de exposição base em peça chapada direto no plate)

**Observações visuais e medições**:
- Tentativa 1: película retangular lisa cobrindo o fundo inteiro do tanque, sem formato dos chaveiros, mesa vazia (ocorrida logo após Tank Clean de 60 s).
- Tentativa 2: chaveiro saiu perfeito em todos os detalhes, porém extremamente travado na plataforma mesmo após aplicação de álcool.

---

## 4. Diagnóstico

- **Referência consultada**: `docs/diagnostico-falhas.md` e `docs/calibracao-resina.md`.
- **Hipótese principal (Tentativa 1)**: Tank Clean excessivo de `60 s` (recomendado na Saturn 3 Ultra: `10–15 s`) deixou película retangular / interferiu antes da impressão.
- **Hipótese principal (Tentativa 2)**: Exposição base de `32.0 s` somada à grande área plana direta na mesa gravada a laser (`11–16 cm²` por chaveiro) gerou adesão excessiva.

---

## 5. Ajustes Realizados (Confirmados pelo Usuário)

- **Rodada 1 (`24.0 s`)**: `bottomlayerexposuretime` reduzido de `32.0 s` → `24.0 s`. Resultado: segurou 100% firme, ficou menos trabalhoso para remover que `32 s`, porém ainda difícil em peças chapadas sem chanfro (gerou leve arranhão no plate).
- **Rodada 2 (Perfis separados + micro-chanfro `0,40 mm`)**:
  - Criados dois perfis nomeados no CHITUBOX para evitar confusão:
    - `[16] Ceramic Grey - PECAS COM SUPORTE (Base 26s)` (`4` camadas base, `5` transição, `26.0 s` base, `3.10 s` normal)
    - `[17] Ceramic Grey - CHAVEIROS NA MESA (Base 18s)` (**ativo agora**, `3` camadas base, `4` transição, `18.0 s` base, `3.10 s` normal)
  - Aplicado micro-chanfro de `0,40 mm` a 45° na borda inferior dos STLs chapados (Alacran e Frozen Gelato) para encaixe suave da espátula sem arranhar o plate.
- Confirmado pelo usuário em `2026-12-17`.

---

## 6. Aprendizados para Futuras Impressões

- Na Elegoo Saturn 3 Ultra 12K, **nunca usar Tank Clean de 60 s**; limitar a **10–15 s** e sempre remover a película curada antes de iniciar nova impressão.
- Para peças chapadas direto na mesa gravada a laser sem raft chanfrado, `32 s` de exposição base trava forte demais; reduzir para faixa de `22–26 s` e usar água morna (~50 °C) ou congelador (15–20 min em saco fechado) para remoção segura sem quebrar peças.
