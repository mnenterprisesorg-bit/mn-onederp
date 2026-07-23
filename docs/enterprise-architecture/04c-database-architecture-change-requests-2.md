# Documentation Consistency Review — CR-005, CR-006, CR-007

**Document Status:** PROPOSAL — Awaiting Approval
**Classification:** Documentation Consistency Review — no source code, migrations, models, repositories, services, or tests were touched to produce this review.
**Origin:** The three ambiguities identified while implementing Milestone M1A (Identity Foundation), formalized here per your instruction — each traced back through every frozen document, not just Phase 4, before concluding whether a genuine gap exists.

---

## CR-005 — Role Name Uniqueness

### 1. Current Documentation
- **Phase 4 Database Architecture (Canonical Edition v1.1), Section 23.3:** "The named roles from BRS's Permission Matrix (Section 9) and every module's own Permission Matrix (SRS Part 10)... the role list is fixed by product design, not tenant-configurable, replicated as a read-only reference copy into every tenant database."
- **BRS Section 9 (Role-Wise Permission Matrix):** presents a fixed table with 12 distinct role column headers (Super Admin, Company Admin, Branch Mgr, Purchase, Store, Sales/CRM, Service Coord, Engineer, Approver, Accounts, Auditor, Customer/Portal) — a single canonical enumeration, not sample data.
- **Phase 4 Methodology, Section 1.2:** establishes standard columns for every table but says nothing entity-specific about `role`.

### 2. Ambiguity
No frozen document ever states "`role.name` must be unique" as an explicit data-layer rule. However, uniqueness is **strongly implied**, not absent in spirit: BRS Section 9 presents the role list as a fixed, singly-named enumeration (not a scenario where "Branch Manager" could legitimately appear twice with different meanings), and Phase 4 Section 23.3 itself describes the list as "fixed by product design, not tenant-configurable" — language that only makes sense if each name is meant to denote exactly one role. The gap is that this implication was never translated into an explicit constraint statement, unlike every sibling definition table (`site_type_definition`, `asset_domain_definition`, `relationship_type_definition`, `notification_event_type_definition`), which all explicitly state `Unique: lower(name) where is_deleted=false`.

### 3. Recommended Clarification
Add to Phase 4 Section 23.3: **`Unique: lower(name) where is_deleted=false`** — the exact pattern already used by every sibling definition table. This makes explicit what BRS Section 9's fixed enumeration and Section 23.3's own "fixed by product design" language already imply; it does not change the intended design, only states it.

### 4. Documentation Sections Affected
- Phase 4 Database Architecture, Section 23.3 (the only edit needed).
- BRS Section 9 needs no edit — it's cited as supporting evidence for the implication, not itself ambiguous.

### 5. Does the Current Implementation Already Conform?
**Partially.** `RoleService.create_role()` performs an application-level duplicate-name check before creating a role (a best-effort substitute, explicitly documented in its own docstring as *not* a guarantee). The database itself has no `UNIQUE` constraint on `role.name` — correctly, since the frozen text never stated one at the time of implementation, and Coding Standards Section 12 prohibits inventing a constraint the frozen spec doesn't state.

### 6. Are Implementation Changes Required?
**Yes, if this CR is approved** — a `UNIQUE` index on `role.name` (matching the pattern already used for `tenant_channel_config.event_type_id` under CR-004) would need to be added to the model and a new migration. **Not done in this review** — documentation only, per your instruction.

---

## CR-006 — Permission Entity Definition

### 1. Current Documentation
- **Phase 4 Section 23.4:** describes `permission`'s *purpose* precisely ("enumerates the discrete actions a role can be granted... one row per action named across every module's own Permission Matrix") but states no column list — the only entity in all of Section 23 where this is true.
- **BRS Section 9 / SRS Part 10 (each module):** describe permissions as a **role × capability matrix in prose** (e.g., "Branch Manager: Full" for a given module), never as atomic, individually-named database rows.

### 2. Ambiguity
Two distinct gaps, worth separating:
- **(a) No explicit column list for `permission` itself.** Unlike `role` (which at least states `id UUID PK, name VARCHAR(50) NOT NULL`), Section 23.4 gives no equivalent for `permission`.
- **(b) No documented convention for decomposing the prose Permission Matrices into atomic `permission.name` values.** BRS/SRS describe permissions at the role×module×capability level (e.g., "approve" within the Service module for the Approver role) — nothing in any frozen document specifies the naming convention (verb_noun? module-scoped? a code?) or granularity (one row per module-action pair? finer? coarser?) a `permission` row should use.

Gap (a) is a minimal, single-table clarification. Gap (b) is substantially larger — it affects how all 19 modules' worth of permissions eventually get seeded, not a single sentence's worth of fix. Per your instruction to "propose only the minimum clarification necessary," this CR addresses (a) only and flags (b) as a separate, larger follow-up rather than folding it in.

### 3. Recommended Clarification
Add to Phase 4 Section 23.4: **`Columns: id UUID PK, name VARCHAR(100) NOT NULL, Tier 1`** — the same shape as `role`, with `name` sized to 100 characters (Section 23.4's own example permission names — "view_financial_reports" — run longer than example role names). No additional business attributes proposed, per your instruction — this is the minimal structural completion, not a redesign.

**Flagged separately, not part of this CR's recommendation:** gap (b), the naming-convention question, is a candidate for its own future discussion once real per-module permission seeding begins — likely at whichever milestone first needs to populate real `permission` rows for a business module.

### 4. Documentation Sections Affected
Phase 4 Database Architecture, Section 23.4 (column list addition only).

### 5. Does the Current Implementation Already Conform?
**Yes.** The `Permission` model built at Milestone M1A already implements exactly this shape: `id UUID PK`, `name VARCHAR(100) NOT NULL`, Tier 1 audit columns. This was the inferred shape at implementation time, flagged as an inference in the model's own docstring — it happens to be exactly what this CR now formally recommends.

### 6. Are Implementation Changes Required?
**No implementation changes required.**

---

## CR-007 — Role-Permission Mapping Definition

### 1. Current Documentation
- **Phase 4 Section 23.4:** "`role_permission` is a join table: `role_id FK→role(id)`, `permission_id FK→permission(id)`." — states the two foreign keys explicitly, nothing else.
- **Phase 4 Methodology, Section 1.2:** *"Standard columns, every table. Per BR-CORE-002 (frozen BRS), every table carries: `id` (primary key), `created_by`, `created_at`, `updated_by`, `updated_at`, `is_deleted`, `deleted_by`, `deleted_at`. Applied uniformly by convention, not re-derived per module."*

### 2. Clarify Only: Primary Key Strategy, Foreign Keys, Uniqueness Rules

**Primary key strategy — NOT actually ambiguous.** Phase 4 Methodology Section 1.2 already states, platform-wide, that every table carries a surrogate `id` primary key, "applied uniformly by convention, not re-derived per module" — meaning Section 23.4's silence on `role_permission`'s own `id` column is *expected*, not a gap: the general rule already covers it, and restating it per table would contradict the Methodology's own stated intent to apply it "by convention," not by repetition. **No clarification needed here.**

**Foreign keys — NOT ambiguous.** Section 23.4 states both explicitly (`role_id`, `permission_id`). **No clarification needed here.**

**Uniqueness rules — genuinely missing.** No frozen document states whether a role may be granted the same permission twice — i.e., whether `(role_id, permission_id)` must be unique, or whether two separate grant rows for the same pair are a valid (if redundant) state. This is the one real gap among the three you asked to review.

### 3. Recommended Clarification
Add to Phase 4 Section 23.4: **`Unique: (role_id, permission_id) where is_deleted=false`** — the only genuinely missing piece; matches the consistent pattern already used by every other join/link table in Phase 4 (`service_ticket_asset_link`, `user_role` itself). No change to primary key or foreign key documentation, since neither is actually ambiguous (see above).

### 4. Documentation Sections Affected
Phase 4 Database Architecture, Section 23.4 (uniqueness statement addition only).

### 5. Does the Current Implementation Already Conform?
**Yes.** The `RolePermission` model built at Milestone M1A already implements: a UUID surrogate primary key (correctly following Methodology Section 1.2, already-established convention — not a new inference), and a `UNIQUE(role_id, permission_id)` partial index — an inference made during M1A specifically because every other join table in Phase 4 follows this pattern, which happens to be exactly what this CR now formally recommends.

### 6. Are Implementation Changes Required?
**No implementation changes required.**

---

## Summary

| CR | Gap Found | Canonical Source Exists? | Implementation Conforms? | Changes Required |
|---|---|---|---|---|
| CR-005 | `role.name` uniqueness never explicit | Implied (BRS Section 9, Phase 4 Section 23.3's own framing) but not stated as a constraint | Partial (app-level check only, no DB constraint) | **Yes**, if approved |
| CR-006 | `permission`'s column list never stated | No — genuine gap | **Yes**, already matches | **No implementation changes required** |
| CR-007 | `role_permission` uniqueness never stated (PK/FK already fine) | PK: yes (Methodology 1.2). FK: yes (Section 23.4). Uniqueness: no | **Yes**, already matches | **No implementation changes required** |

Two of three CRs require no implementation change at all — the inferences made during M1A, each flagged as an inference at the time rather than presented as certain, turn out to already match the correct documentation fix. CR-005 is the one place the implementation correctly held back from adding an unstated constraint, and is now the one place a real (future, not-yet-made) implementation change follows from approval.

---

**STOP.** No documentation updated, no implementation changed. Awaiting your approval of CR-005, CR-006, and CR-007.
