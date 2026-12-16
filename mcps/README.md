# Integrações MCP Futuras — Avaliação Técnica e Roadmap (Windows 11)

- **Data da verificação dos repositórios**: 2026-12-14
- **Estado atual**: **Nenhum servidor MCP foi instalado ou alterado nesta primeira etapa.** Este documento registra a verificação de disponibilidade, escopo técnico, compatibilidade com **Elegoo Saturn 3 Ultra 12K (resina MSLA)** e requisitos no Windows 11 nativo.

---

## 1. Avaliação dos Projetos de Referência Consultados

### 1.1 `santiagomoneta/3d-printing-skills`

- **URL verificada**: https://github.com/santiagomoneta/3d-printing-skills
- **Disponibilidade**: Confirmado no GitHub (também referenciado via CLI de skills como `npx skills add santiagxf/3d-printing-skills` — confirmar mapeamento exato de organização/repositório antes de executar `[VERIFICAR]`).
- **O que faz**: Coleção de Agent Skills voltadas a **impressão 3D FDM** — especificamente `klipper-manager` (configuração e diagnóstico de Klipper via Moonraker) e `orca-slicer` (perfis e calibração no OrcaSlicer).
- **Compatibilidade com Elegoo Saturn 3 Ultra (Resina MSLA)**: **Não aplicável diretamente ao hardware de resina** (Klipper e OrcaSlicer são do ecossistema FDM).
- **Utilidade para este repositório**: Excelente **referência arquitetural** para estruturar Agent Skills com documentos de referência e scripts auxiliares; não deve ser instalado para controle da Saturn 3 Ultra.
- **Dependências (caso usado via CLI `skills`)**: Node.js (`npx`) — atualmente **não instalado** neste PC.

---

### 1.2 `nicholas-papachriston/printing-mcp` (Printing MCP)

- **URL verificada**: https://github.com/nicholas-papachriston/printing-mcp
- **Disponibilidade**: Confirmado no GitHub.
- **O que faz**: Servidor MCP local tudo-em-um (`printing`) que integra:
  - **Blender**: ponte por socket local (`localhost:9876`) + addon no Blender para modelagem/geometria.
  - **OrcaSlicer CLI**: inspeção, exportação e fatiamento compatível com OrcaSlicer.
  - **Validação**: validação de malhas e validação de G-code.
  - **Controle local Elegoo LAN**: descoberta, upload de arquivos, iniciar/pausar/parar/cancelar e controle de filamento (sem nuvem Elegoo).
- **Dependências no Windows 11**:
  - Python `>= 3.11` (**confirmado**: Python `3.12.10` instalado)
  - `uv` / `uvx` (**confirmado**: `uv 0.13.9` instalado)
  - Blender (**confirmado**: `4.2.16 LTS` instalado)
  - OrcaSlicer (não instalado; voltado a FDM)
- **Compatibilidade com Elegoo Saturn 3 Ultra (Resina MSLA)**: **Parcial / exige verificação no código-fonte (`[VERIFICAR]`)**.
  - O fluxo de fatiamento (`OrcaSlicer`), validação de `G-code` e comandos de filamento são claramente **FDM** (ex.: linha Elegoo FDM como Centauri Carbon).
  - Antes de adotar o módulo Elegoo LAN para a **Saturn 3 Ultra 12K**, é obrigatório auditar se o cliente LAN suporta a geração SDCP/firmware específica da Saturn 3 Ultra e envio de arquivos `.goo`/`.ctb` `[VERIFICAR]`.
  - Os módulos de Blender e validação de malha podem ser úteis como inspiração ou uso parcial.

---

### 1.3 `DMontgomery40/mcp-3D-printer-server`

- **URL verificada**: https://github.com/DMontgomery40/mcp-3D-printer-server
- **Disponibilidade**: Confirmado no GitHub (também publicado para `npm` como `mcp-3d-printer-server`).
- **O que faz**: Servidor MCP em **TypeScript / Node.js** que integra:
  - Backends de impressoras **FDM**: OctoPrint, Klipper (Moonraker), Duet, Repetier-Server, Bambu Lab, PrusaLink/Prusa Connect e Creality.
  - Ferramentas embutidas de análise e manipulação de STL (`get_stl_info`, `rotate_stl`, `center_model`, `lay_flat`, `extend_stl_base`, `modify_stl_section`, `generate_stl_visualization`).
- **Dependências no Windows 11**:
  - **Node.js `>= 18`** e `npm` (**atualmente NÃO instalados** neste computador).
- **Compatibilidade com Elegoo Saturn 3 Ultra (Resina MSLA)**:
  - **Controle de impressora**: **Incompatível** com Elegoo Saturn 3 Ultra (não oferece suporte nativo confirmado a SDCP / `.goo` / `.ctb` / MSLA).
  - **Manipulação de STL**: compatível com arquivos `.stl` genéricos, porém para este repositório já priorizamos `scripts/validar_stl.py` (Python + `trimesh`) e Blender local sem necessidade de introduzir Node.js apenas para utilitários STL.

---

## 2. Integrações Recomendadas para o Fluxo de Resina (Ordem de Prioridade)

### 2.1 Blender MCP (`ahujasid/blender-mcp` / PyPI `blender-mcp`)

- **URL verificada**: https://github.com/ahujasid/blender-mcp
- **Guia de setup pronto**: [`mcps/blender-mcp-setup.md`](blender-mcp-setup.md) + template [`mcps/mcp.blender.example.json`](mcp.blender.example.json).
- **Por que priorizar**: Habilita edição interativa, corte com pinos/encaixes (*keying*), criação de bases, kitbashing e comparação visual via screenshots na skill `.agents/skills/modelar-e-editar-blender/SKILL.md`, complementando o fluxo headless de `prep-malha-blender`.
- **Requisitos confirmados**:
  - Blender `3.0+` (ex.: Blender `4.2 LTS`), Python `3.10+` (`--python 3.11` gerenciado pelo `uvx`) e `uv` / `uvx`.
- **Observação sobre o ambiente local**: confira em `hardware/ambiente-local.md` (não versionado) se já existem scripts locais `blender_mcp.py` em `%APPDATA%\Blender Foundation\Blender\4.2\scripts\` antes de instalar o addon `[VERIFICAR]`.

### 2.2 Validação Determinística de Malhas e Fatiados (MCP Local Próprio em Python + `trimesh` + `UVtools`)

Como a maioria dos servidores MCP públicos de impressão 3D hoje é focada em **FDM (G-code/OrcaSlicer/Klipper)**, a arquitetura mais confiável para resina MSLA no Windows 11 é **script-first** e modular:

1. **Curto prazo (CLI determinístico)**:
   - `scripts/validar_stl.py` com `trimesh` (pré-fatiamento de `.stl`).
   - `UVtools` / `UVtoolsCmd.exe` (pós-fatiamento de `.goo` e `.ctb`: detecção de ilhas, *suction cups*, *resin traps* e reparos automáticos por camada).
2. **Médio prazo (MCP local enxuto em Python)**:
   - Encapsular `scripts/validar_stl.py` e chamadas ao `UVtoolsCmd.exe` em um servidor MCP local próprio usando Python + `uv` (ex.: SDK oficial MCP / FastMCP), mantendo a lógica core nos scripts determinísticos.

### 2.3 Integração de Rede Local com Elegoo Saturn 3 Ultra (SDCP)

- **Referências técnicas verificadas**:
  - Especificação oficial SDCP v3.0.0 (CBD-Tech): https://github.com/cbd-tech/SDCP-Smart-Device-Control-Protocol-V3.0.0
  - Cliente CLI Python comunitário com histórico de uso na Saturn 3 Ultra (`vvuk/cassini`): https://github.com/vvuk/cassini
  - Integração Home Assistant Elegoo SDCP (`danielcherubini/elegoo-homeassistant`): https://github.com/danielcherubini/elegoo-homeassistant
- **Cuidado crítico**: conforme documentado em `hardware/impressora.md`, a Saturn 3 Ultra usa uma geração anterior de SDCP comparada à Saturn 4 Ultra (SDCP v3.0.0). Antes de construir ou instalar qualquer MCP de envio/controle em rede:
  1. Verificar o firmware atual da Saturn 3 Ultra `[VERIFICAR]`.
  2. Testar descoberta UDP local (porta `3000`, `M99999`) em rede privada segura, sem nunca fixar o IP da impressora em skills ou código versionado (usar descoberta dinâmica ou variável em `.env` ignorado pelo Git).
  3. Manter envio/início de impressão como ação que exige **confirmação explícita do usuário** (por segurança física: tanque com resina, plataforma limpa e nivelada, tampa fechada).

---

## 3. Resumo de Dependências no Windows 11 para Futuras Integrações

| Integração | Runtime / Ferramenta | Estado Atual (2026-12-14) | Ação Futura |
| --- | --- | --- | --- |
| Scripts locais + futuro MCP Python de malhas | Python 3.12 + `uv` + `trimesh` | Python `3.12.10` e `uv 0.13.9` OK; `trimesh` ausente | Criar `.venv` e instalar `trimesh` + `numpy` |
| Inspeção de `.goo`/`.ctb` | `UVtools` (`UVtoolsCmd.exe`) | Não instalado | Instalar versão nativa Windows 11 |
| Blender MCP | Blender 4.2 + `uv` | Blender `4.2.16 LTS` e `uv` OK; addon local precisa auditoria | Auditar `blender_mcp.py` existente antes de configurar |
| `printing-mcp` | Python >= 3.11 + `uv` + Blender | Requisitos base OK; foco predominante FDM | Auditar suporte real a Saturn 3 Ultra (`.goo`/SDCP) antes de usar |
| `mcp-3D-printer-server` / `npx skills` | Node.js >= 18 + `npm` | Não instalado | Instalar Node.js LTS apenas se decidir usar ferramentas Node |
