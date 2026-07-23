# Database Backup Tool

Will orchestrate a backup across every tenant database (ADR-002:
database-per-tenant means this is inherently a multi-database operation,
not a single `pg_dump`) plus the platform database. Serves BRS Section
5.1's daily-backup requirement, particularly critical for On-Premise
deployments with no managed-backup cloud service to rely on.

Not implemented — placeholder only.
