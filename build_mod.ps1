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

    # Alguns caminhos do mod consultam en-US mesmo com o cliente em pt-BR.
    # Como este pacote é exclusivamente brasileiro, espelhar todas as tabelas
    # traduzidas impede que títulos e textos reapareçam em inglês nesses fluxos.
    $ptBrLanguageDirectory = Join-Path $temporaryDirectory 'Server\Languages\pt-BR'
    $enUsLanguageDirectory = Join-Path $temporaryDirectory 'Server\Languages\en-US'
    New-Item -ItemType Directory -Path $enUsLanguageDirectory -Force | Out-Null
    Get-ChildItem -LiteralPath $ptBrLanguageDirectory -Filter '*.lang' -File | ForEach-Object {
        $enUsTable = Join-Path $enUsLanguageDirectory $_.Name
        Copy-Item -LiteralPath $_.FullName -Destination $enUsTable -Force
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
