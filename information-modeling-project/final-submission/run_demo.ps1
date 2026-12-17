# Run the Museum Provenance demo end to end on Windows.
# Usage: .\run_demo.ps1 -Dialect sqlserver    (SSMS/sqlcmd machines)
#        .\run_demo.ps1 -Dialect postgresql   (needs psql on PATH)
param(
    [ValidateSet("sqlserver", "postgresql")]
    [string]$Dialect = "sqlserver",
    [string]$Database = ""
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ($Dialect -eq "sqlserver") {
    if (-not $Database) { $Database = "MuseumProvenanceDB" }
    sqlcmd -S localhost -E -d $Database -i "02-database-design\sqlserver\01_schema.sql"
    sqlcmd -S localhost -E -d $Database -i "04-data-and-queries\sqlserver\02_sample_data.sql"
    sqlcmd -S localhost -E -d $Database -i "04-data-and-queries\sqlserver\03_queries.sql" `
        -o "04-data-and-queries\outputs\query_results_sqlserver.txt"
    sqlcmd -S localhost -E -d $Database -i "02-database-design\sqlserver\04_constraint_tests.sql"
    Write-Host "Done. Compare outputs\query_results_sqlserver.txt with the saved"
    Write-Host "outputs\query_results.txt - they must match row for row."
} else {
    if (-not $Database) { $Database = "museum_provenance" }
    createdb $Database 2>$null
    psql -v ON_ERROR_STOP=1 -d $Database -f "02-database-design/postgresql/01_schema.sql"
    psql -v ON_ERROR_STOP=1 -d $Database -f "04-data-and-queries/postgresql/02_sample_data.sql"
    psql -v ON_ERROR_STOP=1 -d $Database -f "04-data-and-queries/postgresql/03_queries.sql" `
        -o "04-data-and-queries/outputs/query_results_postgresql.txt"
    psql -d $Database -f "02-database-design/postgresql/04_constraint_tests.sql"
    Write-Host "Done. Compare outputs\query_results_postgresql.txt with the saved"
    Write-Host "outputs\query_results.txt - they must match row for row."
}
