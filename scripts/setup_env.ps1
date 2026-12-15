<#
.SYNOPSIS
    Prepara o ambiente Python (.venv) do repositório no Windows 11 nativo.
.DESCRIPTION
    Cria o ambiente virtual .venv (usando uv se disponível, ou python -m venv),
    instala trimesh e numpy, e verifica se o UVtoolsCmd.exe está disponível.
    Opcionalmente tenta instalar o UVtools via winget quando -InstallUVtools é passado.
.EXAMPLE
    .\scripts\setup_env.ps1
    .\scripts\setup_env.ps1 -InstallUVtools
#>
[CmdletBinding()]
param(
    [switch]$InstallUVtools
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $RepoRoot

try {
    Write-Host "=== Setup do ambiente resin-3d-ai-skills (Windows 11) ===" -ForegroundColor Cyan

    $uvCmd = Get-Command uv -ErrorAction SilentlyContinue
    $pythonCmd = Get-Command python -ErrorAction SilentlyContinue

    if (-not $uvCmd -and -not $pythonCmd) {
        throw "Nem 'uv' nem 'python' foram encontrados no PATH. Instale Python 3.12+ antes de continuar."
    }

    if ($uvCmd) {
        Write-Host "[1/3] Criando/atualizando .venv com uv..." -ForegroundColor Green
        uv venv .venv --allow-existing
        uv pip install --python .\.venv\Scripts\python.exe trimesh numpy pymeshfix manifold3d rtree
    } else {
        Write-Host "[1/3] Criando/atualizando .venv com python..." -ForegroundColor Green
        if (-not (Test-Path ".\.venv\Scripts\python.exe")) {
            python -m venv .venv
        }
        .\.venv\Scripts\python.exe -m pip install --upgrade pip
        .\.venv\Scripts\python.exe -m pip install trimesh numpy pymeshfix manifold3d rtree
    }

    Write-Host "[2/3] Validando importação das bibliotecas 3D..." -ForegroundColor Green
    .\.venv\Scripts\python.exe -c "import trimesh, numpy, pymeshfix, manifold3d, rtree; print(f'OK: trimesh {trimesh.__version__}, numpy {numpy.__version__}, pymeshfix + manifold3d + rtree')"

    Write-Host "[3/3] Verificando UVtools (inspeção de .goo/.ctb)..." -ForegroundColor Green
    $uvtoolsFound = Get-Command UVtoolsCmd -ErrorAction SilentlyContinue
    if (-not $uvtoolsFound) {
        $candidates = @(
            "$env:ProgramFiles\UVtools\UVtoolsCmd.exe",
            "$env:LOCALAPPDATA\Programs\UVtools\UVtoolsCmd.exe",
            "$env:LOCALAPPDATA\UVtools\UVtoolsCmd.exe"
        )
        foreach ($c in $candidates) {
            if (Test-Path $c) {
                $uvtoolsFound = $c
                break
            }
        }
    }

    if ($uvtoolsFound) {
        Write-Host "  UVtoolsCmd encontrado: $uvtoolsFound" -ForegroundColor Green
    } else {
        Write-Host "  UVtoolsCmd não encontrado." -ForegroundColor Yellow
        if ($InstallUVtools) {
            $wingetCmd = Get-Command winget -ErrorAction SilentlyContinue
            if ($wingetCmd) {
                Write-Host "  Instalando UVtools via winget (sn4k3.UVtools)..." -ForegroundColor Cyan
                winget install --id sn4k3.UVtools -e --accept-source-agreements --accept-package-agreements
            } else {
                Write-Host "  winget indisponível. Baixe manualmente em: https://github.com/sn4k3/UVtools/releases" -ForegroundColor Yellow
            }
        } else {
            Write-Host "  Dica: rode '.\scripts\setup_env.ps1 -InstallUVtools' ou baixe em https://github.com/sn4k3/UVtools/releases" -ForegroundColor Yellow
        }
    }

    Write-Host ""
    Write-Host "Setup concluído! Teste rápido:" -ForegroundColor Cyan
    Write-Host '  .\.venv\Scripts\python.exe scripts\validar_stl.py --help'
    Write-Host '  .\.venv\Scripts\python.exe scripts\validar_fatiado.py --help'
} finally {
    Pop-Location
}
