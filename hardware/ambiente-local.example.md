# Auditoria do Ambiente Local (Windows 11) — Modelo

> **Como usar**: copie este arquivo para `hardware/ambiente-local.md` (ignorado pelo Git para não expor caminhos locais ou nome de usuário da sua máquina) e peça ao agente para auditar seu PC via PowerShell nativo.

- **Data da auditoria**: `AAAA-MM-DD`
- **Sistema operacional verificado**: `Microsoft Windows 11 [Edição / Build]`
- **Método de verificação**: Execução real via PowerShell nativo (checagem de binários, `--version` e importação de pacotes Python no `.venv`).

---

## 1. Encontrado e Confirmado

| Componente | Versão Confirmada | Caminho Verificado | Observações |
| --- | --- | --- | --- |
| **Blender** | `[VERIFICAR]` | `C:\Program Files\Blender Foundation\Blender 4.2\blender.exe` | Confirmar via `blender --version` |
| **CHITUBOX** | `[VERIFICAR]` | `C:\Program Files\CHITUBOX\CHITUBOX.exe` | Conferir perfil da impressora e ChituManager |
| **UVtools (`UVtoolsCmd`)** | `[VERIFICAR]` | `C:\Program Files\UVtools\UVtoolsCmd.exe` | Essencial para inspeção de `.goo` / `.ctb` |
| **Python** | `[VERIFICAR]` | `%LOCALAPPDATA%\Programs\Python\Python312\python.exe` | Use `python`, `py -3.12` ou `.\.venv\Scripts\python.exe` (evite `python3` da Microsoft Store) |
| **uv** | `[VERIFICAR]` | `uv.exe` no `PATH` | Opcional, acelera criação de `.venv` |
| **Git** | `[VERIFICAR]` | `git.exe` no `PATH` | — |

---

## 2. Ambiente Virtual do Repositório (`.venv`)

Execute uma vez na raiz do repositório:

```powershell
.\scripts\setup_env.ps1
```

Ou, para também instalar o UVtools via `winget`:

```powershell
.\scripts\setup_env.ps1 -InstallUVtools
```

Status dos pacotes no `.venv`:
- `trimesh`: `[VERIFICAR]`
- `numpy`: `[VERIFICAR]`

---

## 3. Itens Locais a Confirmar (`[VERIFICAR]`)

- `[VERIFICAR]` Addon `object_print3d_utils` (3D-Print Toolbox) ativo no Blender.
- `[VERIFICAR]` Perfil da **ELEGOO Saturn 3 Ultra 12K** configurado no CHITUBOX (`218,88 × 122,88 × 260 mm`, `11520 × 5120 px`, formato `.goo` ou `.ctb`).
- `[VERIFICAR]` Conectividade LAN / ChituManager com a impressora (se aplicável).
