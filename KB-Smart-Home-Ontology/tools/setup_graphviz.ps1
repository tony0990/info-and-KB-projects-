# Installs Graphviz into C:\Graphviz so Protege 4.3's OWLViz tab can draw graphs.
# OWLViz runs the "dot" program; Protege 4.3 breaks on paths with spaces such as
# "C:\Program Files\...", so Graphviz goes into a folder without spaces.
#
# Run in PowerShell:  powershell -ExecutionPolicy Bypass -File tools\setup_graphviz.ps1
# Then in Protege:    File -> Preferences -> OWLViz -> path to DOT = C:\Graphviz\bin\dot.exe

$ErrorActionPreference = "Stop"
$version = "16.1.3"
$zipName = "windows_10_cmake_Release_Graphviz-$version-win64.zip"
$url     = "https://gitlab.com/api/v4/projects/4207231/packages/generic/graphviz-releases/$version/$zipName"
$target  = "C:\Graphviz"
$dot     = Join-Path $target "bin\dot.exe"

if (Test-Path $dot) {
    Write-Host "Graphviz is already installed: $dot"
} else {
    $tmp = Join-Path $env:TEMP "graphviz-setup"
    New-Item -ItemType Directory -Force $tmp | Out-Null
    $zip = Join-Path $tmp $zipName
    Write-Host "Downloading Graphviz $version (about 15 MB) from gitlab.com ..."
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing
    Expand-Archive -Path $zip -DestinationPath $tmp -Force
    # the zip holds one top-level folder (Graphviz-<version>-win64); move its content to C:\Graphviz
    $inner = Get-ChildItem $tmp -Directory | Where-Object { Test-Path (Join-Path $_.FullName "bin\dot.exe") } | Select-Object -First 1
    if (-not $inner) { throw "dot.exe not found in the downloaded zip" }
    Move-Item $inner.FullName $target
    Remove-Item $tmp -Recurse -Force
}

& $dot -c          # registers the layout plugins (needed once for the zip build)
& $dot -V
Write-Host ""
Write-Host "Done. In Protege 4.3: File -> Preferences -> OWLViz tab -> set the DOT path to:"
Write-Host "    $dot"
Write-Host "then restart Protege."
