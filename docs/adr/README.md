# Architecture Decision Records

Records the *why* behind implementation-level decisions made once
Milestone M0 turned frozen planning documents into actual code — distinct
from the frozen Enterprise Architecture Package itself (`../enterprise-architecture/`),
which records business/architectural decisions made *during* planning.

| ADR | Decision | Status |
|---|---|---|
| [ADR-001](ADR-001-riverpod-state-management.md) | Riverpod for Flutter state management | Accepted |
| [ADR-002](ADR-002-database-per-tenant.md) | Database-per-tenant architecture | Accepted (frozen at Phase 4) |
| [ADR-003](ADR-003-tenant-context-resolution.md) | Tenant context resolution mechanism | Accepted (skeleton implemented) |
| [ADR-004](ADR-004-offline-synchronization-strategy.md) | Offline sync engine design | Accepted (frozen at SRS Module 11; skeleton implemented) |
| [ADR-005](ADR-005-cross-cutting-platform-services.md) | Shared services built before business modules | Accepted (frozen at Phase 4/Roadmap) |

New ADRs are added, never edited after acceptance — a changed decision
gets a new ADR that supersedes the old one, same discipline the Database
Dependency Register used for tracking resolution status.
