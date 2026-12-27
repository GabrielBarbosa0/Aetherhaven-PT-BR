[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$OriginalJar,

    [string]$OutputJar
)

$ErrorActionPreference = 'Stop'

if ([string]::IsNullOrWhiteSpace($OutputJar)) {
    $OutputJar = Join-Path $PSScriptRoot 'build\Aetherhaven-5.0.4-pt-BR.jar'
}

$sourceJar = (Resolve-Path -LiteralPath $OriginalJar).Path
$overlay = Join-Path $PSScriptRoot 'overlay'
$jarTool = (Get-Command jar.exe -ErrorAction Stop).Source
$outputPath = [IO.Path]::GetFullPath($OutputJar)
$outputDirectory = Split-Path -Parent $outputPath
$temporaryDirectory = Join-Path ([IO.Path]::GetTempPath()) ("aetherhaven-ptbr-" + [guid]::NewGuid())

if (-not (Test-Path -LiteralPath $overlay -PathType Container)) {
    throw "Pasta de overlay não encontrada: $overlay"
}

New-Item -ItemType Directory -Path $temporaryDirectory | Out-Null
New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null

try {
    Push-Location $temporaryDirectory
    try {
        & $jarTool --extract --file $sourceJar
        if ($LASTEXITCODE -ne 0) {
            throw "Falha ao extrair o JAR original (código $LASTEXITCODE)."
        }
    }
    finally {
        Pop-Location
    }

    Get-ChildItem -LiteralPath $overlay -File -Recurse | ForEach-Object {
        $relativePath = $_.FullName.Substring($overlay.Length).TrimStart([char[]]@('\', '/'))
        $destination = Join-Path $temporaryDirectory $relativePath
        New-Item -ItemType Directory -Path (Split-Path -Parent $destination) -Force | Out-Null
        Copy-Item -LiteralPath $_.FullName -Destination $destination -Force
    }

    # Alguns caminhos de interface do mod consultam en-US mesmo com o cliente
    # em pt-BR. Espelhar as tabelas brasileiras usadas por esses caminhos evita
    # que títulos de missão, profissões e nomes de edifício reapareçam em inglês.
    $fallbackTables = @(
        'aetherhaven_story_quests.lang',
        'aetherhaven_town.lang',
        'aetherhaven_ui_town.lang',
        'aetherhaven_ui_journal_items_tail.lang',
        'aetherhaven_buildings.lang',
        'aetherhaven_barn.lang',
        'aetherhaven_block_palettes.lang',
        'aetherhaven_mastery.lang',
        'aetherhaven_townsfolk_profile.lang'
    )
    foreach ($table in $fallbackTables) {
        $ptBrTable = Join-Path $temporaryDirectory ("Server\Languages\pt-BR\" + $table)
        $enUsTable = Join-Path $temporaryDirectory ("Server\Languages\en-US\" + $table)
        if (-not (Test-Path -LiteralPath $ptBrTable -PathType Leaf)) {
            throw "Tabela pt-BR não encontrada: $ptBrTable"
        }
        Copy-Item -LiteralPath $ptBrTable -Destination $enUsTable -Force
    }

    if (Test-Path -LiteralPath $outputPath) {
        Remove-Item -LiteralPath $outputPath -Force
    }

    & $jarTool --create --file $outputPath -C $temporaryDirectory .
    if ($LASTEXITCODE -ne 0) {
        throw "Falha ao criar o JAR traduzido (código $LASTEXITCODE)."
    }

    $hash = Get-FileHash -Algorithm SHA256 -LiteralPath $outputPath
    Write-Host "JAR criado: $outputPath"
    Write-Host "SHA-256: $($hash.Hash)"
}
finally {
    if (Test-Path -LiteralPath $temporaryDirectory) {
        Remove-Item -LiteralPath $temporaryDirectory -Recurse -Force
    }
}
