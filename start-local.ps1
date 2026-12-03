param([ValidateRange(1024,65535)][int]$Port = 9412)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$npmCache = Join-Path $PSScriptRoot '.local/npm'
$runtimePath = Join-Path $PSScriptRoot '.local/runtime'
$dedicatedCli = Join-Path $runtimePath 'node_modules/@wp-playground/cli/wp-playground.js'
$cli = Get-ChildItem -LiteralPath (Join-Path $npmCache '_npx') -Directory -ErrorAction SilentlyContinue |
    ForEach-Object { Join-Path $_.FullName 'node_modules/@wp-playground/cli/wp-playground.js' } |
    Where-Object { Test-Path -LiteralPath $_ } |
    Select-Object -First 1
if (-not $cli) {
    $cli = $dedicatedCli
    if (-not (Test-Path -LiteralPath $cli)) {
        New-Item -ItemType Directory -Path $runtimePath -Force | Out-Null
        & npm.cmd install --prefix $runtimePath --cache $npmCache --no-audit --no-fund @wp-playground/cli@3.1.67
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
}
& node --import './local-loopback.mjs' $cli server --wp=6.9 --php=8.3 --workers=1 "--port=$Port" --blueprint=blueprint.json --blueprint-may-read-adjacent-files --login
exit $LASTEXITCODE


