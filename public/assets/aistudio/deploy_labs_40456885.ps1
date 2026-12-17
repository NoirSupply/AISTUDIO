<#
.SYNOPSIS
  Actualiza el Service Worker offline (apuntes/labs/sw.js) y publica apuntes/labs/ en Cloudflare Pages.
.DESCRIPTION
  1. Escanea apuntes/labs/ con scripts/update_labs_sw.py para regenerar PRECACHE_URLS y CACHE_VERSION.
  2. Verifica que Node/npm/Wrangler estén instalados globalmente (nunca crea node_modules/ ni .git en G:\).
  3. Publica únicamente el directorio apuntes/labs/ con wrangler pages deploy.
#>
param(
  [string]$ProjectName = $(if ($env:CF_PAGES_PROJECT) { $env:CF_PAGES_PROJECT } else { "cepre-paul-2027" }),
  [switch]$SkipDeploy
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$labsDir = Join-Path $repoRoot "apuntes\labs"
$updater = Join-Path $repoRoot "scripts\update_labs_sw.py"

if (-not (Test-Path $labsDir)) {
  Write-Error "No existe el directorio: $labsDir"
  exit 1
}

foreach ($forbidden in @("node_modules", ".git")) {
  if ((Test-Path (Join-Path $labsDir $forbidden)) -or (Test-Path (Join-Path $repoRoot $forbidden))) {
    Write-Error "Se detectó '$forbidden' dentro del workspace en Drive. Elimínalo antes de desplegar."
    exit 1
  }
}

$pyCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $pyCmd) {
  Write-Error "Python no está en el PATH."
  exit 1
}

Write-Host "[1/3] Actualizando PRECACHE_URLS y CACHE_VERSION en apuntes/labs/sw.js..." -ForegroundColor Cyan
& $pyCmd.Source -B $updater
if ($LASTEXITCODE -ne 0) {
  Write-Error "Falló update_labs_sw.py (código $LASTEXITCODE)."
  exit $LASTEXITCODE
}

if ($SkipDeploy) {
  Write-Host "[OK] Modo -SkipDeploy activo. sw.js actualizado sin subir a Cloudflare." -ForegroundColor Green
  exit 0
}

Write-Host "[2/3] Verificando Wrangler y sesión de Cloudflare..." -ForegroundColor Cyan
foreach ($extraDir in @("$env:ProgramFiles\nodejs", "$env:APPDATA\npm")) {
  if ((Test-Path $extraDir) -and ($env:PATH -notlike "*$extraDir*")) {
    $env:PATH = "$extraDir;$env:PATH"
  }
}

$nodeCmd = Get-Command node -ErrorAction SilentlyContinue
$npmCmd = Get-Command npm -ErrorAction SilentlyContinue
$wranglerCmd = Get-Command wrangler -ErrorAction SilentlyContinue

if (-not $nodeCmd -or -not $npmCmd) {
  Write-Host "FALTA: Node.js / npm no están instalados en el PC." -ForegroundColor Yellow
  Write-Host "Instala Node.js LTS globalmente (fuera de G:\) ejecutando:"
  Write-Host "  winget install OpenJS.NodeJS.LTS"
  Write-Host "Luego abre una nueva terminal y ejecuta:"
  Write-Host "  npm install -g wrangler"
  Write-Host "  wrangler login"
  exit 1
}

if (-not $wranglerCmd) {
  Write-Host "FALTA: wrangler no está instalado globalmente." -ForegroundColor Yellow
  Write-Host "Instálalo globalmente (sin crear node_modules en G:\) ejecutando:"
  Write-Host "  npm install -g wrangler"
  Write-Host "  wrangler login"
  exit 1
}

$prevEap = $ErrorActionPreference
$ErrorActionPreference = "Continue"
$null = & $wranglerCmd.Source whoami 2>&1
$whoamiExit = $LASTEXITCODE
$ErrorActionPreference = $prevEap
if ($whoamiExit -ne 0) {
  Write-Host "FALTA: No hay sesión activa en Wrangler." -ForegroundColor Yellow
  Write-Host "Inicia sesión ejecutando:"
  Write-Host "  wrangler login"
  exit 1
}

Write-Host "[3/3] Publicando apuntes/labs/ en Cloudflare Pages ($ProjectName, branch=main)..." -ForegroundColor Cyan
Push-Location $repoRoot
try {
  $ErrorActionPreference = "Continue"
  & $wranglerCmd.Source pages deploy "apuntes/labs" --project-name=$ProjectName --branch=main
  $deployExit = $LASTEXITCODE
  $ErrorActionPreference = $prevEap
  if ($deployExit -ne 0) {
    Write-Error "wrangler pages deploy falló con código $deployExit."
    exit $deployExit
  }
} finally {
  $ErrorActionPreference = $prevEap
  Pop-Location
}

Write-Host "[OK] Labs publicados en Cloudflare Pages." -ForegroundColor Green
