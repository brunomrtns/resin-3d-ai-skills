# AGENTS.md — Manual Central do Repositório-Cérebro (Impressão 3D em Resina)

Este repositório é a base local de conhecimento técnico, documentação operacional, scripts determinísticos, Agent Skills e registros de impressão para fluxo de impressão 3D em resina (MSLA) no Windows 11 nativo.

Qualquer agente de IA (Antigravity, Claude, Devin, Codex, Cursor ou outro compatível) que abrir este projeto deve seguir integralmente as regras deste manual, sem depender de contexto externo de conversas anteriores.

---

## 1. Objetivo do Repositório

- Centralizar especificações verificadas do hardware e do ambiente local.
- Padronizar a preparação, validação geométrica, calibração e diagnóstico de falhas em impressão 3D de resina.
- Priorizar automação determinística via scripts (Python/CLI) em vez de estimativas subjetivas.
- Manter rastreabilidade histórica de testes, falhas, ajustes e aprendizados em `logs/`.
- Garantir arquitetura modular e independente de plataforma de IA, preparada para expansão futura (novos scripts, skills e integrações MCP).

---

## 2. Estrutura e Responsabilidade de Cada Pasta

| Caminho | Responsabilidade |
| --- | --- |
| `README.md` | Guia introdutório voltado a humanos (visão geral, hardware, como começar e status do ambiente). |
| `AGENTS.md` | Manual operacional e regras de governança voltados a agentes de IA. |
| `.gitignore` | Regras de versionamento Git: ignora arquivos 3D pesados, fatiados, ambientes virtuais, caches, segredos e `.env`, preservando documentação, scripts, skills e logs em Markdown. |
| `hardware/` | Inventário verificado do ambiente local Windows (`ambiente-local.md`) e especificações oficiais confirmadas do hardware de impressão e pós-processamento (`impressora.md`). |
| `docs/` | Conhecimento técnico de referência: regras de projeto/orientação/oco (`regras-resina.md`), calibração de exposição (`calibracao-resina.md`) e matriz de diagnóstico (`diagnostico-falhas.md`). |
| `skills/` | Agent Skills modulares no padrão `SKILL.md` (com frontmatter YAML `name` e `description`), reutilizáveis por diferentes agentes. |
| `scripts/` | Scripts determinísticos (Python/CLI) para validação, medição e automação reproduzível. |
| `mcps/` | Documentação de avaliação, compatibilidade e plano de integração futura de servidores MCP (`README.md`). |
| `logs/` | Histórico estruturado de impressões, testes de calibração, falhas e decisões, seguindo `logs/TEMPLATE.md`. |

---

## 3. Regras Fundamentais

1. **Precisão técnica**: nunca invente especificações, compatibilidades, versões ou resultados. Consulte `hardware/` e `docs/` ou fontes oficiais verificáveis. Quando um dado não estiver confirmado, marque explicitamente com `[VERIFICAR]`.
2. **Script-first**: sempre que uma verificação ou cálculo puder ser feito por script determinístico (ex.: `scripts/validar_stl.py`), execute o script em vez de estimar visualmente ou subjetivamente.
3. **Dados dinâmicos nunca fixados**: nunca codifique dentro de skills ou scripts fixos valores variáveis como IP da impressora, resina atual, lote, película instalada (ACF/PFA/FEP), temperatura ambiente, umidade ou tempos de exposição universais. Solicite ao usuário ou detecte em tempo de execução.
4. **Windows 11 nativo**: todos os caminhos, comandos PowerShell e scripts devem funcionar nativamente no Windows 11. **Não utilize WSL.**
5. **Rastreabilidade**: registre impressões relevantes, calibrações, erros, diagnósticos e mudanças de parâmetros em `logs/` seguindo `logs/TEMPLATE.md`.
6. **Segurança e preservação**: não instale software, não altere configurações do sistema, não modifique parâmetros de impressão automaticamente e não execute comandos destrutivos sem confirmação explícita do usuário. Preserve arquivos existentes.
7. **Execução real**: nunca declare uma ferramenta instalada, um script validado ou uma tarefa concluída sem execução e verificação efetivas. Se uma dependência faltar, reporte claramente.
8. **Controle de versão**: nunca execute `git push --force`, nunca descarte histórico existente e não realize `commit` ou `push` para o remoto sem autorização explícita do usuário.

---

## 4. Como Executar Scripts no Windows 11

Consulte `hardware/ambiente-local.md` antes de executar qualquer ferramenta para confirmar o estado atual de instalação.

### Observação crítica sobre Python no Windows 11

- Prefira `python` ou `py -3.12` (ou o executável do ambiente virtual `.venv\Scripts\python.exe`, quando criado).
- **Evite `python3`** no Windows 11 quando o alias da Microsoft Store (`WindowsApps\python3.exe`) estiver ativo, pois ele falha sem executar o interpretador real.

### Exemplo de validação de STL

```powershell
# Com o ambiente virtual do projeto (recomendado após instalação de dependências)
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Caminho\Para\peca.stl"

# Informando unidade explicitamente (mm, cm, m, in)
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Caminho\Para\peca.stl" --unit cm

# Saída estruturada em JSON para consumo por agentes/automação
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Caminho\Para\peca.stl" --json
```

Se `trimesh` não estiver instalado no interpretador utilizado, o script retornará código de saída `3` e instruirá a instalação. Nunca simule a saída do script.

---

## 5. Como Utilizar as Agent Skills

Cada subpasta em `skills/<nome-da-skill>/` contém um arquivo `SKILL.md` autocontido. Antes de executar uma tarefa coberta por uma skill, leia o `SKILL.md` correspondente na íntegra.

| Skill | Arquivo | Quando usar |
| --- | --- | --- |
| `prep-malha-blender` | `skills/prep-malha-blender/SKILL.md` | Importação, escala, inspeção/reparo de malha, preparo de peças ocas e criação de furos de drenagem no Blender. |
| `validar-stl` | `skills/validar-stl/SKILL.md` | Validação geométrica determinística de arquivos `.stl` via `scripts/validar_stl.py` antes do fatiamento. |
| `diagnostico-e-log` | `skills/diagnostico-e-log/SKILL.md` | Coleta de sintomas de falha, consulta técnica, proposta de ajustes (com confirmação) e registro em `logs/`. |

Fluxo recomendado de ponta a ponta:

1. Preparar/reparar modelo (`prep-malha-blender`) → exportar `.stl`.
2. Validar malha (`validar-stl` via `scripts/validar_stl.py`) → aprovar ou retornar para correção.
3. Fatiar no fatiador instalado (consulte `hardware/ambiente-local.md` e `hardware/impressora.md`), aplicando regras de `docs/regras-resina.md` e parâmetros calibrados conforme `docs/calibracao-resina.md`.
4. Após impressão ou teste, registrar resultado e eventual diagnóstico (`diagnostico-e-log` + `logs/TEMPLATE.md`).

---

## 6. Como Consultar a Documentação

- **Capacidades/limites da máquina ou formatos fatiados**: consulte `hardware/impressora.md`.
- **Ferramentas, versões e caminhos neste PC**: consulte `hardware/ambiente-local.md`.
- **Orientação, oco, espessura de parede, suction cups e drenagem**: consulte `docs/regras-resina.md`.
- **Calibração de resina nova ou ajuste de exposição**: consulte `docs/calibracao-resina.md`.
- **Investigação de defeitos de impressão**: consulte `docs/diagnostico-falhas.md`.
- **Integrações MCP futuras**: consulte `mcps/README.md`.

---

## 7. Como Registrar Resultados e Logs

- Crie um novo arquivo em `logs/` copiando a estrutura de `logs/TEMPLATE.md`.
- Convenção recomendada de nome: `logs/AAAA-MM-DD_<slug-da-peca-ou-teste>.md` (ex.: `logs/2026-12-14_calibracao-resina-cinza-xp2.md`).
- Preencha todos os dados dinâmicos coletados (resina, lote, temperatura ambiente, película, perfil e parâmetros). Se algum dado não tiver sido medido ou informado, registre explicitamente como `[VERIFICAR]` ou `Não informado`.
- Consulte logs anteriores antes de sugerir novos testes com a mesma resina ou geometria semelhante.

---

## 8. Como Lidar com Informações Desconhecidas

- Nunca preencha lacunas com suposições apresentadas como fatos.
- Sinalize explicitamente o item pendente com `[VERIFICAR]` e informe o que precisa ser medido, inspecionado ou confirmado pelo usuário.
- Ao lidar com arquivos `.stl`, lembre-se de que o formato não carrega unidade física: confirme sempre a unidade esperada (geralmente `mm`) quando as dimensões resultantes parecerem atípicas.

---

## 9. Como Expandir o Repositório no Futuro

Para adicionar novos recursos sem quebrar a arquitetura existente:

- **Novo script determinístico**: adicione em `scripts/<acao_snake_case>.py`, com interface CLI clara (`argparse`), tratamento explícito de dependências, códigos de saída padronizados e suporte nativo a Windows 11. Documente dependências e uso no próprio script e em `AGENTS.md`.
- **Nova Agent Skill**: crie `skills/<nome-kebab-case>/SKILL.md` com frontmatter YAML (`name`, `description`), mantendo independência de dados dinâmicos e priorizando chamadas aos scripts de `scripts/`.
- **Novo documento técnico**: adicione em `docs/<tema-kebab-case>.md` e referencie-o neste `AGENTS.md`.
- **Novo hardware ou atualização de ambiente**: atualize `hardware/ambiente-local.md` (após auditoria real) ou adicione arquivos específicos em `hardware/`.
- **Nova integração MCP**: documente requisitos, compatibilidade com Windows 11 e limitações em `mcps/README.md` antes de qualquer instalação.
