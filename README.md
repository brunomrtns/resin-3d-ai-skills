# Resin 3D AI Skills — Repositório-Cérebro para Impressão 3D em Resina

Repositório local e versionado de conhecimento técnico, documentação operacional, **Agent Skills** (auto-descobertas em `.agents/skills/`), scripts determinísticos e histórico de logs para automatizar fluxos de impressão 3D em resina (MSLA) no **Windows 11 nativo**.

O projeto é **agnóstico de ferramenta de IA**: funciona nativamente no Antigravity, Codex, Claude Code, Cursor ou qualquer agente compatível com `AGENTS.md` e `.agents/skills/<nome>/SKILL.md`.

> **Começando agora / uso no dia a dia**: leia o [**Guia do Dia a Dia (passo a passo sem jargão)**](docs/guia-dia-a-dia.md) — explica do zero toda a esteira (do `.stl` até lavar/curar), o que o Antigravity faz sozinho e frases prontas para copiar e colar.
> **Para humanos**: visão técnica geral neste `README.md`.
> **Para agentes de IA**: siga o contrato operacional em [`AGENTS.md`](AGENTS.md).

---

## Hardware Mapeado

Resumo consolidado de [`hardware/impressora.md`](hardware/impressora.md):

| Equipamento | Papel | Especificações-Chave | Status |
| --- | --- | --- | --- |
| **ELEGOO Saturn 3 Ultra 12K** | Impressora MSLA | Volume `218,88 × 122,88 × 260 mm` · LCD 10" 12K (`11520 × 5120`, XY `19 × 24 µm`) · COB 405 nm + lente Fresnel · Formatos `.goo` e `.ctb` · USB e Wi-Fi 2.4G/5G (SDCP geração inicial) · Nivelamento manual de 4 pontos | Especificações oficiais confirmadas; firmware local, película atual e LAN marcados como `[VERIFICAR]` |
| **ELEGOO Wash and Cure Mercury Plus V3.0** | Lavagem e pós-cura UV | Estação 2-em-1 · Balde `7,5 L` · Cesto `230 × 135 × 260 mm` · Suspensa com mesa `214 × 135 × 180 mm` · Cura `Ø 250 × 290 mm` (LEDs 405 nm) | Especificações oficiais confirmadas; encaixe físico da mesa no suporte suspenso marcado como `[VERIFICAR]` |

---

## Setup Rápido (Windows 11 — 1 comando)

Na raiz do repositório, abra o PowerShell e execute:

```powershell
# Cria .venv, instala trimesh + numpy e verifica se UVtoolsCmd está instalado
.\scripts\setup_env.ps1

# Opcional: também instala o UVtools via winget (recomendado para checar ilhas e suction cups em .goo/.ctb)
.\scripts\setup_env.ps1 -InstallUVtools
```

> **Privacidade do ambiente local**: copie [`hardware/ambiente-local.example.md`](hardware/ambiente-local.example.md) para `hardware/ambiente-local.md` (já listado no `.gitignore`) para registrar caminhos e versões do seu PC sem expor dados locais no GitHub.

---

## Estrutura do Repositório

```text
.
├── README.md                              # Visão geral e guia rápido (este arquivo)
├── AGENTS.md                              # Manual operacional e regras para agentes de IA
├── pyproject.toml                         # Dependências Python (trimesh, numpy) e config pytest
├── .gitignore                             # Ignora arquivos 3D pesados, .venv, segredos e hardware/ambiente-local.md
├── .agents/
│   └── skills/                            # Agent Skills auto-descobertas (SKILL.md + references/)
│       ├── modelar-e-editar-blender/      # Edição/corte/bases via Blender MCP + references/ sob demanda
│       ├── prep-malha-blender/
│       ├── validar-stl/
│       ├── validar-fatiado/
│       ├── calibracao-por-foto/
│       ├── diagnostico-e-log/
│       └── evolucao-continua/
├── hardware/                              # Especificações do hardware (impressora.md) e modelo local (ambiente-local.example.md)
├── docs/                                  # Base técnica: regras, calibração, diagnóstico, perfis validados e aprendizados
├── scripts/                               # Automação determinística (STL, Blender headless, .goo/.ctb, UVtools, setup)
├── tests/                                 # Testes automatizados pytest (STL, .goo, .ctb, UVtools mock, Blender CLI)
├── mcps/                                  # Avaliação técnica, setup do Blender MCP e template .mcp.json
└── logs/                                  # Template rápido e registros históricos de impressões/calibrações
```

---

## Como Usar com Agentes de IA

1. **Abra a pasta raiz do repositório** como workspace no Antigravity (ou outro agente compatível).
2. As skills em `.agents/skills/` são **descobertas automaticamente**. Peça em linguagem natural:

| Skill | Arquivo | Exemplo de pedido ao agente |
| --- | --- | --- |
| `modelar-e-editar-blender` | [`.agents/skills/modelar-e-editar-blender/SKILL.md`](.agents/skills/modelar-e-editar-blender/SKILL.md) | *"Corte `C:\Modelos\estatua.stl` na cintura com pino de encaixe (0,25 mm de folga) e crie uma base chanfrada de 50 mm."* |
| `prep-malha-blender` | [`.agents/skills/prep-malha-blender/SKILL.md`](.agents/skills/prep-malha-blender/SKILL.md) | *"Repare a malha de `C:\Modelos\peca.stl` e deixe com 90 mm de altura antes de validar."* |
| `validar-stl` | [`.agents/skills/validar-stl/SKILL.md`](.agents/skills/validar-stl/SKILL.md) | *"Valide `C:\Modelos\peca.stl` para ver se está estanque e cabe na Saturn 3 Ultra."* |
| `validar-fatiado` | [`.agents/skills/validar-fatiado/SKILL.md`](.agents/skills/validar-fatiado/SKILL.md) | *"Confira `C:\Fatiados\peca.goo` no UVtools pra ver se tem ilha ou suction cup antes de imprimir."* |
| `calibracao-por-foto` | [`.agents/skills/calibracao-por-foto/SKILL.md`](.agents/skills/calibracao-por-foto/SKILL.md) | *"Imprimi o XP2 em 2.5s (foto anexa) — o que ajusto na exposição?"* |
| `diagnostico-e-log` | [`.agents/skills/diagnostico-e-log/SKILL.md`](.agents/skills/diagnostico-e-log/SKILL.md) | *"A peça soltou dos suportes usando `C:\Fatiados\peca.goo`; investigue e gere o log."* |
| `evolucao-continua` | [`.agents/skills/evolucao-continua/SKILL.md`](.agents/skills/evolucao-continua/SKILL.md) | *(Automática)* Atualiza a `main` antes de qualquer tarefa (`sync_repo.ps1`, resolvendo conflitos se houver) e faz commit/push direto na `main` quando descobre melhorias ou soluções novas. |

---

## Scripts Disponíveis

| Script | Função | Dependências | Códigos de saída |
| --- | --- | --- | --- |
| [`scripts/sync_repo.ps1`](scripts/sync_repo.ps1) | Sincroniza automaticamente a `main` com `--rebase --autostash` antes de qualquer pesquisa/tarefa (sinalizando conflitos com código `1` para resolução imediata) e mantém `.venv` atualizado. | PowerShell + Git | `0` OK · `1` conflito a resolver |
| [`scripts/setup_env.ps1`](scripts/setup_env.ps1) | Cria `.venv`, instala `trimesh`, `numpy`, `pymeshfix`, `manifold3d`, `rtree` e checa/instala `UVtoolsCmd`. | PowerShell + `uv` ou Python 3.12+ | `0` OK |
| [`scripts/validar_stl.py`](scripts/validar_stl.py) | Valida integridade de `.stl` (`watertight`, bordas, `non-manifold`, normais, corpos, dimensões, volume em mL, envelope e espessura mínima opcional via `--check-thickness`). | Python 3.12+, `trimesh`, `numpy` (`rtree` p/ espessura) | `0` OK · `1` problemas críticos · `2` erro de arquivo · `3` dep. ausente |
| [`scripts/reparar_stl.py`](scripts/reparar_stl.py) | Reparo pesado em Python (`PyMeshFix` + `manifold3d`) preservando sub-partes, removendo ruído solto, com escala e oco/dreno opcional em peças geométricas leves. | Python 3.12+, `trimesh`, `pymeshfix`, `manifold3d` | `0` watertight · `1` não-watertight · `2` erro entrada · `3` dep. ausente |
| [`scripts/prep_malha_blender.py`](scripts/prep_malha_blender.py) | Script Blender headless para importar (`.stl`/`.obj`/`.fbx`/`.ply`/`.glb`/`.gltf`/`.blend`), ajustar unidade/altura, aplicar escalas, fazer reparo topológico conservador e exportar STL binário sem sobrescrever o original. | Blender 4.2+ (`bpy`) | `0` OK · `1` arestas restantes · `2` erro entrada · `3` fora do Blender |
| [`scripts/render_preview.py`](scripts/render_preview.py) | Gera 2 ou 4 PNGs padronizados (`--views 4`: 3/4 frontal, 3/4 traseiro, perfil lateral e vista inferior de *overhangs*, Cycles CPU) de qualquer STL/OBJ/GLB. | Blender 4.2+ (`bpy`) | `0` OK · `2` erro entrada · `3` fora do Blender |
| [`scripts/ler_fatiado.py`](scripts/ler_fatiado.py) | Lê cabeçalhos binários de **`.goo` (V3.0)** e **`.ctb` (v2–v5)** sem dependências externas e gera logs preenchidos automaticamente (`--gerar-log`). | Python 3.12+ (stdlib) | `0` OK · `2` erro de arquivo/formato |
| [`scripts/validar_fatiado.py`](scripts/validar_fatiado.py) | Valida `.goo`/`.ctb` via **`UVtoolsCmd`** (ilhas, *suction cups*, *resin traps*) com `--auto-repair` opcional (`OperationRepairLayers`). | Python 3.12+ + `UVtoolsCmd` | `0` OK · `1` problemas críticos · `2` erro entrada · `3` UVtools ausente |

### Exemplos rápidos (PowerShell)

```powershell
# Validar STL pré-fatiamento
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Modelos\peca.stl" --build-volume 218.88,122.88,260

# Reparar e escalar STL/OBJ no Blender (headless)
blender --background --python scripts\prep_malha_blender.py -- "C:\Modelos\peca.stl" "C:\Modelos\peca_preparada.stl" --repair

# Validar fatiado .goo/.ctb (ilhas + suction cups via UVtools)
.\.venv\Scripts\python.exe scripts\validar_fatiado.py "C:\Fatiados\peca.goo"

# Ler parâmetros do .goo/.ctb e gerar log automático em logs/
.\.venv\Scripts\python.exe scripts\ler_fatiado.py "C:\Fatiados\peca.goo" --gerar-log --resina "Elegoo Standard Cinza" --resultado "Sucesso"

# Rodar suíte de testes automatizados
.\.venv\Scripts\python.exe -m pytest -v
```
