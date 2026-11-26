# Synthetic backup and restore verification

This procedure is only for **Development V1 / Research Demonstration**. It is
not a production disaster-recovery policy and must
never be pointed at a database containing real user data.

Run with the documented localhost Compose services healthy:

```powershell
.venv\Scripts\python.exe scripts\verify_backup_restore.py
```

The script refuses unexpected database names and the non-documented host port.
It creates uniquely named `quishguard_backup_source_*` and
`quishguard_backup_restore_*` databases, generates credentials in memory, and
seeds only `example.test` data through the real API. Before dumping, it verifies
the Alembic revision, row bounds, eleven named constraints, exact ownership,
32-byte session/token digests, and the absence of the raw URL path and account
email from minimized analysis metadata.

The dump uses the pinned PostgreSQL container's `pg_dump` in custom format with
owner and ACL metadata excluded. It is written only inside the repository's
ignored `tmp/` directory. The restore uses `pg_restore --exit-on-error` into the
second temporary database. Source and restored revision, constraints, and row
counts must match exactly.

The restored application must then:

- resolve the restored authenticated session;
- return the one saved analysis to its owner;
- return the recorded Knowledge Check progress;
- consume the restored email-verification code once;
- consume the restored password-reset code once;
- revoke the pre-reset session; and
- allow login only with the new generated password.

In `finally` cleanup, both temporary databases are terminated and dropped and
the dump is deleted. A follow-up query must find zero `quishguard_backup_*`
databases and zero `tmp/backup-restore-*` directories.

## Recorded Sprint 7 evidence

Run date: 2026-07-29.

```text
revision=410d5679314f
row_counts=users:1,sessions:2,analyses:1,knowledge_check_attempts:1,topic_progress:1,account_tokens:2,transfer_operations:1,rate_limit_windows:5,security_audit_events:2
constraints_verified=11
ownership_and_access=verified
sessions_and_tokens=verified
minimized_metadata=verified
dump_deleted=true
temporary_databases=0
temporary_directories=0
```

Residual boundary: this verifies logical backup/restore against one local
PostgreSQL 17.10 container. It does not test media loss, encryption-at-rest,
remote object storage, point-in-time recovery, cross-major upgrades, or a
production operator runbook.

## Release rollback boundary

Source code and release tags, configuration structure, secrets, database data,
and generated research artifacts are separate recovery domains. Source and
reviewed tags may be checked out from Git. Configuration structure comes from
committed examples; secret values must be regenerated through an approved
secret process and must never be restored from documentation. Database data
requires a reviewed logical backup. Research outputs must be reproduced from
approved governed inputs rather than treated as operational database backups.

There is no supported production downgrade for this research release. Never
run an older application against a newer schema or reverse Alembic on important
data without a release-specific compatibility and backup review. For local
synthetic rollback, stop the API, preserve a reviewed schema-compatible dump,
check out the intended commit, start the pinned services, migrate an empty
database to that commit's head, restore only when schema compatibility is
proven, then repeat ownership/access, orphan, session/token, and row-count
checks before use.
