# Resin 3D AI Skills — Repositório-Cérebro para Impressão 3D em Resina

Repositório local e versionado de conhecimento técnico, documentação operacional, **Agent Skills** reutilizáveis, scripts determinísticos e histórico de logs para organizar e automatizar fluxos de impressão 3D em resina (MSLA) no **Windows 11 nativo**.

O projeto é **agnóstico de ferramenta de IA**: foi estruturado para funcionar com Antigravity, Claude, Devin, Codex, Cursor ou qualquer outro agente compatível com instruções em Markdown (`AGENTS.md`) e o padrão `SKILL.md`, sem depender de contexto externo.

> **Para humanos**: comece por este `README.md`.
> **Para agentes de IA**: siga o contrato operacional e as regras em [`AGENTS.md`](AGENTS.md).

---

## Hardware Mapeado

Resumo consolidado de [`hardware/impressora.md`](hardware/impressora.md):

| Equipamento | Papel | Especificações-Chave | Status |
| --- | --- | --- | --- |
| **ELEGOO Saturn 3 Ultra 12K** | Impressora MSLA | Volume `218,88 × 122,88 × 260 mm` · LCD 10" 12K (`11520 × 5120`, XY `19 × 24 µm`) · COB 405 nm + lente Fresnel · Formatos `.goo` e `.ctb` · USB e Wi-Fi 2.4G/5G (SDCP geração inicial) · Nivelamento manual de 4 pontos | Especificações oficiais confirmadas; firmware local, película atual e LAN marcados como `[VERIFICAR]` |
| **ELEGOO Wash and Cure Mercury Plus V3.0** | Lavagem e pós-cura UV | Estação 2-em-1 · Balde `7,5 L` · Cesto `230 × 135 × 260 mm` · Suspensa com mesa `214 × 135 × 180 mm` · Cura `Ø 250 × 290 mm` (LEDs 405 nm) | Especificações oficiais confirmadas; encaixe físico da mesa no suporte suspenso marcado como `[VERIFICAR]` |

---

## Estrutura do Repositório

```text
.
├── README.md                              # Visão geral do projeto e guia rápido para humanos (este arquivo)
├── AGENTS.md                              # Manual operacional, regras e protocolo para agentes de IA
├── .gitignore                             # Bloqueia arquivos 3D pesados (.stl/.goo/.ctb/.blend), .venv e segredos
├── hardware/                              # Especificações do hardware (impressora.md) e auditoria do PC (ambiente-local.md)
├── docs/                                  # Base técnica: regras de projeto, calibração de resina e diagnóstico de falhas
├── skills/                                # Agent Skills reutilizáveis no padrão SKILL.md (Blender, STL e diagnóstico/log)
├── scripts/                               # Scripts determinísticos em Python/CLI para Windows 11 nativo
├── mcps/                                  # Avaliação técnica e roadmap de integrações MCP futuras (sem instalação automática)
└── logs/                                  # Template e registros históricos de impressões, calibrações e falhas
```

### Acesso rápido à documentação

- **Hardware e ambiente**: [`hardware/impressora.md`](hardware/impressora.md) · [`hardware/ambiente-local.md`](hardware/ambiente-local.md)
- **Conhecimento técnico**: [`docs/regras-resina.md`](docs/regras-resina.md) · [`docs/calibracao-resina.md`](docs/calibracao-resina.md) · [`docs/diagnostico-falhas.md`](docs/diagnostico-falhas.md)
- **Integrações futuras e logs**: [`mcps/README.md`](mcps/README.md) · [`logs/TEMPLATE.md`](logs/TEMPLATE.md)

---

## Como Usar com Agentes de IA

1. **Abra a pasta raiz do repositório** como workspace no seu agente (Antigravity, Claude Code, Devin, Cursor, Codex, etc.).
2. O agente deve ler [`AGENTS.md`](AGENTS.md) para absorver regras de precisão (`[VERIFICAR]`), prioridade *script-first*, proibição de fixar dados dinâmicos (IP, resina, película, temperatura) e uso nativo de PowerShell no Windows 11.
3. **Acione as skills disponíveis** diretamente em linguagem natural:

| Skill | Arquivo | Exemplo de pedido ao agente |
| --- | --- | --- |
| `prep-malha-blender` | [`skills/prep-malha-blender/SKILL.md`](skills/prep-malha-blender/SKILL.md) | *"Use a skill `prep-malha-blender` para conferir escala, reparar non-manifold, ocar com parede de 2 mm e criar furos de drenagem neste modelo."* |
| `validar-stl` | [`skills/validar-stl/SKILL.md`](skills/validar-stl/SKILL.md) | *"Use a skill `validar-stl` para validar `C:\Modelos\peca.stl` antes de fatiar."* |
| `diagnostico-e-log` | [`skills/diagnostico-e-log/SKILL.md`](skills/diagnostico-e-log/SKILL.md) | *"Use a skill `diagnostico-e-log` para investigar esta delaminação e registrar o resultado em `logs/`."* |

---

## Scripts Disponíveis

| Script | Função | Dependências | Códigos de saída |
| --- | --- | --- | --- |
| [`scripts/validar_stl.py`](scripts/validar_stl.py) | Valida integridade geométrica de arquivos `.stl` (`watertight`, arestas de borda/non-manifold, consistência de normais, faces degeneradas, corpos desconexos), calcula dimensões em `mm` (com conversão de unidade) e volume em `mL`, com comparação opcional de envelope e saída JSON. | Python `3.12+`, `trimesh`, `numpy` | `0` OK · `1` problemas críticos · `2` erro de arquivo · `3` dependência ausente |

### Preparação única do ambiente Python (PowerShell — Windows 11)

> No Windows 11, utilize `python`, `py -3.12` ou `.\.venv\Scripts\python.exe` (evite `python3`, que pode acionar o alias da Microsoft Store).

```powershell
uv venv .venv
.\.venv\Scripts\python.exe -m pip install trimesh numpy
```

### Exemplos de execução

```powershell
# Validação padrão (assume unidade de entrada em milímetros)
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Modelos\peca.stl"

# Especificando unidade física do STL (mm, cm, m, in) e checando envelope da Saturn 3 Ultra
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Modelos\peca.stl" --unit cm --build-volume 218.88,122.88,260

# Saída em JSON para pipelines/agentes
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Modelos\peca.stl" --json
```

---

## Status Atual e Pendências

Baseado na auditoria real registrada em [`hardware/ambiente-local.md`](hardware/ambiente-local.md) (2026-12-14):

### Já funciona / confirmado hoje

- **Ambiente Windows 11 Pro**: Blender `4.2.16 LTS`, CHITUBOX `v1.4.1` (`CHITUBOX One`), Python `3.12.10`, `pip 26.3`, `uv 0.13.9`, `winget v1.30.320` e Git `2.56.1.windows.2` (com SSH configurado para este repositório).
- **Base de conhecimento e skills**: documentação de hardware, regras de resina, calibração, diagnóstico de falhas, template de logs, avaliação de MCPs e as 3 Agent Skills prontas.
- **Script `scripts/validar_stl.py`**: sintaxe, CLI (`--help`), tratamento de erros e detecção limpa de dependências ausentes testados no Windows 11.

### Pendências para automação completa

- [ ] **Instalar dependências Python do validador**: criar `.venv` e instalar `trimesh` + `numpy`, validando um arquivo `.stl` real de ponta a ponta.
- [ ] **Instalar UVtools (Windows 11)**: recomendado para inspeção determinística pós-fatiamento de `.goo` e `.ctb` (ilhas, *suction cups*, *resin traps*).
- [ ] **Resolver itens `[VERIFICAR]` no hardware local**: confirmar firmware da Saturn 3 Ultra, película atual no tanque, perfil/ChituManager no CHITUBOX v1.4.1, addons do Blender 4.2 (`object_print3d_utils` e `blender_mcp.py`) e encaixe da plataforma na Mercury Plus V3.0.
- [ ] **Registrar a primeira calibração real**: criar o primeiro arquivo em `logs/` a partir de [`logs/TEMPLATE.md`](logs/TEMPLATE.md).
- [ ] *(Opcional)* **Node.js LTS (`>= 18`)**: necessário apenas caso decida adotar servidores MCP em Node/TypeScript descritos em [`mcps/README.md`](mcps/README.md).
