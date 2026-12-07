#Requires -Version 7.0
$ErrorActionPreference = 'Stop'

$localCommands = @(
    'slice-sheet', 'cutout', 'unpack-atlas', 'extract', 'compose-atlas',
    'compose-cycle', 'compose-gif', 'preview', 'inspect', 'inspect-motion',
    'inspect-holds', 'export-pngs', 'export-aseprite', '--help'
)

if ($args.Count -eq 0 -or $args[0] -cnotin $localCommands) {
    throw "Choose an offline Sprite Gen command: $($localCommands -join ', ')."
}

$executable = Join-Path $PSScriptRoot '.venv/Scripts/sprite-gen.exe'
if (!(Test-Path -LiteralPath $executable -PathType Leaf)) {
    throw 'Install the project-local Sprite Gen environment as shown in docs/ASSET_QC.md.'
}

& $executable @args
exit $LASTEXITCODE
