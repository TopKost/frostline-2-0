#Requires -Version 7.0
param(
    [Parameter(Mandatory)]
    [string] $GodotPath
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$executable = Join-Path $PSScriptRoot 'godot-mcp.exe'
$godot = (Get-Item -LiteralPath $GodotPath).FullName
$configPath = Join-Path $root '.mcp.json'

$generated = & $executable config --project $root --godot $godot --tools project,game,scene,node
if ($LASTEXITCODE) {
    throw 'OREBRON configuration generation failed.'
}

$jsonLines = $generated | Where-Object { $_ -notmatch '^(#|claude mcp add )' }
$entry = ($jsonLines -join "`n" | ConvertFrom-Json -AsHashtable).mcpServers.godot
if (!$entry.command -or !$entry.args) {
    throw 'OREBRON did not emit a valid Godot MCP entry.'
}

$config = @{mcpServers = @{}}
if (Test-Path -LiteralPath $configPath) {
    $config = Get-Content -LiteralPath $configPath -Raw | ConvertFrom-Json -AsHashtable
    if (!$config.Contains('mcpServers')) {
        $config.mcpServers = @{}
    }
}
$config.mcpServers.godot = $entry
$config | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $configPath -Encoding utf8NoBOM
