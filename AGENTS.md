# AGENTS.md — Manual Central do Repositório-Cérebro (Impressão 3D em Resina)

Este repositório é a base local de conhecimento técnico, documentação operacional, scripts determinísticos, Agent Skills e registros de impressão para fluxo de impressão 3D em resina (MSLA) no Windows 11 nativo.

Qualquer agente de IA (Antigravity, Claude, Devin, Codex, Cursor ou outro compatível) que abrir este projeto deve seguir integralmente as regras deste manual, sem depender de contexto externo de conversas anteriores.

---

## 0. REGRA ABSOLUTA — Atualização Constante e Branch Única (`main`)

> **LEI INEGOCIÁVEL (execute ANTES de pesquisar, ler arquivos ou responder qualquer pedido):**

1. **Atualização Constante (sempre primeiro passo)**: antes de sair pesquisando no projeto, lendo arquivos ou rodando qualquer skill, execute **imediatamente**:
   ```powershell
   .\scripts\sync_repo.ps1
   ```
   *(Ou `git pull --rebase --autostash origin main` se fora do PowerShell.)*
2. **Alteração local ou conflito no `git pull` → RESOLVER E ATUALIZAR MESMO ASSIM**:
   - Pela regra de Evolução Contínua, não deveria sobrar alteração local sem push — mas **se acontecer** (ou se `sync_repo.ps1` retornar código `1` / `CONFLITO_DETECTADO`), **nunca pule a atualização**.
   - Inspecione o conflito (`git status` / `git diff`), resolva preservando as mudanças válidas locais e remotas, conclua o rebase/stash, commite o que for válido e garanta que a cópia local esteja sincronizada com `origin/main` antes de prosseguir.
3. **Branch única `main` — SEM PR / SEM MR / SEM branches paralelas (permissão pré-aprovada)**:
   - Este projeto utiliza **EXCLUSIVAMENTE a branch `main`**. **Nunca crie branches temporárias (`auto/...`, `feat/...`) e nunca abra Pull Request / Merge Request.**
   - **Permissão expressa e permanente do dono do repositório**: o agente de IA está **pré-autorizado** a executar `git add`, `git commit` e `git push origin main` diretamente na `main` para toda melhoria, correção, aprendizado, perfil validado ou log sanitizado que produzir.
   - **Proteções que continuam valendo**: continua proibido `git push --force`, apagar histórico existente ou commitar dados sensíveis/pessoais (`hardware/ambiente-local.md`, `.env`, credenciais, arquivos 3D pesados).

---

## 1. Objetivo do Repositório

- Centralizar especificações verificadas do hardware e do ambiente local.
- Padronizar a preparação, validação geométrica, validação pós-fatiamento (`.goo`/`.ctb`), calibração rápida e diagnóstico de falhas em impressão 3D de resina.
- Priorizar automação determinística via scripts (Python/CLI + Blender headless + UVtools) em vez de estimativas subjetivas.
- Manter rastreabilidade histórica de testes, falhas, ajustes e aprendizados em `logs/` **com o mínimo de atrito** (extraindo parâmetros automaticamente do arquivo fatiado sempre que disponível).
- Garantir arquitetura modular e independente de plataforma de IA, preparada para expansão futura.

---

## 2. Estrutura e Responsabilidade de Cada Pasta

| Caminho | Responsabilidade |
| --- | --- |
| `README.md` | Guia introdutório voltado a humanos (visão geral, hardware, setup rápido em 1 comando e exemplos). |
| `AGENTS.md` | Manual operacional e regras de governança voltados a agentes de IA. |
| `pyproject.toml` | Manifesto de dependências Python (`trimesh`, `numpy`) e configuração de testes (`pytest`). |
| `.gitignore` | Ignora arquivos 3D pesados, fatiados, `.venv`, segredos e `hardware/ambiente-local.md` (dados específicos do PC). |
| `.agents/skills/` | Agent Skills modulares no padrão `SKILL.md` (auto-descobertas nativamente pelo Antigravity e agentes compatíveis). |
| `hardware/` | Especificações confirmadas do hardware (`impressora.md`) e modelo de auditoria local (`ambiente-local.example.md`; cada usuário mantém seu `ambiente-local.md` fora do Git). |
| `docs/` | Conhecimento técnico de referência: regras de projeto/orientação/oco (`regras-resina.md`), calibração de exposição (`calibracao-resina.md`) e matriz de diagnóstico (`diagnostico-falhas.md`). |
| `scripts/` | Scripts determinísticos (Python/PowerShell/Blender headless) para validação de STL, reparo de malha, leitura/validação de `.goo`/`.ctb` e geração automática de logs. |
| `tests/` | Suíte `pytest` com arquivos `.stl`, `.goo` e `.ctb` sintéticos validando os scripts de ponta a ponta. |
| `mcps/` | Documentação de avaliação, compatibilidade e plano de integração futura de servidores MCP (`README.md`). |
| `logs/` | Histórico estruturado de impressões, testes de calibração, falhas e decisões (`logs/TEMPLATE.md` + gerador automático via `scripts/ler_fatiado.py --gerar-log`). |

---

## 3. Regras Fundamentais

1. **Precisão técnica**: nunca invente especificações, compatibilidades, versões ou resultados. Consulte `hardware/` e `docs/` ou fontes oficiais verificáveis. Quando um dado não estiver confirmado, marque explicitamente com `[VERIFICAR]`.
2. **Script-first e evidência por critério**: sempre que uma verificação ou cálculo puder ser feito por script determinístico (`validar_stl.py`, `prep_malha_blender.py`, `ler_fatiado.py`, `validar_fatiado.py`), execute o script em vez de estimar subjetivamente. Entregue resultados técnicos em **tabela** (`Critério | Status | Evidência`); qualquer item que não pôde ser checado sai explicitamente como **`NAO VERIFICADO`**, nunca aprovado por silêncio.
3. **Dados dinâmicos nunca fixados (e nunca inventados)**: nunca codifique dentro de skills ou scripts valores variáveis como IP da impressora, resina atual, lote, película instalada (ACF/PFA/FEP), temperatura ambiente, umidade ou tempos de exposição universais. Se faltar dado essencial (unidade, altura alvo em mm, resina), pergunte antes de agir — nunca presuma silenciosamente. Consulte `docs/perfis-validados.md` e `docs/aprendizados.md` antes de sugerir parâmetros.
4. **Windows 11 nativo**: todos os caminhos, comandos PowerShell e scripts devem funcionar nativamente no Windows 11. **Não utilize WSL.**
5. **Rastreabilidade sem burocracia**: registre impressões relevantes, calibrações e falhas em `logs/`. Sempre que houver um arquivo `.goo` ou `.ctb`, use `scripts/ler_fatiado.py --gerar-log` para preencher os parâmetros automaticamente em vez de obrigar o usuário a digitar manualmente.
6. **Segurança e preservação**: não instale software, não altere configurações do sistema, não modifique parâmetros de impressão automaticamente e não execute comandos destrutivos sem confirmação explícita do usuário. Preserve arquivos originais.
7. **Execução real**: nunca declare uma ferramenta instalada, um script validado ou uma tarefa concluída sem execução e verificação efetivas. Se uma dependência faltar, reporte claramente.
8. **Evolução Contínua direto na `main`**:
   - **Atualização Constante (Regra #0)**: toda sessão começa sincronizando com `origin/main` (`.\scripts\sync_repo.ps1`) **antes** de pesquisar ou agir, resolvendo eventuais conflitos locais em vez de pular o pull.
   - **Commit e push direto na `main` (pré-aprovado pelo dono)**: sempre que a sessão alterar o projeto ou descobrir algo reutilizável (solução de erro, script, melhoria de skill, aprendizado em `docs/aprendizados.md` ou perfil em `docs/perfis-validados.md`), siga `.agents/skills/evolucao-continua/SKILL.md` para **commitar e dar `git push origin main` diretamente na `main`**, após rodar `pytest` (quando tocar em `scripts/`) e sanitizar dados pessoais.
   - **Proibido**: `git push --force`, apagar histórico existente, criar branches paralelas/PRs ou commitar dados sensíveis/arquivos 3D pesados.
9. **Lembrete obrigatório de perfil do CHITUBOX antes de fatiar/imprimir (pedido explícito do usuário)**: sempre que o usuário mencionar que vai mandar um arquivo para impressão ou fatiar uma peça na Saturn 3 Ultra, **lembre-o explicitamente** de conferir qual perfil está ativo no CHITUBOX:
   - **`Ceramic Grey - CHAVEIROS NA MESA (Base 18s)`** → usar **apenas** para chaveiros chapados direto na mesa (`0°`, sem suporte, com micro-chanfro de `0,4 mm` na base).
   - **`Ceramic Grey - PECAS COM SUPORTE (Base 26s)`** → usar para miniaturas, estatuetas, M4 18× ou qualquer peça impressa sobre raft e suportes.
10. **Zero autointerseções (obrigatório antes do fatiamento)**: toda malha STL deve ser validada com `scripts/validar_stl.py`, que já executa checagem determinística embutida de autointerseções entre triângulos (`geometry.self_intersections`). Qualquer par de faces que se cruza reprova a malha (saída `1`); a IA deve corrigir a causa (não apenas mascarar no fatiador) e revalidar até `pairs = 0` com saída `0`. Não use `--skip-self-intersections` para aprovar peça destinada à impressão. Para zerar os pares preservando a geometria (volume, dimensões e topologia idênticos), use `scripts\reparar_autointersecoes.py` (self-union booleana via manifold3d) e revalide em seguida com `validar_stl.py`.

---

## 4. Como Executar Scripts no Windows 11

Consulte `hardware/ambiente-local.md` (se existir localmente; caso contrário, use `hardware/ambiente-local.example.md` como referência).

### Observação crítica sobre Python no Windows 11

- Prefira `.\.venv\Scripts\python.exe` (criado por `.\scripts\setup_env.ps1`), `python` ou `py -3.12`.
- **Evite `python3`** no Windows 11 quando o alias da Microsoft Store (`WindowsApps\python3.exe`) estiver ativo.

### Scripts principais

```powershell
# 0. Sincronização automática (início de sessão) e setup único do ambiente Python
.\scripts\sync_repo.ps1
.\scripts\setup_env.ps1

# 1a. Reparo pesado rápido em Python (PyMeshFix + manifold3d, sem abrir Blender)
.\.venv\Scripts\python.exe scripts\reparar_stl.py "C:\Modelos\peca.stl" "C:\Modelos\peca_reparada.stl"

# 1b. Preparo/reparo conservador no Blender (headless, aceita STL/OBJ/FBX/PLY/GLB/BLEND) + preview visual (2 ou 4 ângulos)
blender --background --python scripts\prep_malha_blender.py -- "C:\Modelos\peca.stl" "C:\Modelos\peca_preparada.stl" --repair
blender --background --python scripts\render_preview.py -- "C:\Modelos\peca_preparada.stl" --out-dir "C:\Temp\previews" --views 4

# 1c. Zeragem de autointerseções via self-union booleana (manifold3d; preserva volume, dimensões e topologia)
.\.venv\Scripts\python.exe scripts\reparar_autointersecoes.py "C:\Modelos\peca_preparada.stl" "C:\Modelos\peca_si0.stl"

# 1d. Logo/foto -> emblema 3D em alto-relevo (2 etapas: Blender decodifica a imagem; .venv gera a malha estanque)
blender --background --python scripts\imagem_para_heightmap.py -- "C:\Modelos\logo.jpg" "C:\Modelos\logo"
.\.venv\Scripts\python.exe scripts\heightmap_para_stl.py "C:\Modelos\logo_heightmap.npy" "C:\Modelos\emblema_relevo.stl" --saturacao "C:\Modelos\logo_saturacao.npy" --envelope-mm 100,66.7 --relevo-mm 4 --base-mm 2 --margem-mm 4 --pitch-mm 0.15

# 2. Validação geométrica pré-fatiamento (.stl) + espessura mínima (raycast)
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Modelos\peca_preparada.stl" --build-volume 218.88,122.88,260 --check-thickness

# 3. Validação pós-fatiamento (.goo / .ctb) via cabeçalho + UVtoolsCmd
.\.venv\Scripts\python.exe scripts\validar_fatiado.py "C:\Fatiados\peca.goo"

# 4. Leitura do fatiado + geração automática de log preenchido em logs/
.\.venv\Scripts\python.exe scripts\ler_fatiado.py "C:\Fatiados\peca.goo" --gerar-log --resina "Elegoo Standard Cinza" --resultado "Sucesso"
```

Se uma dependência faltar (`trimesh`, `bpy` ou `UVtoolsCmd`), os scripts retornam código de saída `3` e instruem exatamente como resolver. Nunca simule a saída de um script. Por padrão o `validar_stl.py` também executa a checagem de autointerseções e reprova (saída `1`) se houver qualquer par de triângulos que se cruza; use `--skip-self-intersections` apenas em diagnóstico rápido, nunca para aprovar uma peça de impressão.

---

## 5. Como Utilizar as Agent Skills

Cada subpasta em `.agents/skills/<nome-da-skill>/` contém um arquivo `SKILL.md` autocontido, descoberto nativamente pelo Antigravity e agentes compatíveis.

| Skill | Arquivo | Quando usar |
| --- | --- | --- |
| `modelar-e-editar-blender` | `.agents/skills/modelar-e-editar-blender/SKILL.md` | Editar, cortar peças grandes com pinos/encaixes (*keying*), criar bases, fazer kitbashing, engrossar partes finas ou modelar a partir de referência via Blender MCP / `bpy` (detalhes sob demanda em `references/`). |
| `prep-malha-blender` | `.agents/skills/prep-malha-blender/SKILL.md` | Importação (`.stl`/`.obj`/`.glb`/`.fbx`/`.blend`), escala e reparo conservador headless via `scripts/prep_malha_blender.py` (com recomendação de ocar/furar no CHITUBOX para peças orgânicas). |
| `validar-stl` | `.agents/skills/validar-stl/SKILL.md` | Validação geométrica determinística de arquivos `.stl` (inclui autointerseções) via `scripts/validar_stl.py` antes do fatiamento. |
| `validar-fatiado` | `.agents/skills/validar-fatiado/SKILL.md` | Inspeção pós-fatiamento de `.goo`/`.ctb` (cabeçalho + ilhas, *suction cups* e *resin traps* via `UVtoolsCmd`). |
| `calibracao-por-foto` | `.agents/skills/calibracao-por-foto/SKILL.md` | Fluxo rápido para iniciantes calibrarem exposição de resina via perfil pronto ou teste único UVtools + foto do celular. |
| `diagnostico-e-log` | `.agents/skills/diagnostico-e-log/SKILL.md` | Investigação de falhas, extração automática de parâmetros do `.goo`/`.ctb`, proposta de ajustes confirmados e registro em `logs/`. |
| `evolucao-continua` | `.agents/skills/evolucao-continua/SKILL.md` | Atualização constante obrigatória (`sync_repo.ps1` + resolução de conflitos) e commit/push direto na `main` (pré-aprovado) sempre que houver melhoria, correção ou aprendizado reutilizável. |

### Skills Obrigatórias e Desculpas que NÃO Valem

Quando o pedido cair em uma linha abaixo, **execute a skill/script ANTES de responder ou liberar para impressão** (não é sugestão):

| Quando a tarefa envolve | Skill / Script obrigatório |
| --- | --- |
| **Início de qualquer sessão ou antes de pesquisar arquivos no projeto** | **Regra #0**: `.\scripts\sync_repo.ps1` (ou `git pull --rebase --autostash origin main`) |
| Arquivo `.stl` pronto para fatiar ou recém-editado | `validar-stl` (`scripts/validar_stl.py`) |
| Arquivo `.goo` ou `.ctb` antes de colocar na impressora | `validar-fatiado` (`scripts/validar_fatiado.py`) |
| Edição geométrica (corte com pinos, base, kitbash, engrossar parte fina) | `modelar-e-editar-blender` (+ `validar-stl` ao final) |
| Falha de impressão ou ajuste de exposição/suporte | `diagnostico-e-log` (ler `.goo`/`.ctb` + lacrar causa antes de sugerir ajuste) |
| Resina nova ou foto de teste de exposição | `calibracao-por-foto` + consultar `docs/perfis-validados.md` |

| Desculpa comum (PROIBIDA) | Realidade |
| --- | --- |
| *"Vou só olhar um arquivo rápido, não preciso dar `git pull`"* | O repositório é atualizado de várias máquinas; ler antes de sincronizar faz trabalhar em cima de versão velha e gerar conflito depois. |
| *"Tem alteração local sem commit, vou pular o `git pull`"* | Resolva o conflito/rebase preservando mudanças válidas, commite e atualize mesmo assim — nunca trabalhe desatualizado. |
| *"Vou abrir uma branch/PR por segurança em vez de subir na `main`"* | Este repositório usa **exclusivamente a `main`** com permissão pré-aprovada do dono; branch separada só fragmenta e impede o sync automático. |
| *"O STL parece bom no preview, nem precisa rodar `validar_stl.py`"* | Normais invertidas e 2 arestas abertas parecem normais na imagem e viram bloco sólido/falha no fatiador. |
| *"É uma peça pequena, não tem efeito ventosa"* | Até uma base côncava de 20 mm cria *suction cup* e solta dos suportes; rode `validar_fatiado.py`. |
| *"Vou dar um tempo de exposição padrão pra essa resina"* | Exposição varia com temperatura, película (ACF vs PFA) e lote; consulte `docs/perfis-validados.md` ou calibre. |
| *"Posso ocar rápido com Solidify no Blender"* | Em malhas orgânicas gera autointerseção interna; prefira Hollow + Dig Hole no CHITUBOX. |
| *"Pela foto já dá pra mandar subir exposição +0,3s"* | Sem ler o `.goo`/`.ctb` e lacrar a causa, o ajuste vira chute e desperdiça resina. |
| *"Vou estimar de olho quantos mL de resina gasta"* | `validar_stl.py` e `ler_fatiado.py` devolvem o volume exato em segundos. |

### Árvore de Decisão Rápida (Roteamento de Skills)

```text
O usuário quer modificar a geometria (cortar com pinos, base, kitbash, engrossar parte fina, modelar de foto)?
  -> modelar-e-editar-blender (Blender MCP ou bpy + references/) -> validar-stl
O usuário já tem o arquivo 3D e quer apenas reparar/escalar/converter (.stl/.obj/.glb/.fbx/.blend)?
  -> prep-malha-blender (ou scripts/reparar_stl.py) -> validar-stl
O usuário já fatiou (.goo/.ctb) e quer checar antes de imprimir?
  -> validar-fatiado (UVtoolsCmd)
O usuário abriu resina nova ou imprimiu teste de exposição?
  -> calibracao-por-foto
A impressão terminou (sucesso ou falha)?
  -> diagnostico-e-log (com scripts/ler_fatiado.py --gerar-log)
```

Fluxo recomendado de ponta a ponta:

1. *(Opcional)* Editar/cortar/criar base ou modelar no Blender (`modelar-e-editar-blender`).
2. Preparar/reparar modelo (`prep-malha-blender`) → exportar `.stl`.
3. Validar malha (`validar-stl`) → aprovar ou retornar para correção.
4. Fatiar no CHITUBOX (aplicando orientação, oco/furos e suportes conforme `docs/regras-resina.md`).
5. **Validar fatiado (`validar-fatiado`)** → detectar ilhas, *suction cups* e *resin traps* no `.goo`/`.ctb` antes de imprimir.
6. Após imprimir ou calibrar, registrar resultado com atrito mínimo (`calibracao-por-foto` / `diagnostico-e-log` + `scripts/ler_fatiado.py --gerar-log`).

---

## 6. Como Consultar a Documentação

- **Guia prático do dia a dia (fluxo para iniciantes)**: `docs/guia-dia-a-dia.md`.
- **Capacidades/limites da máquina ou formatos fatiados**: `hardware/impressora.md`.
- **Ferramentas, versões e caminhos locais**: `hardware/ambiente-local.md` (local, não versionado; modelo em `hardware/ambiente-local.example.md`).
- **Perfis de resina validados na prática (banco vivo)**: `docs/perfis-validados.md`.
- **Regras aprendidas com uso real (1 linha por aprendizado)**: `docs/aprendizados.md`.
- **Orientação, oco, espessura de parede, suction cups e drenagem**: `docs/regras-resina.md`.
- **Calibração de resina nova ou ajuste de exposição**: `docs/calibracao-resina.md`.
- **Investigação de defeitos de impressão**: `docs/diagnostico-falhas.md`.
- **Integrações MCP e setup do Blender MCP**: `mcps/README.md`, `mcps/blender-mcp-setup.md` e `mcps/mcp.blender.example.json`.

---

## 7. Como Expandir o Repositório no Futuro

- **Novo script determinístico**: adicione em `scripts/<acao_snake_case>.py`, com CLI `argparse`, códigos de saída padronizados, suporte nativo a Windows 11 e testes em `tests/`.
- **Nova Agent Skill**: crie `.agents/skills/<nome-kebab-case>/SKILL.md` com frontmatter YAML (`name`, `description`), mantendo independência de dados dinâmicos e priorizando scripts de `scripts/`.
- **Novo documento técnico**: adicione em `docs/<tema-kebab-case>.md` e referencie-o neste `AGENTS.md`.
