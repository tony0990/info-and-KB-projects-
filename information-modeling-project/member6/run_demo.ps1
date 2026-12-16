# Member 6 demo runner (Windows PowerShell).
# Usage:
#   .\run_demo.ps1 -Dialect sqlserver    # needs sqlcmd + SQL Server
#   .\run_demo.ps1 -Dialect postgresql   # needs psql + PostgreSQL
# Runs 01 schema -> 02 sample data -> 03 queries -> 04 constraint tests
# and saves the query output under outputs\.
param(
    [ValidateSet("sqlserver", "postgresql")]
    [string]$Dialect = "sqlserver",
    [string]$Server = "localhost",
    [string]$Database = "MuseumProvenanceDB"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force outputs | Out-Null

if ($Dialect -eq "sqlserver") {
    Write-Host "Creating database $Database if needed..."
    sqlcmd -S $Server -E -Q "IF DB_ID(N'$Database') IS NULL CREATE DATABASE [$Database];"
    foreach ($f in "01_schema.sql", "02_sample_data.sql") {
        Write-Host "Running sqlserver\$f ..."
        sqlcmd -S $Server -E -d $Database -b -i "sqlserver\$f"
    }
    Write-Host "Running sqlserver\03_queries.sql ..."
    sqlcmd -S $Server -E -d $Database -b -i "sqlserver\03_queries.sql" `
        -o "outputs\query_results_sqlserver.txt"
    Get-Content "outputs\query_results_sqlserver.txt"
    Write-Host "Running sqlserver\04_constraint_tests.sql (8 PASS lines expected)..."
    sqlcmd -S $Server -E -d $Database -i "sqlserver\04_constraint_tests.sql"
} else {
    if ($Database -eq "MuseumProvenanceDB") { $Database = "museum_provenance" }
    Write-Host "Creating database $Database if needed..."
    psql -h $Server -d postgres -tc `
        "SELECT 1 FROM pg_database WHERE datname = '$Database'" |
        Select-String 1 | Out-Null
    if ($LASTEXITCODE -ne 0) { createdb -h $Server $Database }
    foreach ($f in "01_schema.sql", "02_sample_data.sql") {
        Write-Host "Running postgresql\$f ..."
        psql -v ON_ERROR_STOP=1 -h $Server -d $Database -f "postgresql\$f"
    }
    Write-Host "Running postgresql\03_queries.sql ..."
    psql -v ON_ERROR_STOP=1 -h $Server -d $Database `
        -f "postgresql\03_queries.sql" `
        -o "outputs\query_results_postgresql.txt"
    Get-Content "outputs\query_results_postgresql.txt"
    Write-Host "Running postgresql\04_constraint_tests.sql (8 PASS lines expected)..."
    psql -h $Server -d $Database -f "postgresql\04_constraint_tests.sql"
}
Write-Host "Done. Compare the query output with outputs\query_results.txt."
