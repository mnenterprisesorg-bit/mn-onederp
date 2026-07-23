# Enterprise Architecture Package — Frozen

This directory is the single source of truth for MN OneERP's implementation.
Every file below is frozen; changes require a formal Change Request, the
same discipline `04a-database-architecture-change-requests.md` itself
followed.

| # | Document | Status |
|---|---|---|
| 1 | Business Analysis | Frozen (approved earlier in this project's history; not separately filed as its own document in this package) |
| 2 | `02-brs.md` — Business Requirements Specification | Frozen |
| 3 | `03-srs.md` — Software Requirements Specification | Frozen |
| 4 | `04-database-architecture-canonical-v1.3.md` — Database Architecture (**current**) | Frozen, Canonical Edition v1.3 |
| — | `04-database-architecture-archived-v1.0.md` | Archived — historical reference only, superseded by v1.1 |
| — | `04-database-architecture-archived-v1.1.md` | Archived — historical reference only, superseded by v1.2 |
| — | `04-database-architecture-archived-v1.2.md` | Archived — historical reference only, superseded by v1.3 |
| — | `04a-database-architecture-change-requests.md` — CR-001 through CR-004, applied in v1.1 | Applied |
| — | `04b-er-diagram-canonical-v1.1.md` — Enterprise ER Diagram | Frozen, **not yet re-synchronized with v1.2 or v1.3** — see note below |
| — | `04c-database-architecture-change-requests-2.md` — CR-005, CR-006, CR-007, found during Milestone M1A implementation | Applied, in v1.2 |
| — | `04d-database-architecture-cr-008.md` — CR-008, the RC-1 SEC-002 remediation | Applied, in v1.3 |
| 5 | `05-api-design.md` | Frozen |
| 6 | `06-uiux-design.md` | Frozen |
| 7 | `07-development-blueprint.md` | Frozen |
| 8 | `08-master-implementation-roadmap.md` | Frozen |
| 9 | `09-coding-standards.md` — the engineering constitution | Frozen |

## How to use this during implementation

- Every business-rule-implementing function cites its `BR-###`/`SRS-LOGIC-###` ID from `03-srs.md` (Coding Standards Section 5) — that's how the traceability chain from requirement to code stays intact.
- Every module's folder structure (both `backend/app/` and `frontend/lib/features/`) mirrors the module numbering used consistently since `02-brs.md` — see `07-development-blueprint.md` Sections 3-4.
- **Always read `04-database-architecture-canonical-v1.3.md`, never an archived edition** — both archived editions are preserved for history only.
- Module build order follows `08-master-implementation-roadmap.md` Section 1 exactly — do not reorder without a Change Request.

## Known synchronization gap

`04b-er-diagram-canonical-v1.1.md` reflects Phase 4 through v1.1 (CR-001–004) but not yet v1.2 (CR-005–007) — it still shows `role`, `permission`, and `role_permission` without their newly-clarified uniqueness constraints and column list. Not resolved in this documentation-synchronization pass, since only Phase 4 itself and the M1A implementation were in scope — flagged for a future synchronization pass, same discipline as when v1.1 briefly left the ER Diagram unsynchronized before its own dedicated pass.
