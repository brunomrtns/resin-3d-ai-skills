# Guia de Configuração — Blender MCP no Windows 11

Este guia conecta o **Blender 4.2+ LTS** ao seu agente de IA (Antigravity, Claude Code, Cursor, Codex) usando o [BlenderMCP (`ahujasid/blender-mcp`)](https://github.com/ahujasid/blender-mcp), permitindo que a skill `modelar-e-editar-blender` edite, corte e inspecione modelos diretamente no Blender com screenshots da viewport.

> **Aviso de segurança**: a ferramenta `execute_blender_code` executa Python dentro da instância aberta do Blender. **Sempre salve seu arquivo `.blend`** e mantenha uma cópia de backup antes de iniciar uma sessão de edição.

---

## Pré-requisitos (Windows 11 nativo)

- **Blender 4.2+ LTS** instalado.
- **`uv` / `uvx`** instalado (verifique com `uvx --version` no PowerShell).
- Se precisar instalar o `uv`:
  ```powershell
  powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```

---

## Passo 1 — Verificar se já existe addon antigo

Antes de instalar, confira se já existe algum `blender_mcp.py` antigo em:
`%APPDATA%\Blender Foundation\Blender\4.2\scripts\addons\`

Se houver versão antiga instalada, remova/desative antes de instalar a versão atual para evitar conflito na porta `9876`.

---

## Passo 2 — Instalar o Addon no Blender

1. Baixe o arquivo [`addon.py`](https://github.com/ahujasid/blender-mcp/raw/main/addon.py) do repositório oficial `ahujasid/blender-mcp`.
2. Abra o Blender → **Edit → Preferences → Add-ons**.
3. Clique em **Install...** (ou menu superior direito → *Install from Disk...* no Blender 4.2+) e selecione `addon.py`.
4. Ative o addon **Interface: Blender MCP**.

---

## Passo 3 — Ligar o servidor dentro do Blender

1. Na Viewport 3D do Blender, aperte **`N`** para abrir a barra lateral direita.
2. Abra a aba **BlenderMCP**.
3. Clique em **Connect to Claude** (o botão inicia o socket local em `localhost:9876` para qualquer cliente MCP).

---

## Passo 4 — Configurar o cliente MCP

Use o arquivo modelo [`mcps/mcp.blender.example.json`](mcp.blender.example.json) na configuração MCP do seu agente (sem commitar caminhos pessoais do seu Windows no Git):

```json
{
  "mcpServers": {
    "blender": {
      "command": "cmd",
      "args": [
        "/c",
        "uvx",
        "--python",
        "3.11",
        "blender-mcp"
      ],
      "env": {
        "BLENDER_HOST": "localhost",
        "BLENDER_PORT": "9876",
        "UV_PYTHON_PREFERENCE": "only-managed",
        "DISABLE_TELEMETRY": "true"
      }
    }
  }
}
```

> **Se o cliente retornar `spawn uvx ENOENT`**: descubra o caminho completo rodando `where.exe uvx` no PowerShell e coloque o executável completo no campo `"command"` (apenas na configuração local da sua máquina, nunca no repositório).

---

## Passo 5 — Testar a conexão

Com o Blender aberto e o addon marcado como **Connected**, reinicie seu agente e peça:

> *"Verifique a cena atual do Blender via MCP e me diga quais objetos existem."*

Se retornar a lista de objetos (ex.: `Cube`, `Camera`, `Light`), a integração está pronta para usar com `.agents/skills/modelar-e-editar-blender/SKILL.md`.

---

## Solução Rápida de Problemas (Windows 11)

| Problema | Causa provável | Solução |
| --- | --- | --- |
| `spawn uvx ENOENT` | Cliente GUI não herdou `PATH` do usuário | Usar caminho completo do `uvx.exe` (`where.exe uvx`) na config local |
| `Connection refused` | Addon não está rodando no Blender | Abrir Blender → `N` → aba **BlenderMCP** → **Connect** |
| Primeiro comando dá timeout | Cold start do `uvx` baixando pacote | Repetir a chamada após alguns segundos |
| Conflito de porta `9876` | Dois clientes MCP conectados ao mesmo tempo | Conectar apenas 1 cliente por vez (ou alterar `BLENDER_PORT`) |
| Erro de versão Python | Python do sistema incompatível | Manter `"--python", "3.11"` em `args` |
| Cache desatualizado | Versão antiga em cache do `uv` | Rodar `uv cache clean blender-mcp` e testar `uvx --refresh blender-mcp` |
