# Registro de Impressão / Calibração

> **Como usar este modelo**: copie este arquivo para `logs/AAAA-MM-DD_<slug-da-peca>.md` (ex.: `logs/2026-12-14_calibracao-xp2-cinza.md`). Preencha os campos reais observados; use `[VERIFICAR]` ou `Não informado` quando algum dado não tiver sido medido. Nunca invente valores.

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `AAAA-MM-DD` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | `[Nome da peça ou teste de calibração]` |
| **Arquivo STL / Fatiado** | `[nome_arquivo.stl / nome_arquivo.goo ou .ctb]` |
| **Resultado da validação STL** | `[Aprovado / Alertas / Não executado]` |
| **Dimensões (X × Y × Z mm) / Volume (mL)** | `[X × Y × Z mm | V mL]` |
| **Resina utilizada** | `[Marca / Modelo / Cor]` |
| **Lote da resina** | `[Código do lote ou Não informado]` |
| **Temperatura ambiente (°C)** | `[XX °C (e temperatura da resina, se medida)]` |
| **Película utilizada** | `[ACF / PFA (nFEP) / FEP — estado/uso aproximado]` |
| **Perfil de impressão** | `[Fatiador + versão + nome do perfil + formato .goo/.ctb]` |
| **Resultado geral** | `[Sucesso / Sucesso Parcial / Falha]` |

---

## 2. Parâmetros Relevantes de Fatiamento

| Parâmetro | Valor |
| --- | --- |
| **Altura de camada (mm)** | `[ex.: 0.05]` |
| **Camadas base (Bottom Layers)** | `[qtd]` |
| **Exposição base (s)** | `[tempo]` |
| **Camadas de transição** | `[qtd / tipo]` |
| **Exposição normal (s)** | `[tempo]` |
| **Lift Distance (mm)** | `[estágio 1 + estágio 2]` |
| **Lift Speed (mm/min)** | `[estágio 1 / estágio 2]` |
| **Retract Speed (mm/min)** | `[estágio 1 / estágio 2]` |
| **Tempo de repouso / Wait Before Print (s)** | `[tempo]` |
| **Anti-Aliasing / Grey Level / Blur** | `[configuração]` |
| **Peça oca / Espessura / Furos** | `[Maciça ou Oca: X mm, furos Y mm]` |
| **Lavagem e Pós-cura (Mercury Plus V3.0)** | `[solvente, tempo de lavagem, tempo de cura]` |

---

## 3. Problemas Identificados

- [ ] Nenhum problema identificado
- [ ] Falha de adesão à plataforma
- [ ] Delaminação
- [ ] Suportes rompidos
- [ ] Peça deformada / empenamento
- [ ] Subexposição ou superexposição
- [ ] Elevação / deslocamento de camadas (*layer shift*)
- [ ] Resina curada presa na película
- [ ] Falha de drenagem / efeito ventosa em peça oca
- [ ] Outro: `[descrever objetivamente]`

**Observações visuais e medições**:
- `[Descreva onde o defeito ocorreu, lado da mesa, altura aproximada, aspecto das bordas/furos/suportes, medidas com paquímetro se houver.]`

---

## 4. Diagnóstico

- **Referência consultada**: `docs/diagnostico-falhas.md` / `docs/regras-resina.md` / `docs/calibracao-resina.md`
- **Hipótese principal**: `[Causa mais provável baseada nas evidências]`
- **Hipóteses secundárias**: `[Outras causas a descartar]`
- **Verificações realizadas**: `[O que foi checado na máquina, tanque, fatiado ou malha]`

---

## 5. Ajustes Realizados (Confirmados pelo Usuário)

> Registre exatamente o que foi alterado para a próxima tentativa (preferencialmente 1 variável principal por rodada).

- `[Parâmetro ou ação anterior -> novo valor/ação]`
- `[Confirmado pelo usuário em AAAA-MM-DD]`

---

## 6. Aprendizados para Futuras Impressões

- `[Lição objetiva para reaproveitar com esta resina, geometria ou condição de temperatura/película]`
