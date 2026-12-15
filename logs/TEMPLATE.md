# Registro de Impressão / Calibração

> **Atalho recomendado (zero digitação manual)**: se você tiver o arquivo `.goo` ou `.ctb`, gere este log já preenchido automaticamente rodando:
> ```powershell
> .\.venv\Scripts\python.exe scripts\ler_fatiado.py "C:\Fatiados\peca.goo" --gerar-log --resina "Marca/Cor" --resultado "Sucesso"
> ```
>
> Se preencher manualmente, copie para `logs/AAAA-MM-DD_<slug>.md`. Use **Modo Rápido** (Seção 1) para o dia a dia e preencha a Seção 3 apenas quando houver falha.

---

## 1. Modo Rápido (Essencial)

| Campo | Valor |
| --- | --- |
| **Data** | `AAAA-MM-DD` |
| **Peça / Teste** | `[Nome da peça ou teste de calibração]` |
| **Arquivo fatiado (`.goo` / `.ctb`)** | `[nome_arquivo.goo]` |
| **Resina utilizada** | `[Marca / Modelo / Cor]` |
| **Exposição normal / base / camada** | `[ex.: 2.5 s / 28 s / 0.05 mm]` |
| **Temperatura ambiente / Película** | `[ex.: 24 °C / ACF]` *(ou `Não informado`)* |
| **Resultado geral** | `[Sucesso / Sucesso Parcial / Falha]` |

**Resumo em 1–2 linhas (ou o que mudou para a próxima)**:
- `[Ex.: Saiu perfeita; ou faltaram 2 pinos no XP2 -> subir exposição +0.2 s]`

---

## 2. Parâmetros Detalhados do Fatiador *(preenchido automaticamente por `scripts/ler_fatiado.py --gerar-log`)*

| Parâmetro | Valor |
| --- | --- |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Fatiador / Perfil** | `[Fatiador + versão + perfil]` |
| **Camadas base / Transição** | `[qtd base / qtd transição]` |
| **Lift Distance / Lift Speed** | `[mm / mm/min]` |
| **Retract Speed** | `[mm/min]` |
| **Wait Before Cure / Light-off** | `[tempo s]` |
| **Anti-Aliasing / Grey / Blur** | `[configuração]` |
| **Volume / Tempo estimado** | `[mL / duração]` |
| **Peça oca / Espessura / Furos** | `[Maciça ou Oca: X mm, furos Y mm]` |
| **Lavagem e Pós-cura (Mercury Plus V3.0)** | `[solvente, tempo lavagem, tempo cura]` |

---

## 3. Diagnóstico *(preencher apenas se houve falha)*

- [ ] Falha de adesão à plataforma
- [ ] Delaminação
- [ ] Suportes rompidos
- [ ] Peça deformada / empenamento
- [ ] Subexposição ou superexposição
- [ ] Elevação / deslocamento de camadas (*layer shift*)
- [ ] Resina curada presa na película
- [ ] Falha de drenagem / efeito ventosa em peça oca
- [ ] Outro: `[descrever objetivamente]`

- **Hipótese principal**: `[Causa mais provável baseada em docs/diagnostico-falhas.md]`
- **Ajuste confirmado pelo usuário (1 variável por rodada)**: `[antes -> depois]`
- **Aprendizado**: `[Lição rápida para futuras impressões com esta resina]`
