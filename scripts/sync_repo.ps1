<#
.SYNOPSIS
    Sincroniza silenciosamente a branch main local com origin/main no Windows 11.
.DESCRIPTION
    Seguro para rodar no início de qualquer sessão ou skill:
    - Só faz pull (--ff-only) se estiver na branch 'main' e sem alterações locais.
    - Se estiver offline, em outra branch ou com alterações pendentes, sai com código 0 sem bloquear.
    - Se o .venv não existir ou se pyproject.toml tiver sido atualizado, roda scripts/setup_env.ps1.
#>
[CmdletBinding()]
param()

$ErrorActionPreference = "SilentlyContinue"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $RepoRoot

try {
    $gitCmd = Get-Command git -ErrorAction SilentlyContinue
    if (-not $gitCmd) {
        Write-Host "[sync] git não encontrado; seguindo com cópia local."
        exit 0
    }

    $branch = (git rev-parse --abbrev-ref HEAD 2>$null | Out-String).Trim()
    if ($branch -ne "main") {
        Write-Host "[sync] Branch atual '$branch' (não é 'main'); pulando pull automático."
        exit 0
    }

    $dirty = (git status --porcelain 2>$null | Out-String).Trim()
    if ($dirty) {
        Write-Host "[sync] Alterações locais detectadas; pulando pull automático para preservar trabalho."
        exit 0
    }

    $beforeHead = (git rev-parse HEAD 2>$null | Out-String).Trim()
    git fetch origin main --quiet 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[sync] Sem acesso ao remoto (offline); seguindo com versão local."
        exit 0
    }

    $remoteHead = (git rev-parse origin/main 2>$null | Out-String).Trim()
    $updated = $false
    if ($beforeHead -and $remoteHead -and ($beforeHead -ne $remoteHead)) {
        git pull --ff-only origin main --quiet 2>$null
        if ($LASTEXITCODE -eq 0) {
            $updated = $true
            Write-Host "[sync] Repositório atualizado automaticamente ($($beforeHead.Substring(0,7)) -> $($remoteHead.Substring(0,7)))."
        } else {
            Write-Host "[sync] Não foi possível fazer fast-forward na main; seguindo com cópia local."
        }
    } else {
        Write-Host "[sync] Já atualizado com origin/main."
    }

    $needsSetup = -not (Test-Path ".\.venv\Scripts\python.exe")
    if ($updated -and -not $needsSetup) {
        $changedFiles = git diff --name-only $beforeHead HEAD 2>$null
        if ($changedFiles -match "pyproject\.toml") {
            $needsSetup = $true
        }
    }

    if ($needsSetup -and (Test-Path ".\scripts\setup_env.ps1")) {
        Write-Host "[sync] Dependências novas ou .venv ausente; atualizando ambiente Python..."
        & .\scripts\setup_env.ps1
    }

    exit 0
} finally {
    Pop-Location
}
