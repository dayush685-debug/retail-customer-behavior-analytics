# Start, stop or check a portable PostgreSQL server.
# Usage: powershell -ExecutionPolicy Bypass -File scripts\local_postgres.ps1 start|stop|status [-Root <folder>]
# The folder must contain pgsql\ (programs) and data\ (cluster).
param(
    [Parameter(Mandatory)][ValidateSet('start', 'stop', 'status')][string]$Action,
    [string]$Root = 'C:\RetailIQ-PostgreSQL'
)

$pgCtl = "$Root\pgsql\bin\pg_ctl.exe"
if (-not (Test-Path $pgCtl)) { throw "PostgreSQL not found in $Root" }

switch ($Action) {
    'start'  { & $pgCtl start -D "$Root\data" -l "$Root\server.log" -w }
    'stop'   { & $pgCtl stop -D "$Root\data" -m fast -w }
    'status' { & $pgCtl status -D "$Root\data" }
}
exit $LASTEXITCODE
