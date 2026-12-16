---
name: validar-fatiado
description: Fluxo script-first para inspecionar arquivos fatiados (.goo e .ctb) antes de mandar para a impressora de resina, lendo automaticamente parâmetros do cabeçalho e detectando ilhas sem suporte, suction cups e resin traps via UVtoolsCmd (scripts/validar_fatiado.py e scripts/ler_fatiado.py).
---

# Skill: Validação Pós-Fatiamento (`.goo` / `.ctb`) (`validar-fatiado`)

Em impressão 3D de resina (MSLA), validar apenas o STL encontra erros de malha, mas **a maioria das falhas reais** (ilhas sem suporte, *suction cups*, *resin traps*) só aparece **depois do fatiamento**. Esta skill executa verificação determinística no arquivo `.goo` ou `.ctb` antes de colocá-lo na impressora.

> **Auto-atualização**: antes de começar, rode `.\scripts\sync_repo.ps1`. Se surgir melhoria ou solução reutilizável, siga `.agents/skills/evolucao-continua/SKILL.md`.

## Etapa 1 — Executar Validação Pós-Fatiamento

Execute no PowerShell nativo (a partir da raiz do repositório):

```powershell
# Inspeção completa (cabeçalho nativo + UVtoolsCmd para ilhas, suction cups e resin traps)
.\.venv\Scripts\python.exe scripts\validar_fatiado.py "C:\Fatiados\peca.goo"

# Inspeção + auto-reparo automático de ilhas/ventosas (gera peca_reparado.goo e revalida sem sobrescrever o original)
.\.venv\Scripts\python.exe scripts\validar_fatiado.py "C:\Fatiados\peca.goo" --auto-repair

# Saída em JSON para automação
.\.venv\Scripts\python.exe scripts\validar_fatiado.py "C:\Fatiados\peca.ctb" --auto-repair --json
```

> **Dica**: o script funciona mesmo com `python` puro do sistema (não exige `trimesh`), mas precisa do `UVtoolsCmd.exe` para detecção camada por camada.

### Interpretação dos códigos de saída

| Código | Significado | Ação do Agente |
| --- | --- | --- |
| `0` | Fatiado aprovado (zero problemas críticos no UVtools) | Mostrar resumo (tempo estimado, volume de resina em mL, exposição normal/base) e liberar para impressão. |
| `1` | **Problemas críticos encontrados** (ilhas, *suction cups*, *resin traps*, camadas vazias ou altura excedida) | **Alertar antes de imprimir.** Listar quantidade por categoria e camadas afetadas; explicar o que corrigir no CHITUBOX ou no UVtools (conforme `docs/regras-resina.md`). |
| `2` | Erro de arquivo/formato | Confirmar caminho e integridade do `.goo`/`.ctb`. |
| `3` | `UVtoolsCmd` não instalado | Apresentar os parâmetros extraídos do cabeçalho (que já funcionam sem UVtools) e oferecer a instalação via `.\scripts\setup_env.ps1 -InstallUVtools` (somente com confirmação do usuário). |

---

## Saída Obrigatória em Tabela (Evidência por Critério)

Entregue sempre a tabela com os dados reais do script. Se `UVtoolsCmd` não estiver instalado (código `3`), os itens de camada saem explicitamente como **`NAO VERIFICADO`** (nunca como "OK"):

| Critério | Status | Evidência (saída real do script) |
| --- | --- | --- |
| Cabeçalho `.goo`/`.ctb` (exposição, camada, tempo, mL) | `PASS` / `ALERTA` | Ex.: `0.05 mm · 2.6 s / 28 s base · 3h12 · 48.5 mL` |
| Ilhas sem suporte (`Island`) | `PASS` / `FALHA` / `NAO VERIFICADO` | Ex.: `0 ilhas` (ou `4 ilhas -> auto-reparado em *_reparado.goo`) |
| Efeito ventosa (`SuctionCup`) | `PASS` / `FALHA` / `NAO VERIFICADO` | Ex.: `0 suction cups` |
| Bolsões de resina (`ResinTrap`) | `PASS` / `FALHA` / `NAO VERIFICADO` | Ex.: `0 resin traps` |
| Tempo de repouso (`Wait Before Cure`) | `PASS` / `ALERTA` / `NAO VERIFICADO` | Ex.: `1.0 s` (alertar se `0 s` em peça grande) |

**Veredito explícito**: `APROVADO` (código `0`) · `APROVADO APOS AUTO-REPARO` · `REPROVADO` (código `1`) · `NAO VERIFICADO` (código `3`, sem UVtools).

---

## Etapa 2 — Gerar Log Automático (Zero Burocracia)

Se o usuário for imprimir o arquivo (ou acabou de imprimir), gere o log automaticamente a partir do cabeçalho binário sem fazê-lo digitar parâmetros do fatiador manualmente:

```powershell
.\.venv\Scripts\python.exe scripts\ler_fatiado.py "C:\Fatiados\peca.goo" --gerar-log --resina "Marca/Cor informada" --resultado "Em andamento"
```

---

## O que destacar para iniciantes

- **Ilhas (`Island`)**: qualquer pixel curado no ar sem suporte vai ficar colado na película (ACF/PFA/FEP) e pode riscar ou quebrar o LCD na próxima descida. Corrigir adicionando suporte no CHITUBOX ou usando detecção/reparo de ilhas no UVtools.
- **Efeito ventosa (`SuctionCup`)**: indica cavidade fechada sem respiro voltado para a mesa. Abrir furo de respiro próximo ao início da cavidade (ver `docs/regras-resina.md`).
- **Bolsão de resina (`ResinTrap`)**: cavidade interna que retém resina líquida — causa rachaduras dias/semanas depois.
- **Tempo de repouso (`Wait Before Cure` = 0 s)**: avisar se estiver zerado em peças grandes ou resinas viscosas.
