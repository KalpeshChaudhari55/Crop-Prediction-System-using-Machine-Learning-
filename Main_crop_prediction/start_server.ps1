$ErrorActionPreference = 'Stop'
$launcher = Join-Path (Split-Path -Parent $PSScriptRoot) 'start_server.ps1'

if (-not (Test-Path -LiteralPath $launcher)) {
    throw "Could not find the main launcher at: $launcher"
}

& $launcher
