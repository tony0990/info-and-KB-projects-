# Run the Museum Provenance demo end to end on SQL Server (Windows).
# Usage: .\run_demo.ps1                      (localhost, Windows login)
#        .\run_demo.ps1 -Server ".\SQLEXPRESS" -Database MuseumProvenanceDB
# Needs sqlcmd (comes with SSMS / SQL Server). -I turns QUOTED_IDENTIFIER on,
# -b stops on the first error, -C trusts the local server certificate.
param(
    [string]$Server = "localhost",
    [string]$Database = "MuseumProvenanceDB"
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
function Invoke-Step([string]$File, [string]$Out = "") {
    $sqlArgs = @("-S", $Server, "-E", "-C", "-I", "-b", "-W", "-d", $Database, "-i", $File)
    if ($Out) { $sqlArgs += @("-o", $Out) }
    & sqlcmd @sqlArgs
    if ($LASTEXITCODE -ne 0) { throw "sqlcmd failed on $File" }
}
& sqlcmd -S $Server -E -C -b -Q "IF DB_ID(N'$Database') IS NULL CREATE DATABASE [$Database];"
if ($LASTEXITCODE -ne 0) { throw "could not create database $Database" }
Invoke-Step "02-database-design\01_schema.sql"
Invoke-Step "04-data-and-queries\02_sample_data.sql"
Invoke-Step "04-data-and-queries\03_queries.sql" "04-data-and-queries\outputs\query_results_sqlcmd.txt"
Invoke-Step "02-database-design\04_constraint_tests.sql"
Write-Host "Done. Query output: 04-data-and-queries\outputs\query_results_sqlcmd.txt"
Write-Host "It must match outputs\query_results.txt row for row."
Write-Host "Full automatic check: python verification\run_sqlserver.py"
