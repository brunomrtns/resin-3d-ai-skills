# Auditoria do Ambiente Local (Windows 11)

- **Data da auditoria**: 2026-12-14 (atualizado após instalação do Git no escopo de usuário)
- **Sistema operacional verificado**: Microsoft Windows 11 Pro — Versão `10.0.26300` (Build `26300`), Arquitetura `64 bits`
- **Método de verificação**: Execução real via PowerShell nativo (checagem de binários, execução de `--version`, inspeção de diretórios padrão de instalação, Registro de Desinstalação do Windows e importação de pacotes Python).

---

## 1. Encontrado e Confirmado

| Componente | Versão Confirmada | Caminho Verificado | Observações de Verificação |
| --- | --- | --- | --- |
| **Blender** | `4.2.16 LTS` (build `2025-11-18`) | `C:\Program Files\Blender Foundation\Blender 4.2\blender.exe` | Disponível no `PATH` e confirmado via `blender --version` (código de saída `0`). |
| **CHITUBOX** | `v1.4.1` (`CHITUBOX One` / `chitubox_allinone`) | `C:\Program Files\CHITUBOX\CHITUBOX.exe` | Executável presente em disco; `FileVersion` do `.exe` está em branco, mas versão confirmada no Registro do Windows (`DisplayVersion: v1.4.1`) e em `C:\Program Files\CHITUBOX\config.json` (`git_tag: allin-2026-11-11T12_35_23.062816-v1.4.1`, `enabled_chitu_manager: 1`). |
| **Python** | `3.12.10` (64-bit) | `C:\Users\Bruno\AppData\Local\Programs\Python\Python312\python.exe` | Confirmado via `python --version` (`Python 3.12.10`) e `py --list-paths`. **Atenção**: existem aliases da Microsoft Store em `WindowsApps\python.exe` e `WindowsApps\python3.exe` que retornam código `9009` ao serem executados; utilize sempre `python` ou `py -3.12` (nunca `python3`). |
| **Python Launcher (`py`)** | `3.12.10` (aponta para Python 3.12) | `C:\Users\Bruno\AppData\Local\Programs\Python\Launcher\py.exe` | Confirmado via `py --list-paths`. |
| **pip** | `26.3` (Python 3.12) | `C:\Users\Bruno\AppData\Local\Programs\Python\Python312\Scripts\pip.exe` | Confirmado via `pip --version`. |
| **uv** | `0.13.9` (`x86_64-pc-windows-msvc`) | `C:\Users\Bruno\AppData\Local\Microsoft\WinGet\Packages\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe\uv.exe` | Confirmado via `uv --version`. |
| **winget** | `v1.30.320` | `C:\Users\Bruno\AppData\Local\Microsoft\WindowsApps\winget.exe` | Gerenciador de pacotes nativo do Windows confirmado via `winget --version`. |
| **Git** | `2.56.1.windows.2` (PortableGit oficial, escopo de usuário) | `C:\Users\Bruno\AppData\Local\Programs\Git\cmd\git.exe` | Confirmado via `git --version`, adicionado ao `PATH` de usuário; autenticação SSH Ed25519 configurada para GitHub. |

---

## 2. Não Encontrado

Verificados via `PATH`, diretórios padrão de instalação (`Program Files`, `Program Files (x86)`, `LocalAppData`, `AppData`) e Registro do Windows:

- **Node.js (`node`) e `npm`**: não encontrados no sistema.
- **UVtools (`UVtools.exe` / `UVtoolsCmd.exe`)**: não encontrado.
- **Bibliotecas Python para malhas e geometria** (testadas via `importlib.util.find_spec` no Python 3.12.10):
  - `trimesh`: não encontrado
  - `numpy`: não encontrado
  - `scipy`: não encontrado
  - `shapely`: não encontrado
  - `networkx`: não encontrado
  - `rtree`: não encontrado
  - `lxml`: não encontrado
  - `PIL` (Pillow): não encontrado
  - `stl` (`numpy-stl`): não encontrado
  - `pymeshlab`: não encontrado
- **Outros softwares 3D inspecionados (não encontrados)**: Lychee Slicer, Elegoo SatelLite, PrusaSlicer, OrcaSlicer, MeshLab, Meshmixer, FreeCAD.

---

## 3. Encontrado, mas Não Foi Possível Verificar a Versão

- **Addons de usuário no Blender 4.2** (`C:\Users\Bruno\AppData\Roaming\Blender Foundation\Blender\4.2\scripts\`):
  - `addons\object_print3d_utils` (3D-Print Toolbox): diretório encontrado; versão exata e estado de ativação nas preferências do Blender não verificados em execução `[VERIFICAR]`.
  - `addons\blender_mcp.py` e `startup\enable_mcp.py`: arquivos encontrados em disco; origem, versão e funcionalidade ativa no Blender não auditadas nesta etapa `[VERIFICAR]`.
- **Pasta de configuração `Blender\5.4`** (`C:\Users\Bruno\AppData\Roaming\Blender Foundation\Blender\5.4\`): contém `userpref.blend`, `addons\blender_mcp.py` e `startup\enable_mcp.py`, porém **nenhum executável do Blender 5.4 foi encontrado** nas pastas de instalação padrão. Tratar como resíduo ou instalação em caminho não padrão `[VERIFICAR]`.
- **Pastas de dados do CHITUBOX** (`%LOCALAPPDATA%\Chitubox_2025` e `%APPDATA%\Chitubox_2025`): diretórios de perfil encontrados; presença e calibração do perfil da Elegoo Saturn 3 Ultra 12K dentro do CHITUBOX ainda não verificados `[VERIFICAR]`.

---

## 4. Necessita de Instalação ou Configuração

1. **Ambiente virtual Python (`.venv/`) + `trimesh` (obrigatório para `scripts/validar_stl.py`)**:
   - Python `3.12.10`, `pip 26.3` e `uv 0.13.9` já estão instalados, mas `trimesh` (e `numpy`) não estão disponíveis ainda.
   - Instalação sugerida futura (na raiz do repositório, após decisão do usuário):
     ```powershell
     uv venv .venv
     .\.venv\Scripts\python.exe -m pip install trimesh numpy
     ```
2. **UVtools (altamente recomendado para resina MSLA)**:
   - Útil para inspeção determinística de arquivos fatiados `.goo` e `.ctb` (detecção de ilhas, suction cups, resin traps e reparos pós-fatiamento) via GUI ou `UVtoolsCmd`.
3. **Node.js LTS (>= 18) — opcional / condicional**:
   - Necessário apenas se o usuário decidir instalar servidores MCP em TypeScript/Node.js (ex.: `DMontgomery40/mcp-3D-printer-server`) ou usar ferramentas `npx`.
4. **Conferência do perfil da impressora no CHITUBOX v1.4.1**:
   - Confirmar se a Elegoo Saturn 3 Ultra 12K está configurada corretamente (volume `218,88 × 122,88 × 260 mm`, resolução `11520 × 5120`, formato `.goo` ou `.ctb`) e testar conectividade de rede via ChituManager se desejado `[VERIFICAR]`.
