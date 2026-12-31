# PostgreSQL Backup Plan

**Status, 2026-12-31**

- **Stage 1 done.** Both data directories were copied to `C:\Backups\PostgreSQL\2026-12-31`. Every file matched by SHA-256 hash (994 and 984 files). A second copy on another drive has not been made.
- **Stage 2 not done.** The backups have not been opened by a server, so they are verified copies but not proven restorable.
- **Stage 3 done** with PostgreSQL 18.7. See the [database guide](database_guide.md).

**Rule:** The PostgreSQL 17 and 19 data directories must not be deleted, modified or started in place.

## Current state (read-only inspection, 2026-12-31)

| | PostgreSQL 17 | PostgreSQL 19 |
|---|---|---|
| Server programs | Missing | Missing |
| Data directory | 994 files, 39.5 MB | 984 files, 40.3 MB |
| Last file change | 2026-07-04 | 2026-12-09 |
| Database folder IDs | 1, 4, 5 | 1, 4, 5 |
| External tablespaces | None | None |

IDs 1, 4 and 5 are the built-in `template1`, `template0` and `postgres` databases. No separately created database is present in either directory. Tables could still exist inside `postgres`, so both directories are treated as valuable.

The PostgreSQL 19 log for 2026-12-09 shows its program files disappearing while the server was running. The cause is unknown.

## Stage 1: File-level backup

Requires approval. Confirm that no `postgres` process is running, then copy each complete data directory to a dated folder outside OneDrive:

```powershell
$dest = "C:\Backups\PostgreSQL\$(Get-Date -Format yyyy-MM-dd)"
foreach ($v in 17, 19) {
    robocopy "C:\Program Files\PostgreSQL\$v\data" "$dest\$v\data" /E /COPY:DAT /DCOPY:DAT /R:1 /W:1
    if ($LASTEXITCODE -ge 8) { throw "Backup of version $v failed" }
}
```

Compare file counts and SHA-256 hashes between source and backup. Keep a second copy on another drive, because a backup on the same disk does not protect against disk failure.

## Stage 2: Prove the backup is readable

A copied folder is not a proven backup until a server can open it.

1. Obtain PostgreSQL programs of the **same major version** as each backup.
2. Make a second working copy of the backup, and start the server on that copy using an unused port.
3. List the databases and tables, then export with `pg_dumpall`.
4. Restore the export to a scratch server and compare row counts.

The original passwords may be needed for this stage.

## Stage 3: Database for this project

Recommended: run separate PostgreSQL programs with a **new, empty data directory** outside `C:\Program Files\PostgreSQL`, on port 5433. This project then never needs the two existing installations, and repairing them becomes optional.

Avoid running the PostgreSQL 19 installer over the current folder, because it could reuse or alter the existing data directory.
