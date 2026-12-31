# Start, stop or check this project's own PostgreSQL server (port 5433).
# Usage: powershell -ExecutionPolicy Bypass -File scripts\local_postgres.ps1 start|stop|status
param([Parameter(Mandatory)][ValidateSet('start', 'stop', 'status')][string]$Action)

$root = 'C:\RetailIQ-PostgreSQL'
$pgCtl = "$root\pgsql\bin\pg_ctl.exe"
if (-not (Test-Path $pgCtl)) { throw "PostgreSQL not found in $root" }

switch ($Action) {
    'start'  { & $pgCtl start -D "$root\data" -l "$root\server.log" -w }
    'stop'   { & $pgCtl stop -D "$root\data" -m fast -w }
    'status' { & $pgCtl status -D "$root\data" }
}
exit $LASTEXITCODE
