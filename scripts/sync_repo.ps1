<#
.SYNOPSIS
    Sincroniza a branch única 'main' local com origin/main no Windows 11 (Regra #0 — Atualização Constante).
.DESCRIPTION
    Executado obrigatoriamente antes de qualquer pesquisa ou tarefa no repositório:
    - Garante que o repositório esteja na branch 'main'.
    - Faz fetch de origin/main (se estiver offline, sai com código 0 sem travar).
    - Atualiza com `git pull --rebase --autostash origin main` mesmo quando houver alterações locais pendentes.
    - Se ocorrer conflito real durante o rebase/autostash, imprime `[sync] CONFLITO_DETECTADO` com os arquivos afetados
      e sai com código 1 para que o agente de IA resolva o conflito imediatamente.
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
    $dirty = (git status --porcelain 2>$null | Out-String).Trim()

    if ($branch -ne "main") {
        if (-not $dirty) {
            git checkout main --quiet 2>$null
            if ($LASTEXITCODE -eq 0) {
                Write-Host "[sync] Branch alterada de '$branch' para 'main' (branch única do projeto)."
                $branch = "main"
            }
        } else {
            Write-Host "[sync] CONFLITO_DETECTADO: branch atual '$branch' (esperado 'main') com alterações locais pendentes. Resolva e traga para 'main'."
            exit 1
        }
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
        $pullOut = git pull --rebase --autostash origin main 2>&1 | Out-String
        if ($LASTEXITCODE -eq 0) {
            $updated = $true
            $newHead = (git rev-parse HEAD 2>$null | Out-String).Trim()
            Write-Host "[sync] Repositório atualizado automaticamente na main ($($beforeHead.Substring(0,7)) -> $($newHead.Substring(0,7)))."
        } else {
            $conflicts = (git diff --name-only --diff-filter=U 2>$null | Out-String).Trim()
            Write-Host "[sync] CONFLITO_DETECTADO ao atualizar main com origin/main."
            if ($conflicts) {
                Write-Host "[sync] Arquivos em conflito:"
                Write-Host $conflicts
            } else {
                Write-Host $pullOut.Trim()
            }
            Write-Host "[sync] Acao obrigatoria da IA: resolver o conflito preservando alteracoes validas, concluir o rebase/stash, commitar e dar push na main."
            exit 1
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
