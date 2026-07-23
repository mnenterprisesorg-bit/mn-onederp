# Phase 4 Documentation Consistency Change Requests

**Document Status:** PROPOSAL — Awaiting Approval
**Classification:** Documentation Consistency Corrections — **NOT Architecture Changes.**
**Origin:** All four CRs below were surfaced during the standalone Enterprise ER Diagram's line-by-line verification against the frozen Phase 4 Database Architecture — none were introduced by the ER Diagram itself; all four are pre-existing internal inconsistencies within Phase 4's own frozen text.
**Scope:** Exactly four CRs. No additional CRs are included.

---

## CR-001 — Credit Note / Debit Note Entity

**Problem Summary**
Phase 4 contains an ambiguity where "credit_note / debit_note" appears as if it names two entities in one location, but behaves as a single entity with a `note_type` discriminator elsewhere in the same definition — the two readings were never reconciled.

**Affected Sections**
- Phase 4 Database Architecture, Section 10.1 (entity definition)
- Phase 4 Database Architecture, Section 10.2 (Relationships & Cardinality)
- Phase 4 Database Architecture, Section 10.4 (Traceability Matrix)
- Enterprise ER Diagram, Section 3.7

**Existing Definitions**
- *Section 10.1, as written:* `**credit_note** / **debit_note** — id UUID PK, original_invoice_id UUID NOT NULL FK→invoice(id), amount NUMERIC(14,2) NOT NULL CHECK (amount > 0), reason TEXT NOT NULL, note_type VARCHAR(10) NOT NULL CHECK IN ('credit','debit')` — the slash in the name suggests two entities; the single `note_type` column suggests one.
- *Section 10.2, as written:* `invoice (1) → (N) credit_note/debit_note` — the same slash notation, carried into the relationship statement without resolving it either.
- *Section 10.4, as written:* the Traceability Matrix lists one row, "credit_note/debit_note," again unresolved.

**Canonical Definition**
One entity, one name: **`credit_debit_note`**. The `note_type` column already present in the existing definition is precisely what a single, well-named table needs to distinguish the two document types — no structural or column change is required, only removing the ambiguous slash naming in favor of one explicit name. This choice preserves the original architecture exactly: the column-level design (one table, `note_type`-discriminated) was already correct and internally consistent; only the *name* was ambiguous. Renaming to `credit_debit_note` doesn't alter behavior, storage, or any relationship — it makes explicit what the column structure already implied.

**Architectural Impact**
None. The single-table-with-discriminator design was already the intended structure — this corrects naming, not architecture.

**Database Impact**
One entity name, applied consistently across Sections 10.1, 10.2, and 10.4. No column, type, or constraint changes.

**API Impact**
API Design Section 11 (Module 7) already describes "Issue Credit Note" and "Issue Debit Note" as two named actions writing to what should be one underlying resource, distinguished by `note_type`. No new operations needed — this CR aligns the documentation's entity name with what the API layer already assumes; only the resource name referenced in that section's prose needs updating to `credit_debit_note`.

**UI Impact**
UI/UX Design Section 10 (Module 7) already specifies a single "Credit/Debit Note Form" screen with a type-distinguishing field. No UI behavior change required.

**Backward Compatibility**
Not applicable — no implementation exists yet (Milestone M0 has not begun). This is a pre-implementation naming correction with zero migration burden.

**Final Approved Definition** *(pending your approval)*
Entity name: `credit_debit_note`. Columns unchanged from the existing definition: `id UUID PK`, `original_invoice_id UUID NOT NULL FK→invoice(id)`, `amount NUMERIC(14,2) NOT NULL CHECK (amount > 0)`, `reason TEXT NOT NULL`, `note_type VARCHAR(10) NOT NULL CHECK IN ('credit','debit')`. Tier 2 (unchanged).

---

## CR-002 — `voucher.payee_id` Inconsistency

**Problem Summary**
Section 20.1 and Section 23.13 describe conflicting structures for the same table's payee representation — Section 20.1 (the table's own defining section) was never updated after Section 23.13 (written later, elsewhere in the document) proposed a different, more complete design.

**Affected Sections**
- Phase 4 Database Architecture, Section 20.1 (Module 17's own entity definition)
- Phase 4 Database Architecture, Section 23.13 (Cross-Cutting Platform Foundation's later resolution)
- Enterprise ER Diagram, Section 3.7

**Existing Definitions**
- *Section 20.1, as written:* `payee_id UUID (forward reference — could resolve to vendor or a generic payee)` — a single, unresolved column.
- *Section 23.13, as written:* `voucher.payee_type VARCHAR(20) NOT NULL CHECK IN ('vendor','customer','other')`, `voucher.payee_id UUID` (nullable — populated only when `payee_type` is 'vendor' or 'customer'), `voucher.payee_name VARCHAR(200)` (populated only when `payee_type = 'other'`) — a three-column resolution.

**Comparison and Determination of Authoritative Design**
Section 20.1 was written first, before the platform's full identity/reference model (Cross-Cutting Platform Foundation) existed — at that point, "vendor or a generic payee" was correctly flagged as an open question, not yet a real answer. Section 23.13 was written specifically to close that open question, with the benefit of the fuller picture: a Voucher's payee can genuinely be a Vendor (Payment voucher), a Customer (Receipt voucher), or a one-off party in neither master (e.g., a utility payment) — three cases a single `payee_id` cannot express. **Section 23.13 is the authoritative design** — it is the later, deliberate resolution of a question Section 20.1 explicitly left open, not a competing alternative. Section 20.1 simply was never edited to reflect it once resolved.

**Canonical Definition**
Adopt Section 23.13's three-column structure and formally update Section 20.1 to match it, removing Section 20.1's single-column placeholder entirely.

**Architectural Impact**
Minor. Introduces no new pattern — this is the same polymorphic type+id discriminator already used elsewhere in Phase 4 (`document_link`, `approval_instance`'s source reference, and CR-003's `dispatch_log`), applied consistently to this table.

**Database Impact**
`voucher` gains two columns beyond the original single `payee_id`: `payee_type VARCHAR(20) NOT NULL CHECK IN ('vendor','customer','other')` and `payee_name VARCHAR(200)` (nullable, populated only when `payee_type = 'other'`), plus a CHECK constraint ensuring exactly one of (`payee_id` matching type) or (`payee_name`, when type is 'other') is populated.

**API Impact**
API Design Section 21 (Module 17) does not yet define explicit payee-type handling for voucher creation. This CR requires that operation's request shape to include `payee_type` alongside `payee_id`/`payee_name` — a documentation clarification of an operation that was always going to need this, not a change to any already-specified behavior.

**UI Impact**
UI/UX Design Section 20.7 (Voucher Entry form) currently lists "Payee" as a single selector field. This CR requires it become a type-aware selector — choose Vendor, Customer, or "Other" with a free-text name — mirroring the same UX pattern already used elsewhere in this module.

**Backward Compatibility**
Not applicable — no implementation exists yet.

**Final Approved Definition** *(pending your approval)*
`voucher` payee representation: `payee_type VARCHAR(20) NOT NULL CHECK IN ('vendor','customer','other')`, `payee_id UUID NULL`, `payee_name VARCHAR(200) NULL`, with a CHECK constraint enforcing exactly one of (`payee_id` matching `payee_type`) or (`payee_name`, when `payee_type = 'other'`) is populated — Section 23.13's design, now formally adopted into Section 20.1, replacing its original single-column definition.

---

## CR-003 — `dispatch_log.recipient_id` Inconsistency

**Problem Summary**
Section 15.2 conflicts with Section 23.10 — the identical pattern as CR-002, in a different module: the table's own defining section was never updated after a later section resolved its open question.

**Affected Sections**
- Phase 4 Database Architecture, Section 15.2 (Module 12's own entity definition)
- Phase 4 Database Architecture, Section 23.10 (Cross-Cutting Platform Foundation's later resolution)
- Enterprise ER Diagram, Section 3.12

**Existing Definitions**
- *Section 15.2, as written:* `recipient_id UUID (forward reference — could be Security/RBAC user or an external customer)` — a single, unresolved column.
- *Section 23.10, as written:* `dispatch_log.recipient_type VARCHAR(20) NOT NULL CHECK IN ('app_user','customer')` alongside the existing `recipient_id` — a two-column resolution.

**Comparison and Determination of Authoritative Design**
Same reasoning as CR-002: Section 15.2 correctly flagged an open question ("could be... or...") before the Cross-Cutting Platform Foundation existed to answer it; Section 23.10 is the deliberate, later resolution of that exact question, identifying the two genuine recipient types (internal staff vs. external customer) a single column can't express. **Section 23.10 is the authoritative design.**

**Canonical Definition**
Adopt Section 23.10's two-column structure and formally update Section 15.2 to match it: `recipient_type VARCHAR(20) NOT NULL CHECK IN ('app_user','customer')` alongside `recipient_id UUID NOT NULL`.

**Architectural Impact**
Minor. Same polymorphic discriminator pattern as CR-002, already established elsewhere in Phase 4 — applied consistently here.

**Database Impact**
`dispatch_log` gains one column beyond the original single `recipient_id`: `recipient_type VARCHAR(20) NOT NULL CHECK IN ('app_user','customer')`.

**API Impact**
API Design Section 16 (Module 12) — dispatch history read operations should reflect the two possible recipient types when returning results, consistent with how the Notification Engine's internal "Raise Event" mechanism already routes to either recipient type. A documentation clarification, not a behavior change.

**UI Impact**
Minimal. `dispatch_log` is primarily an internal audit record (Notification Engine's own read-only view). Where a recipient is displayed, resolution follows `recipient_type` — no new screen or field beyond what's already implied.

**Backward Compatibility**
Not applicable — no implementation exists yet.

**Final Approved Definition** *(pending your approval)*
`dispatch_log` recipient representation: `recipient_type VARCHAR(20) NOT NULL CHECK IN ('app_user','customer')`, `recipient_id UUID NOT NULL` — Section 23.10's design, now formally adopted into Section 15.2, replacing its original single-column definition.

---

## CR-004 — One-to-One Relationship Enforcement (`notification_event_type_definition` ↔ `tenant_channel_config`)

**Problem Summary**
The relationship between `notification_event_type_definition` and `tenant_channel_config` is documented (Section 15.3) as one-to-one, but the schema (Section 15.2) lacks the `UNIQUE` constraint required to actually enforce it — as literally specified, the database would permit multiple `tenant_channel_config` rows per event type.

**Affected Sections**
- Phase 4 Database Architecture, Section 15.2 (entity definition, missing constraint)
- Phase 4 Database Architecture, Section 15.3 (cardinality statement)

**Existing Definitions**
- *Section 15.3, as written:* `notification_event_type_definition (1) → (1) tenant_channel_config` (per tenant, per event type).
- *Section 15.2, as written:* `tenant_channel_config` defines `event_type_id UUID NOT NULL FK→notification_event_type_definition(id)` with no accompanying `UNIQUE` constraint on that column.

**Option A vs. Option B**

- **Option A — the relationship is truly one-to-one and requires a `UNIQUE` constraint.** A tenant configures each event type's channels exactly once; a second configuration row for the same event type would be a data-integrity error (which channel setting should win?), not a legitimate second state. BR-NOT-001/002's own framing (a single, authoritative channel configuration per event type) supports this reading directly.
- **Option B — the relationship should actually be one-to-many.** Considered and rejected: nothing in BRS, SRS, or Phase 4's own business-rule text describes a scenario where a tenant would need *multiple* configurations for the same event type (e.g., no per-branch or per-role channel override is specified anywhere for notifications). Loosening the cardinality would be inventing a capability the frozen requirements never asked for — the opposite of a documentation consistency correction.

**Canonical Definition: Option A.** The relationship is genuinely one-to-one; the stated cardinality (Section 15.3) was correct, and the missing constraint (Section 15.2) is the actual gap to close.

**Architectural Impact**
None. This restores an already-intended guarantee — it changes no relationship's meaning, only makes the schema actually enforce what Section 15.3 already claims.

**Database Impact**
One additional `UNIQUE (event_type_id)` constraint added to `tenant_channel_config` in Section 15.2. No new columns, no data migration concern (no implementation exists yet).

**API Impact**
None. API Design Section 16.4 (Request Validation Rules) already assumes single-configuration-per-event-type behavior — this CR makes the database guarantee what the API layer already relies on, closing a latent gap rather than changing any documented behavior.

**UI Impact**
None. UI/UX Design Section 15 (Notification Settings screen) already presents one row per event type, consistent with the intended 1:1 design — no visible effect.

**Backward Compatibility**
Not applicable — no implementation exists yet.

**Final Approved Definition** *(pending your approval)*
`tenant_channel_config` gains `UNIQUE (event_type_id)` in Phase 4 Section 15.2 — no other change. This makes the schema's enforced cardinality match Section 15.3's already-stated 1:1 relationship exactly.

---

## Final Validation

| Check | Result |
|---|---|
| Only these four CRs exist | **PASS** — exactly CR-001 through CR-004, no additions |
| No new entities were introduced | **PASS** — CR-001 renames an existing, already-defined entity; CR-002/CR-003 add columns to existing entities per resolutions Phase 4 itself already proposed (Sections 23.13/23.10); CR-004 adds a constraint, not an entity |
| No business requirements changed | **PASS** — no BRS or SRS content is touched by any of the four CRs |
| No module behaviour changed | **PASS** — every "Architectural Impact" above is None or Minor-and-pattern-consistent; nothing a user or another module would observe as different behavior |
| No APIs changed except where documentation alignment requires clarification | **PASS** — CR-002 and CR-003's API impacts are documentation clarifications of operations that were always going to need this shape, not new or altered behavior; CR-001 and CR-004 have no API impact beyond a resource-name update (CR-001) |
| No UI behaviour changed | **PASS** — CR-001, CR-003, and CR-004 have no UI impact; CR-002's UI impact is a field becoming type-aware to support a payee structure the UI's own module was always going to need, not a new capability |
| No architectural redesign occurred | **PASS** — every canonical definition above either (a) formally adopts a resolution Phase 4 had already proposed in a later section but never back-ported, or (b) fixes a naming ambiguity / missing constraint without altering any table's intended structure |

**All checks pass.**

> **"Phase 4 Documentation Consistency Corrections Complete."**

---

**STOP.** No implementation code generated. Milestone M0 not begun. Awaiting your approval of these four CRs before Phase 4 Sections 10.1, 10.2, 10.4, 15.2, and 20.1 are updated to reflect them.
