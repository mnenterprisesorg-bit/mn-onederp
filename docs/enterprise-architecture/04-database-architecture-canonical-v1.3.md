# MN OneERP — Phase 4: Database Architecture (Canonical Edition v1.3)

**Document Status:** APPROVED — FROZEN — CANONICAL EDITION v1.3
**Supersedes:** Phase 4 – Database Architecture (Canonical Edition v1.2), which itself superseded v1.1, which superseded Frozen v1.0. All prior editions remain archived unchanged for historical reference.
**Version History:** v1.0 (original freeze) → v1.1 applied CR-001–004 (Sections 10.1, 10.2, 10.4, 15.2, 20.1) → v1.2 applied CR-005–007 (Sections 23.3, 23.4) → v1.3 applies CR-008 (Section 23.6 only) — the RC-1-remediation Change Request implementing BRS SEC-002 (password policy + failed-login lockout), plus a housekeeping correction retroactively documenting `credential_secret` (implemented in code at M1B but never previously formalized in this document's own column list). No entity, attribute, relationship, module, API, or business rule beyond CR-008's exact scope was added, removed, or altered.
**Phase:** 4 of 11 — Complete
**Methodology:** As approved (PostgreSQL-specific types; JSONB-default for dynamic attributes; Issue 1 resolved via shared supertype table; Issue 2 resolved via split concerns — asset UUID for scan identity, per-tenant serial number uniqueness)
**Source of Truth:** Phase 2 BRS + Phase 3 SRS (both Frozen) — every table below traces to a specific SRS "Database Entity References" line item and, through it, back to BRS.

## Formal Phase 4 Declaration

> **Phase 4 (Database Architecture) is COMPLETE.**
> **Phase 4 is APPROVED.**
> **Phase 4 is FROZEN.**

Final Architecture Status: 93 logical entities · zero duplicate entities · zero unresolved dependencies · zero Critical issues · zero High issues. No further architectural modifications without a formally approved Change Request.

## Canonical Edition v1.1 Declaration (Historical — Superseded by v1.2 Below)

> **Phase 4 – Database Architecture (Canonical Edition v1.1) is ESTABLISHED.**

Four approved Documentation Consistency Change Requests (CR-001 through CR-004) are applied below, touching only Sections 10.1, 10.2, 10.4, 15.2, and 20.1: `credit_note`/`debit_note` unified under the single canonical name `credit_debit_note` (CR-001); `voucher.payee_id` replaced with the `payee_type`/`payee_id`/`payee_name` structure (CR-002); `dispatch_log.recipient_id` gains its `recipient_type` discriminator (CR-003); `tenant_channel_config` gains its `UNIQUE (event_type_id)` constraint (CR-004). Entity count remains 93 (CR-001 renames an existing entity; it does not add one). No other section, entity, relationship, module, API, business rule, or implementation detail was touched.

## Canonical Edition v1.2 Declaration (Historical — Superseded by v1.3 Below)

> **Phase 4 – Database Architecture (Canonical Edition v1.2) is ESTABLISHED.**

Three further approved Documentation Consistency Change Requests (CR-005 through CR-007), surfaced during Milestone M1A implementation, are applied below, touching only Sections 23.3 and 23.4: `role.name` gains its explicit `Unique: lower(name) where is_deleted=false` constraint (CR-005); `permission` gains its explicit column list — `id UUID PK, name VARCHAR(100) NOT NULL, Tier 1` — matching `role`'s own shape, no new business attributes introduced (CR-006); `role_permission` gains its explicit `id UUID PK` (per the platform-wide convention already stated in Phase 4 Methodology Section 1.2, not a new decision) and its `Unique: (role_id, permission_id) where is_deleted=false` constraint (CR-007). Entity count remains 93 — all three CRs clarify existing entities, none add or remove one. No other section, entity, relationship, module, API, business rule, or implementation detail was touched.

## Canonical Edition v1.3 Declaration

> **Phase 4 – Database Architecture (Canonical Edition v1.3) is ESTABLISHED.**

CR-008 (RC-1 Foundation Readiness Review remediation) is applied below, touching only Section 23.6 (`auth_credential`): adds `failed_login_count INTEGER NOT NULL DEFAULT 0` and `locked_until TIMESTAMPTZ NULL`, implementing BRS SEC-002's "failed-login lockout after a configurable threshold" — the one HIGH-severity gap RC-1 found against an explicit frozen security requirement. Alongside CR-008's own addition, this edition also retroactively documents `credential_secret VARCHAR(255) NULL`, implemented in code at Milestone M1B under a DECISION comment but never previously formalized in this document's own column list — a housekeeping correction, not a new decision (the column already existed in the running implementation; only this document was out of sync with it). Entity count remains 93 — no entity added or removed. No other section, entity, relationship, module, API, or business rule was touched.

---

## 0. Methodology Refinement (Approved)

Section 1.2 of the approved methodology said every table gets the full 7-column standard set (`created_by/at`, `updated_by/at`, `is_deleted`, `deleted_by/at`). Building `asset_history_event` (an append-only audit log — SRS Module 2 is explicit that history is "never edited, only appended") showed one legitimate exception, now approved as an enterprise requirement: **append-only tables get only `created_by`/`created_at`** — `updated_*`/`is_deleted`/`deleted_*` are meaningless on a row that is never updated or deleted by design. This applies to `asset_history_event` here, and will apply to any other append-only log table in later modules (e.g., approval decision logs, payment audit logs).

---

## 1. Platform Scope (shared database, not per-tenant)

One table lives outside any tenant's own database — the registry Super Admin uses to track all client companies.

### 1.1 `tenant_company`

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | gen_random_uuid() | Primary key |
| name | VARCHAR(200) | No | — | |
| deployment_mode | VARCHAR(20) | No | — | CHECK IN ('saas','on_premise') |
| status | VARCHAR(30) | No | 'trial' | CHECK IN ('trial','active','grace_period','suspended','deactivated') |
| db_connection_ref | VARCHAR(255) | No | — | Opaque reference resolved by the Tenant Provisioning Service (Phase 8/11 mechanism) |
| created_by / created_at / updated_by / updated_at / is_deleted / deleted_by / deleted_at | standard | — | — | Full set (this table is edited over time, not append-only) |

**Unique:** `(lower(name))` where `is_deleted = false`.
**Traceability:** SRS-FR-ORG-001 → BRS FR-ORG-001, BRS Section 2 (tenancy model).

*(This table relates to, but is distinct from, Module 18's `PlatformSubscription` — that table will reference `tenant_company.id` when Module 18's schema is designed.)*

---

## 2. Module 1 — Organization / Company Management (Tenant Scope)

Everything below lives inside each tenant's own isolated database — one full copy per tenant, per BRS's DB-per-tenant model. No `tenant_id` column appears anywhere in this section (Section 1.1 of the approved methodology).

### 2.1 `location` (supertype — Issue 1 resolution)

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | gen_random_uuid() | Primary key |
| location_type | VARCHAR(20) | No | — | CHECK IN ('site','building','floor','room','rack') |
| created_at | TIMESTAMPTZ | No | now() | |

No other columns — this table exists purely to give Site/Building/Floor/Room/Rack a shared ID space, so `asset.location_id` (Section 3) can be one real, enforced foreign key regardless of which level it points to. Full audit trail lives on the specific subtype table below.

### 2.2 `branch`

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | gen_random_uuid() | Primary key |
| name | VARCHAR(150) | No | — | |
| address | TEXT | Yes | — | |
| status | VARCHAR(20) | No | 'active' | CHECK IN ('active','inactive') — the business-meaningful deactivation state (BR-ORG-005), distinct from the generic `is_deleted` flag |
| standard columns | — | — | — | Full set |

**Unique:** `(lower(name))` where `is_deleted = false`.
**Traceability:** SRS-FR-ORG-002 → BRS FR-ORG-002, BR-ORG-005.

### 2.3 `customer`

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | gen_random_uuid() | Primary key |
| branch_id | UUID | No | — | FK → branch(id) |
| name | VARCHAR(200) | No | — | |
| billing_address | TEXT | Yes | — | |
| standard columns | — | — | — | Full set |

**Index:** `branch_id`.
**Traceability:** SRS-FR-ORG-003 → BRS FR-ORG-003.

### 2.4 `site_type_definition`

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | gen_random_uuid() | Primary key |
| name | VARCHAR(50) | No | — | |
| standard columns | — | — | — | Full set |

**Unique:** `(lower(name))` where `is_deleted = false`.
**Traceability:** SRS Module 1, Section 2.7 Field Specifications (Site Type field).

### 2.5 `site` (subtype of `location`)

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | — | Primary key, **also** FK → location(id) (shared-PK pattern) |
| customer_id | UUID | No | — | FK → customer(id) |
| name | VARCHAR(150) | No | — | |
| address | VARCHAR(500) | Yes | — | |
| geo_lat | NUMERIC(9,6) | Yes | — | CHECK BETWEEN -90 AND 90 |
| geo_long | NUMERIC(9,6) | Yes | — | CHECK BETWEEN -180 AND 180 |
| site_type_id | UUID | Yes | — | FK → site_type_definition(id) |
| custom_attributes | JSONB | No | '{}' | Dynamic fields (Section 6) |
| standard columns | — | — | — | Full set |

**Unique:** `(customer_id, lower(name))` where `is_deleted = false`.
**Indexes:** `customer_id`, `site_type_id`; GIN on `custom_attributes` only if a site-level custom attribute is marked filterable (Section 6).
**Traceability:** SRS-FR-ORG-003/004/008 → BRS FR-ORG-003/004, BR-ORG-001.

### 2.6 `building` (subtype of `location`)

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | — | PK, also FK → location(id) |
| site_id | UUID | No | — | FK → site(id) |
| name | VARCHAR(150) | No | — | |
| custom_attributes | JSONB | No | '{}' | |
| standard columns | — | — | — | Full set |

**Unique:** `(site_id, lower(name))` where `is_deleted = false`. **Index:** `site_id`.
**Traceability:** SRS-FR-ORG-004 → BRS FR-ORG-004.

### 2.7 `floor` (subtype of `location`)

Same shape as `building`, with `building_id UUID NOT NULL REFERENCES building(id)` in place of `site_id`. **Unique:** `(building_id, lower(name))` where `is_deleted = false`. **Index:** `building_id`.

### 2.8 `room` (subtype of `location`)

Same shape, with `floor_id UUID NOT NULL REFERENCES floor(id)`. **Unique:** `(floor_id, lower(name))` where `is_deleted = false`. **Index:** `floor_id`.

### 2.9 `rack` (subtype of `location`)

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | — | PK, also FK → location(id) |
| room_id | UUID | No | — | FK → room(id) |
| name | VARCHAR(150) | No | — | |
| u_height | SMALLINT | No | — | CHECK (u_height > 0) |
| custom_attributes | JSONB | No | '{}' | |
| standard columns | — | — | — | Full set |

**Unique:** `(room_id, lower(name))` where `is_deleted = false`. **Index:** `room_id`.
**Traceability (2.6–2.9):** SRS-FR-ORG-004 → BRS FR-ORG-004.

### 2.10 `custom_attribute_definition`

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | gen_random_uuid() | Primary key |
| level_type | VARCHAR(20) | No | — | CHECK IN ('site','building','floor','room','rack') |
| attribute_name | VARCHAR(50) | No | — | |
| data_type | VARCHAR(20) | No | — | CHECK IN ('text','number','date','dropdown') |
| required | BOOLEAN | No | false | |
| is_filterable | BOOLEAN | No | false | Operationalizes the approved JSONB-default rule: when true, the relevant JSONB path gets a GIN index; when false, no index is added |
| standard columns | — | — | — | Full set |

**Unique:** `(level_type, lower(attribute_name))` where `is_deleted = false`.
**Traceability:** SRS-FR-ORG-004 → BRS FR-ORG-004.

### 2.11 Relationships & Cardinality (Module 1)
`branch (1) → (N) customer → (N) site → (N) building → (N) floor → (N) room → (N) rack`. Every `site`/`building`/`floor`/`room`/`rack` row also has a matching `location` row sharing its ID (1:1, enforced by the shared primary key). `custom_attribute_definition` is referenced conceptually by `level_type`, not a literal FK (it defines the *schema* for the JSONB column, not a row-level relationship).

### 2.12 Dynamic Attribute Handling (Module 1)
Per the approved default: `custom_attributes JSONB` on site/building/floor/room/rack. When `custom_attribute_definition.is_filterable = true` for a given attribute, a GIN index is added on that JSONB column (e.g., `CREATE INDEX ON site USING GIN (custom_attributes)`), which supports equality/containment filtering — sufficient for BRS FR-ORG-006's "combined filter" search requirement. If a future need arises for range queries or sorting on a specific custom numeric attribute (which GIN-indexed JSONB doesn't serve well), that specific attribute can be promoted to a dedicated column via a migration — an escape hatch, not a default.

### 2.13 Traceability Matrix (Module 1)

| Table | SRS Reference | BRS Reference |
|---|---|---|
| location | (new — Issue 1 resolution) | — |
| branch | SRS-FR-ORG-002 | FR-ORG-002, BR-ORG-005 |
| customer | SRS-FR-ORG-003 | FR-ORG-003 |
| site_type_definition | SRS Module 1 Field Spec | FR-ORG-004 |
| site | SRS-FR-ORG-003/004/008 | FR-ORG-003/004, BR-ORG-001 |
| building / floor / room | SRS-FR-ORG-004 | FR-ORG-004 |
| rack | SRS-FR-ORG-004 | FR-ORG-004 |
| custom_attribute_definition | SRS-FR-ORG-004 | FR-ORG-004 |

---

## 3. Module 2 — Asset & Infrastructure Management (Tenant Scope)

### 3.1 `asset_domain_definition`

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | gen_random_uuid() | Primary key |
| name | VARCHAR(50) | No | — | e.g., "CCTV," "UPS," seeded with the 17 BRS defaults, Company-extendable |
| standard columns | — | — | — | Full set |

**Unique:** `(lower(name))` where `is_deleted = false`.
**Traceability:** SRS-FR-AST-001 → BRS FR-AST-001/002.

### 3.2 `asset_domain_schema`

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | gen_random_uuid() | Primary key |
| domain_id | UUID | No | — | FK → asset_domain_definition(id) |
| attribute_name | VARCHAR(50) | No | — | |
| data_type | VARCHAR(20) | No | — | CHECK IN ('text','number','date','dropdown') |
| is_filterable | BOOLEAN | No | false | Same mechanism as Module 1's custom_attribute_definition |
| standard columns | — | — | — | Full set |

**Unique:** `(domain_id, lower(attribute_name))` where `is_deleted = false`. **Index:** `domain_id`.
**Traceability:** SRS-FR-AST-001 → BRS FR-AST-001/002.

### 3.3 `asset`

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | gen_random_uuid() | Primary key. **This same UUID is the platform-wide scan identifier** (Issue 2 resolution) — no separate column needed. **Immutable for the lifetime of the record**: once assigned at creation, no operation — including reclassification, transfer, or any lifecycle transition — may change this value. (Enforcement mechanism — e.g., a defensive `BEFORE UPDATE` trigger rejecting any change to this column — is a Phase 8 implementation detail; this document establishes the invariant itself.) |
| domain_id | UUID | No | — | FK → asset_domain_definition(id) |
| location_id | UUID | No | — | FK → location(id) — resolves to whichever of site/building/floor/room/rack it points to (Issue 1 resolution) |
| name | VARCHAR(150) | No | — | Asset name/tag |
| brand | VARCHAR(100) | Yes | — | |
| model | VARCHAR(100) | Yes | — | |
| serial_number | VARCHAR(150) | Yes | — | Manufacturer's serial. **Unique per-tenant only** (Issue 2 resolution) — not platform-wide |
| lifecycle_status | VARCHAR(20) | No | 'purchase' | CHECK IN ('purchase','installation','service','maintenance','transfer','buy_back','scrap') |
| purchase_record_id | UUID | Yes | — | Forward reference — FK constraint added when Module 6 (Purchase) schema is designed |
| amc_contract_id | UUID | Yes | — | Forward reference — FK constraint added when Module 9 (AMC) schema is designed |
| custom_attributes | JSONB | No | '{}' | Domain-specific dynamic fields |
| standard columns | — | — | — | Full set |

**Unique:** `(lower(serial_number))` where `is_deleted = false AND serial_number IS NOT NULL` — enforced within this tenant's database only.
**Indexes:** `domain_id`, `location_id`, `lifecycle_status`; GIN on `custom_attributes` only if a domain attribute is marked filterable.
**Check:** `lifecycle_status` enum (state machine itself is enforced at the application layer per SRS Module 2 Section 3.11's allowed-transition table — a CHECK constraint can validate the *value* is one of the seven statuses, but validating that a *transition* between two specific statuses is legal requires the application-level check already specified in SRS, since SQL CHECK constraints can't see the row's previous value).
**Traceability:** SRS-FR-AST-001 through 007 → BRS FR-AST-001 through 009, BR-AST-001/003/004.

### 3.4 `asset_history_event` (append-only — see Section 0's methodology refinement)

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | gen_random_uuid() | Primary key |
| asset_id | UUID | No | — | FK → asset(id) |
| from_status | VARCHAR(20) | Yes | — | CHECK IN (same 7 values) — null only for the asset's very first history event |
| to_status | VARCHAR(20) | No | — | CHECK IN (same 7 values) |
| reason | TEXT | No | — | Min-length validated at the application layer per SRS |
| actor_id | UUID | No | — | Forward reference — FK constraint added when the Security/RBAC user table is designed |
| effective_date | DATE | Yes | — | |
| created_at | TIMESTAMPTZ | No | now() | Append-only: no created_by-only-one-actor-column ambiguity — actor_id above already captures who; no updated_*/is_deleted/deleted_* columns (Section 0) |

**Index:** `asset_id`, `created_at`.
**Traceability:** SRS-FR-AST-002 → BRS FR-AST-003, BR-AST-002.

### 3.5 `asset_document_link`

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| id | UUID | No | gen_random_uuid() | Primary key |
| asset_id | UUID | No | — | FK → asset(id) |
| document_id | UUID | No | — | Forward reference — FK constraint added when Module 13 (Document Management) schema is designed |
| created_by / created_at / is_deleted / deleted_by / deleted_at | standard (reduced) | — | — | No `updated_*` — a link either exists or is soft-deleted (unlinked); it has no meaningful "edit" |

**Unique:** `(asset_id, document_id)` where `is_deleted = false`. **Indexes:** `asset_id`, `document_id`.
**Traceability:** SRS Module 2 references Document Management → BRS FR-AST-008.

### 3.6 Relationships & Cardinality (Module 2)
`asset_domain_definition (1) → (N) asset_domain_schema`. `asset_domain_definition (1) → (N) asset`. `location (1) → (1) asset`... actually `location (1) → (N) asset` (many assets can share one location, e.g., many devices in one Rack). `asset (1) → (N) asset_history_event` (append-only). `asset (1) → (N) asset_document_link (N) → document` (many-to-many between Asset and Document, once Module 13 exists).

### 3.7 Dynamic Attribute Handling (Module 2)
Identical mechanism to Module 1 (Section 2.12): JSONB by default, GIN-indexed when `asset_domain_schema.is_filterable = true`, with the same escape hatch for genuinely heavy analytical needs on a specific attribute.

### 3.8 Traceability Matrix (Module 2)

| Table | SRS Reference | BRS Reference |
|---|---|---|
| asset_domain_definition | SRS-FR-AST-001 | FR-AST-001/002 |
| asset_domain_schema | SRS-FR-AST-001 | FR-AST-001/002 |
| asset | SRS-FR-AST-001–007 | FR-AST-001–009, BR-AST-001/003/004 |
| asset_history_event | SRS-FR-AST-002 | FR-AST-003, BR-AST-002 |
| asset_document_link | SRS Module 2 | FR-AST-008 |

---

## 4. Database Dependency Register

Maintained throughout Phase 4; reviewed before Database Design is declared complete. **Final state below — every entry Verified following Section 23's Cross-Cutting Platform Foundation.**

| Source Table | Referenced Table | Resolving Module/Section | Relationship Type | Foreign Key | Resolution | Current Status |
|---|---|---|---|---|---|---|
| asset | purchase_order | Module 6 — Purchase & Vendor Management (Section 9) | Many-to-One | `asset.purchase_record_id → purchase_order(id)` | Module 6 designed | **Verified** |
| asset, service_ticket | amc_contract | Module 9 — AMC Management (Section 12) | Many-to-One (each) | `amc_contract_id → amc_contract(id)` | Module 9 designed | **Verified** |
| asset_document_link, floor_layout | document | Module 13 — Document Management (Section 16) | Many-to-One (each) | `document_id`/`image_document_id → document(id)` | Module 13 designed | **Verified** |
| tenant_refund_record | approval_instance | Module 15 — Approval Workflow Engine (Section 18) | Many-to-One | `approval_instance_id → approval_instance(id)` | Module 15 designed (same batch, no Register entry ever needed) | **Verified** |
| asset_history_event, purchase_requisition, service_ticket, ticket_history_event, ticket_approval_record, follow_up_task, approval_decision, delegation_record, report_execution_log | app_user | Cross-Cutting Platform Foundation (Section 23.2, 23.9) | Many-to-One (each) | `actor_id`/`requested_by`/`assigned_engineer_id`/`owner_id`/`original_approver_id`/`delegate_id` → app_user(id) | Cross-cutting foundation designed | **Verified** |
| dispatch_log | app_user *or* customer | Cross-Cutting Platform Foundation (Section 23.10) | Many-to-One, polymorphic | `recipient_id → app_user(id) or customer(id)`, discriminated by `recipient_type` | Resolved with a type discriminator (two legitimate target types, not one) | **Verified** |
| voucher | vendor, customer, *or* free-text payee | Cross-Cutting Platform Foundation (Section 23.13) | Many-to-One, polymorphic | `payee_id → vendor(id) or customer(id)`, or `payee_name` when type='other' | Ambiguity resolved — three genuine cases identified | **Verified** |

**0 Pending. 0 unresolved. Every dependency identified during this phase's construction is now either a real, enforced foreign key or an explicitly documented, intentional polymorphic/discriminated reference.**

**Status definitions:** *Pending* — referenced table doesn't exist yet, no constraint possible. *Implemented* — referenced table now exists, FK constraint added to the source table. *Verified* — FK constraint confirmed present and enforcing correctly (part of the Section 3.3 cross-module referential audit from the approved methodology).

**Table names marked "TBD"** are placeholders — the actual table name gets fixed when that module's own calibration is designed, at which point this register's "Referenced Future Table" column is updated to the real name as part of moving that row from Pending to Implemented.

---

## 5. Extending the Section 0 Refinement: Three Column-Set Tiers

Building the remaining modules surfaced a natural generalization of Section 0's append-only exception. Rather than a binary "full set vs. append-only," three tiers cover every table encountered:

- **Tier 1 (mutable business entities)** — the full 7-column set. Most tables: `asset`, `branch`, `customer`, `site`, `vendor`, `quotation`, etc.
- **Tier 2 (immutable content, rare-delete)** — `created_by`, `created_at`, `is_deleted`, `deleted_by`, `deleted_at`. No `updated_*`, because the row's business content is never edited once created (only corrected via a separate linked record, e.g., a Credit Note) — but a genuine data-entry mistake may still warrant an administrative soft-delete. Applies to `invoice`, `credit_note`/`debit_note`, `journal_entry`.
- **Tier 3 (append-only ledger)** — `created_by`, `created_at` only. Nothing is ever updated *or* deleted on these rows; correction happens via a new, separate entry (a reversing entry, a new history event), never a change to the existing one. Applies to `asset_history_event`, `stock_movement`, `ticket_history_event`, `approval_decision`, `dispatch_log`, `access_log`, `document_version`, `ai_request_log`, `report_execution_log`.

This is the same principle from Section 0, made explicit as a reusable rule rather than a one-off exception — applied consistently across all remaining modules below.

---

## 6. Module 3 — Digital Infrastructure Mapping (Tenant Scope)

*(BRS Section 4.3, SRS Module 3)*

### 6.1 Entities

**rack_mapping** — id UUID PK, rack_id UUID NOT NULL FK→rack(id), asset_id UUID NOT NULL FK→asset(id), u_range INT4RANGE NOT NULL, Tier 1.
- **Constraint (data-layer, PostgreSQL-specific):** `EXCLUDE USING gist (rack_id WITH =, u_range WITH &&)` — a native exclusion constraint that rejects any overlapping U-position range within the same rack at the database level, directly enforcing SRS-FR-MAP-001's "reject overlapping range" requirement without an application-side check.
- **Index:** asset_id.

**port_mapping** — id UUID PK, asset_id UUID NOT NULL FK→asset(id), port_number VARCHAR(20) NOT NULL, status VARCHAR(20) NOT NULL DEFAULT 'free' CHECK IN ('in_use','free','reserved'), Tier 1.
- **Unique:** (asset_id, port_number) — a device's port number is unique to that device.

**cable_fiber_mapping** — id UUID PK, source_port_mapping_id UUID NOT NULL FK→port_mapping(id), destination_port_mapping_id UUID NOT NULL FK→port_mapping(id), mapping_type VARCHAR(20) NOT NULL DEFAULT 'cable' CHECK IN ('cable','fiber','direct'), vlan_id UUID FK→vlan_definition(id), Tier 1.
- **Indexes:** source_port_mapping_id, destination_port_mapping_id, vlan_id.

**vlan_definition** — id UUID PK, vlan_number INTEGER NOT NULL CHECK (vlan_number BETWEEN 1 AND 4094), name VARCHAR(100), Tier 1.
- **Unique:** vlan_number where is_deleted=false.

**subnet_definition** — id UUID PK, cidr CIDR NOT NULL, name VARCHAR(100), Tier 1.

**ip_allocation** — id UUID PK, subnet_id UUID NOT NULL FK→subnet_definition(id), ip_address INET NOT NULL, asset_id UUID FK→asset(id) (nullable — a reserved-but-unassigned IP), Tier 1.
- **Unique:** (subnet_id, ip_address) where is_deleted=false — this single constraint directly implements SRS-LOGIC-MAP-001's live conflict check: only one *active* allocation of a given IP within a subnet can exist, enforced by Postgres itself, not application logic.

**floor_layout** — id UUID PK, site_id UUID NOT NULL FK→site(id), image_document_id UUID (forward reference → Module 13), Tier 1.

**floor_layout_pin** — id UUID PK, floor_layout_id UUID NOT NULL FK→floor_layout(id), asset_id UUID NOT NULL FK→asset(id), x_coordinate NUMERIC(6,2) NOT NULL, y_coordinate NUMERIC(6,2) NOT NULL, Tier 1.
- **Unique:** (floor_layout_id, asset_id) — one pin per asset per layout.

### 6.2 Relationships & Cardinality
`rack (1) → (N) rack_mapping`. `asset (1) → (N) port_mapping`. `port_mapping (1) → (N) cable_fiber_mapping` (as either source or destination). `subnet_definition (1) → (N) ip_allocation`. `site (1) → (N) floor_layout (1) → (N) floor_layout_pin`.

### 6.3 Dynamic Attribute Handling
Not applicable — this module has no Company-configurable custom fields; every attribute above is a fixed, BRS-specified field.

### 6.4 New Forward Reference
`floor_layout.image_document_id` → Module 13 (Document Management), added to the Database Dependency Register (Section 4).

### 6.5 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| rack_mapping, port_mapping | SRS-FR-MAP-001/002 | FR-MAP-001/002, BR-MAP-002 |
| cable_fiber_mapping | SRS-FR-MAP-003/004 | FR-MAP-003/004, BR-MAP-003 |
| vlan_definition | SRS-FR-MAP-005 | FR-MAP-005 |
| subnet_definition, ip_allocation | SRS-FR-MAP-006 | FR-MAP-006, BR-MAP-001 |
| floor_layout, floor_layout_pin | SRS-FR-MAP-007/008/009 | FR-MAP-007/008/009 |

---

## 7. Module 4 — Asset Relationship Management (Tenant Scope)

*(BRS Section 4.4, SRS Module 4)*

### 7.1 Entities

**relationship_type_definition** — id UUID PK, name VARCHAR(50) NOT NULL, directionality VARCHAR(20) NOT NULL CHECK IN ('directional','bidirectional'), is_transitive_sensitive BOOLEAN NOT NULL DEFAULT false, Tier 1.
- **Unique:** lower(name) where is_deleted=false.
- `is_transitive_sensitive` operationalizes SRS-LOGIC-REL-001 — only types flagged true (e.g., "Powers") get the circularity check at the application layer.

**asset_relationship** — id UUID PK, source_asset_id UUID NOT NULL FK→asset(id), target_asset_id UUID NOT NULL FK→asset(id), relationship_type_id UUID NOT NULL FK→relationship_type_definition(id), notes TEXT, Tier 1.
- **Unique:** (source_asset_id, target_asset_id, relationship_type_id) where is_deleted=false.
- **Check:** source_asset_id <> target_asset_id.
- **Indexes:** source_asset_id, target_asset_id, relationship_type_id.

### 7.2 Relationships & Cardinality
`asset (1) → (N) asset_relationship (N) → (1) asset` (self-referential many-to-many via the join table).

### 7.3 Dynamic Attribute Handling
Not applicable.

### 7.4 Application-Level Enforcement Note
The circularity check itself (walking the chain from proposed target back to proposed source) is inherently a recursive graph traversal — not expressible as a CHECK constraint or exclusion constraint. This stays application-enforced, the same category of exception noted for Module 2's lifecycle state-machine validation (Section 1.5 of the methodology already anticipates this).

### 7.5 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| relationship_type_definition | SRS-FR-REL-001 | FR-REL-001, BR-REL-001/003 |
| asset_relationship | SRS-FR-REL-001–004 | FR-REL-001–004, BR-REL-002/004 |

---

## 8. Module 5 — Inventory Management (Tenant Scope)

*(BRS Section 4.5, SRS Module 5)*

### 8.1 Entities

**item** — id UUID PK, name VARCHAR(150) NOT NULL, category VARCHAR(100), reorder_level NUMERIC(12,2), valuation_method VARCHAR(20) NOT NULL DEFAULT 'weighted_average' CHECK IN ('weighted_average'), Tier 1.
- **Unique:** lower(name) where is_deleted=false.

**batch_serial** — id UUID PK, item_id UUID NOT NULL FK→item(id), identifier VARCHAR(150) NOT NULL, Tier 1.
- **Unique:** (item_id, lower(identifier)) where is_deleted=false.

**stock_movement** — id UUID PK, item_id UUID NOT NULL FK→item(id), branch_id UUID NOT NULL FK→branch(id), movement_type VARCHAR(20) NOT NULL CHECK IN ('in','out','adjustment_in','adjustment_out','transfer_out','transfer_in'), quantity NUMERIC(12,2) NOT NULL CHECK (quantity > 0), reason TEXT, batch_serial_id UUID FK→batch_serial(id), source_type VARCHAR(30), source_id UUID (polymorphic, app-enforced — the triggering GRN/Job/Sale/Transfer), **Tier 3** — this is an append-only ledger by its own SRS Technical Specification ("modeled as an append-only ledger... current quantity derived as a running total"), so it gets `created_by`/`created_at` only, not the full set.
- **Indexes:** item_id, branch_id, batch_serial_id.

### 8.2 Business Logic Enforcement Note
`available_qty` (SRS-LOGIC-INV-001) is a derived aggregate over `stock_movement`, not a stored column — computed at query time (`SUM(in) − SUM(out) − SUM(adjustment_out) + SUM(adjustment_in)`), consistent with the ledger design. Transfer atomicity (SRS-LOGIC-INV-002, BR-INV-002) is enforced by writing both legs of a transfer (`transfer_out` + `transfer_in`) inside a single database transaction — standard transactional atomicity, no special constraint needed beyond using one transaction.

### 8.3 Relationships & Cardinality
`item (1) → (N) batch_serial`. `item (1) → (N) stock_movement`. `branch (1) → (N) stock_movement`.

### 8.4 Dynamic Attribute Handling
Not applicable.

### 8.5 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| item | SRS-FR-INV-001/007 | FR-INV-001/007 |
| batch_serial | SRS-FR-INV-004 | FR-INV-004 |
| stock_movement | SRS-FR-INV-002/005/006 | FR-INV-002/005/006, BR-INV-001/002/003 |

---

## 9. Module 6 — Purchase & Vendor Management (Tenant Scope)

*(BRS Section 4.6, SRS Module 6)*

### 9.1 Entities

**vendor** — id UUID PK, name VARCHAR(200) NOT NULL, gst_details VARCHAR(50), category VARCHAR(100), rating NUMERIC(2,1) CHECK (rating BETWEEN 0 AND 5), Tier 1.
- **Unique:** lower(name) where is_deleted=false.

**purchase_requisition** — id UUID PK, branch_id UUID NOT NULL FK→branch(id), requested_by UUID (forward reference — Security/RBAC user table), status VARCHAR(30) NOT NULL DEFAULT 'pending_approval' CHECK IN ('pending_approval','approved','rejected','converted'), Tier 1.

**purchase_requisition_line** — id UUID PK, requisition_id UUID NOT NULL FK→purchase_requisition(id), item_id UUID NOT NULL FK→item(id) [Module 5], quantity NUMERIC(12,2) NOT NULL CHECK (quantity > 0), Tier 1.

**purchase_order** — id UUID PK, vendor_id UUID NOT NULL FK→vendor(id), requisition_id UUID FK→purchase_requisition(id), status VARCHAR(30) NOT NULL DEFAULT 'open' CHECK IN ('open','partially_received','fully_received','closed'), expected_delivery_date DATE, Tier 1.

**purchase_order_line** — id UUID PK, po_id UUID NOT NULL FK→purchase_order(id), item_id UUID NOT NULL FK→item(id), ordered_qty NUMERIC(12,2) NOT NULL CHECK (ordered_qty > 0), unit_price NUMERIC(12,2) NOT NULL CHECK (unit_price >= 0), Tier 1.
- Direct edit of this row is blocked once any GRN line references it (BR-PUR-001) — application-enforced, since "has a GRN been recorded against this line" requires checking a related table, the same category of exception as Module 2's lifecycle transitions.

**goods_receipt_note** — id UUID PK, po_id UUID NOT NULL FK→purchase_order(id), received_date DATE NOT NULL, Tier 1.

**grn_line** — id UUID PK, grn_id UUID NOT NULL FK→goods_receipt_note(id), po_line_id UUID NOT NULL FK→purchase_order_line(id), received_qty NUMERIC(12,2) NOT NULL CHECK (received_qty > 0), Tier 1.
- Cumulative-received-vs-ordered check (SRS-LOGIC-PUR-001, BR-PUR-003) is an aggregate across all `grn_line` rows for a given `po_line_id` — enforced via an application-level check (or a constraint trigger, a Phase 8 implementation choice) rather than a plain CHECK constraint, since Postgres CHECK constraints can't see other rows.

**purchase_order_amendment** — id UUID PK, original_po_id UUID NOT NULL FK→purchase_order(id), revised_line_items JSONB NOT NULL, Tier 1.

**vendor_bill** — id UUID PK, grn_id UUID NOT NULL FK→goods_receipt_note(id), amount NUMERIC(14,2) NOT NULL CHECK (amount >= 0), Tier 1.

### 9.2 Relationships & Cardinality
`vendor (1) → (N) purchase_order`. `purchase_requisition (1) → (N) purchase_requisition_line`. `purchase_order (1) → (N) purchase_order_line (1) → (N) grn_line`. `purchase_order (1) → (N) goods_receipt_note (1) → (N) grn_line`. `purchase_order (1) → (N) purchase_order_amendment`. `goods_receipt_note (1) → (1) vendor_bill`.

### 9.3 Dynamic Attribute Handling
Not applicable.

### 9.4 New Forward Reference
`purchase_requisition.requested_by` → Security/RBAC user table, added to the Register.

### 9.5 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| vendor | SRS-FR-PUR-001 | FR-PUR-001/007 |
| purchase_requisition(_line) | SRS-FR-PUR-002/006 | FR-PUR-002/006, BR-PUR-002 |
| purchase_order(_line) | SRS-FR-PUR-002 | FR-PUR-002, BR-PUR-001 |
| goods_receipt_note, grn_line | SRS-FR-PUR-003 | FR-PUR-003, BR-PUR-003 |
| purchase_order_amendment | SRS-FR-PUR-008 | FR-PUR-008, BR-PUR-001 |
| vendor_bill | SRS-FR-PUR-005 | FR-PUR-005 |

---

## 10. Module 7 — Sales, Quotation & Billing (Tenant Scope)

*(BRS Section 4.7, SRS Module 7)*

### 10.1 Entities

**quotation** — id UUID PK, customer_id UUID NOT NULL FK→customer(id), currency CHAR(3) NOT NULL, validity_date DATE NOT NULL, status VARCHAR(20) NOT NULL DEFAULT 'draft' CHECK IN ('draft','sent','accepted','rejected','expired'), Tier 1.

**quotation_line** — id UUID PK, quotation_id UUID NOT NULL FK→quotation(id), item_id UUID FK→item(id), quantity NUMERIC(12,2) NOT NULL CHECK (quantity > 0), unit_price NUMERIC(12,2) NOT NULL CHECK (unit_price >= 0), tax_rate NUMERIC(5,2) NOT NULL DEFAULT 0, Tier 1.

**sales_order** — id UUID PK, quotation_id UUID NOT NULL FK→quotation(id), delivery_status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK IN ('pending','partially_delivered','fully_delivered'), Tier 1.

**invoice** — id UUID PK, sales_order_id UUID NOT NULL FK→sales_order(id), locked_exchange_rate NUMERIC(14,6) NOT NULL DEFAULT 1, locked_tax_breakdown JSONB NOT NULL, total_amount NUMERIC(14,2) NOT NULL CHECK (total_amount >= 0), **Tier 2** — BR-SAL-001 forbids editing a generated invoice; content is immutable, only a rare administrative soft-delete (e.g., accidental duplicate) is conceivable.

**credit_debit_note** — id UUID PK, original_invoice_id UUID NOT NULL FK→invoice(id), amount NUMERIC(14,2) NOT NULL CHECK (amount > 0), reason TEXT NOT NULL, note_type VARCHAR(10) NOT NULL CHECK IN ('credit','debit'), **Tier 2** (same immutability rationale as invoice). *(CR-001, Canonical Edition v1.1: single canonical entity name, resolving the prior "credit_note / debit_note" naming ambiguity — no structural change; the `note_type` column already distinguished the two document types.)*
- Cumulative credit-note-amount-vs-original-invoice check is an aggregate across `credit_debit_note` rows (filtered to `note_type = 'credit'`) for one invoice — application-enforced (or trigger-enforced), same category as the GRN over-receipt check in Module 6.

### 10.2 Relationships & Cardinality
`customer (1) → (N) quotation (1) → (1) sales_order (1) → (1) invoice`. `invoice (1) → (N) credit_debit_note`.

### 10.3 Dynamic Attribute Handling
Not applicable.

### 10.4 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| quotation(_line) | SRS-FR-SAL-001/003/004/006 | FR-SAL-001/003/004/006, BR-SAL-002 |
| sales_order | SRS-FR-SAL-002/007 | FR-SAL-002/007 |
| invoice | SRS-FR-SAL-002/003/004/005 | FR-SAL-002-005, BR-SAL-001/003 |
| credit_debit_note | SRS-FR-SAL-002 | BR-SAL-001 |

---

## 11. Module 8 — Service Management (Tenant Scope)

*(BRS Section 4.8, SRS Module 8)*

### 11.1 Entities

**service_ticket** — id UUID PK, primary_location_id UUID FK→location(id), amc_contract_id UUID (forward reference → Module 9), description TEXT NOT NULL, priority VARCHAR(20) NOT NULL DEFAULT 'medium' CHECK IN ('low','medium','high','critical'), status VARCHAR(30) NOT NULL DEFAULT 'open' CHECK IN ('open','assigned','accepted','in_progress','pending_approval','approved','rejected','closed','reopened'), assigned_engineer_id UUID (forward reference — Security/RBAC), sla_start_at TIMESTAMPTZ, Tier 1.
- **Indexes:** primary_location_id, status, assigned_engineer_id, priority (all cited directly against SRS Module 8's <2s Kanban-load performance target).

**service_ticket_asset_link** — id UUID PK, ticket_id UUID NOT NULL FK→service_ticket(id), asset_id UUID NOT NULL FK→asset(id), Tier 1 (a ticket links to one or more assets, per BRS FR-SVC-006).
- **Unique:** (ticket_id, asset_id) where is_deleted=false.

**service_ticket_sla_pause** — id UUID PK, ticket_id UUID NOT NULL FK→service_ticket(id), pause_start_at TIMESTAMPTZ NOT NULL, pause_end_at TIMESTAMPTZ, reason TEXT, Tier 1 (has one legitimate update — closing out the pause when it ends — so the full set applies, unlike the pure-append-only logs below).

**ticket_history_event** — id UUID PK, ticket_id UUID NOT NULL FK→service_ticket(id), from_status VARCHAR(30), to_status VARCHAR(30) NOT NULL, reason TEXT, actor_id UUID (forward reference), Tier 3.

**job_cost_line** — id UUID PK, ticket_id UUID NOT NULL FK→service_ticket(id), line_type VARCHAR(20) NOT NULL CHECK IN ('material','labor'), item_id UUID FK→item(id), quantity NUMERIC(12,2), labor_hours NUMERIC(6,2), unit_cost NUMERIC(12,2), Tier 1 (editable by Accounts pre-invoice, per BR-SVC-006).

**ticket_approval_record** — id UUID PK, ticket_id UUID NOT NULL FK→service_ticket(id), approval_level SMALLINT NOT NULL, actor_id UUID (forward reference), decision VARCHAR(20) NOT NULL CHECK IN ('approved','rejected'), comment TEXT, Tier 3.
- **Check (app-level):** comment required when decision = 'rejected' (SRS validation rule).

### 11.2 SLA Timer Mechanics (Business Logic Enforcement Note)
Per SRS-LOGIC-SVC-002, elapsed SLA time is computed at query time as `(now() − sla_start_at) − SUM(pause durations from service_ticket_sla_pause)` — never stored as a decrementing value, which is exactly what lets it survive application/server restarts accurately.

### 11.3 Relationships & Cardinality
`service_ticket (1) → (N) service_ticket_asset_link (N) → (1) asset`. `service_ticket (1) → (N) service_ticket_sla_pause`. `service_ticket (1) → (N) ticket_history_event`. `service_ticket (1) → (N) job_cost_line`. `service_ticket (1) → (N) ticket_approval_record`.

### 11.4 Dynamic Attribute Handling
Not applicable.

### 11.5 New Forward References
`service_ticket.assigned_engineer_id`, `ticket_history_event.actor_id`, `ticket_approval_record.actor_id` → Security/RBAC (consolidating with the existing `asset_history_event.actor_id` entry already in the Register — all four resolve to the same future table).

### 11.6 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| service_ticket | SRS-FR-SVC-001/002/003 | FR-SVC-001/002/003, BR-SVC-003/007 |
| service_ticket_asset_link | SRS-FR-SVC-006 | FR-SVC-006 |
| service_ticket_sla_pause | SRS-LOGIC-SVC-002 | BR-SVC-002 |
| ticket_history_event | SRS-FR-SVC-002 | FR-SVC-002 |
| job_cost_line | SRS-FR-SVC-004 | FR-SVC-004, BR-SVC-006 |
| ticket_approval_record | SRS-FR-SVC-005 | FR-SVC-005, BR-SVC-001/004 |

---

## 12. Module 9 — AMC (Annual Maintenance Contract) Management (Tenant Scope)

*(BRS Section 4.9, SRS Module 9)*

### 12.1 Entities

**amc_contract** — id UUID PK, customer_id UUID NOT NULL FK→customer(id), billing_type VARCHAR(20) NOT NULL DEFAULT 'manual' CHECK IN ('auto_recurring','manual'), visit_frequency VARCHAR(20) NOT NULL CHECK IN ('monthly','quarterly','half_yearly','custom'), term_start DATE NOT NULL, term_end DATE NOT NULL CHECK (term_end > term_start), status VARCHAR(20) NOT NULL DEFAULT 'draft' CHECK IN ('draft','active','expiring_soon','renewed','lapsed'), Tier 1.

**amc_covered_asset** — id UUID PK, contract_id UUID NOT NULL FK→amc_contract(id), asset_id UUID NOT NULL FK→asset(id), effective_from DATE NOT NULL, effective_to DATE, Tier 1.
- **Constraint (data-layer, PostgreSQL-specific):** `EXCLUDE USING gist (asset_id WITH =, daterange(effective_from, effective_to) WITH &&) WHERE (status = 'active')` — a native exclusion constraint directly enforcing BR-AMC-001 (no overlapping active coverage for the same asset) at the database level, the same technique used for `rack_mapping`'s U-position overlap check.

**scheduled_visit_link** — id UUID PK, contract_id UUID NOT NULL FK→amc_contract(id), ticket_id UUID NOT NULL FK→service_ticket(id), Tier 1.

### 12.2 This Module Resolves Two Existing Forward References
`asset.amc_contract_id` and `service_ticket.amc_contract_id` (both Pending in the Register) can now be added as real foreign keys pointing to `amc_contract(id)` — the Register is updated below to reflect this move from Pending to Implemented.

### 12.3 Relationships & Cardinality
`customer (1) → (N) amc_contract`. `amc_contract (1) → (N) amc_covered_asset (N) → (1) asset`. `amc_contract (1) → (N) scheduled_visit_link (N) → (1) service_ticket`.

### 12.4 Dynamic Attribute Handling
Not applicable.

### 12.5 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| amc_contract | SRS-FR-AMC-001/002/004 | FR-AMC-001/002/004 |
| amc_covered_asset | SRS-FR-AMC-005 | FR-AMC-005, BR-AMC-001/002 |
| scheduled_visit_link | SRS-FR-AMC-003 | FR-AMC-003 |

---

## 13. Module 10 — CRM (Tenant Scope)

*(BRS Section 4.10, SRS Module 10)*

### 13.1 Entities

**lead** — id UUID PK, name VARCHAR(200) NOT NULL, contact_phone VARCHAR(30), contact_email VARCHAR(200), lead_source VARCHAR(50), stage VARCHAR(20) NOT NULL DEFAULT 'new' CHECK IN ('new','contacted','qualified','proposal','won','lost'), estimated_value NUMERIC(14,2) CHECK (estimated_value >= 0), converted_customer_id UUID FK→customer(id), Tier 1.
- **Check:** at least one of contact_phone/contact_email is non-null (app-level, since a Postgres CHECK can express `contact_phone IS NOT NULL OR contact_email IS NOT NULL` directly — actually this one *is* expressible as a plain CHECK constraint, so it's data-layer enforced after all).

**interaction_log** — id UUID PK, lead_id UUID FK→lead(id), customer_id UUID FK→customer(id), interaction_type VARCHAR(30), notes TEXT, interaction_date DATE, Tier 1.
- **Check:** exactly one of lead_id/customer_id is non-null.

**follow_up_task** — id UUID PK, lead_id UUID FK→lead(id), customer_id UUID FK→customer(id), owner_id UUID NOT NULL (forward reference — Security/RBAC), due_date DATE NOT NULL, status VARCHAR(20) NOT NULL DEFAULT 'open' CHECK IN ('open','done'), Tier 1.
- **Check:** exactly one of lead_id/customer_id is non-null; `owner_id NOT NULL` directly enforces BR-CRM-002 ("cannot be saved without an owner") at the database level.

### 13.2 Conversion Mechanism (Business Logic Note)
Per SRS-LOGIC-CRM-001, converting a Lead to a Customer creates a `customer` row and sets `lead.converted_customer_id` — `interaction_log` rows are never copied or duplicated; they remain linked to the original `lead_id`, and the Customer 360 view (an application-level query, not a table) joins across `lead_id` and `customer_id` to present one continuous timeline.

### 13.3 Relationships & Cardinality
`lead (1) → (N) interaction_log`. `lead (1) → (N) follow_up_task`. `lead (0..1) → (1) customer` (on conversion).

### 13.4 Dynamic Attribute Handling
Not applicable.

### 13.5 New Forward Reference
`follow_up_task.owner_id` → Security/RBAC.

### 13.6 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| lead | SRS-FR-CRM-001/004/006 | FR-CRM-001/004/006 |
| interaction_log | SRS-FR-CRM-002/005 | FR-CRM-002/005, BR-CRM-001 |
| follow_up_task | SRS-FR-CRM-003 | FR-CRM-003, BR-CRM-002 |

---

## 14. Module 11 — Engineer Mobile App (Tenant Scope)

*(BRS Section 4.11, SRS Module 11)*

### 14.1 Entities

**offline_action_queue** — id UUID PK, ticket_id UUID NOT NULL FK→service_ticket(id), action_type VARCHAR(30) NOT NULL, payload JSONB NOT NULL, client_timestamp TIMESTAMPTZ NOT NULL, sequence_number INTEGER NOT NULL, sync_status VARCHAR(20) NOT NULL DEFAULT 'queued' CHECK IN ('queued','syncing','synced','failed','conflict'), created_at TIMESTAMPTZ NOT NULL DEFAULT now(), updated_at TIMESTAMPTZ NOT NULL DEFAULT now().
- A deliberately reduced column set: only `created_at`/`updated_at` — no `created_by`/`updated_by` (the acting engineer is already captured inside `payload`, not worth a redundant column) and no soft-delete columns, since these rows are purged by a retention policy (e.g., N days after successful sync), not administratively deleted. This is a fourth, narrower case beyond the three tiers in Section 5 — a transient sync-state table, not a permanent business record — flagged explicitly since it's a genuine deviation from all three tiers, not an oversight.
- **Unique:** (ticket_id, sequence_number) — enforces the ordered, non-duplicate action sequence SRS-LOGIC-ENG-001 depends on.
- **Indexes:** sync_status, ticket_id.

### 14.2 Retention Policy (Flagged, Not Decided Here)
SRS Module 11's Technical Notes explicitly left this table's retention policy open. This document doesn't decide it (a policy choice, not a schema question) — flagging it again here so it isn't lost a second time before Phase 8.

### 14.3 Relationships & Cardinality
`service_ticket (1) → (N) offline_action_queue`.

### 14.4 Dynamic Attribute Handling
Not applicable — `payload` is intentionally JSONB without a fixed schema, since it must accommodate any of the five action types (check-in, photo-add, material-log, signature-capture, job-complete), each with a different shape.

### 14.5 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| offline_action_queue | SRS-FR-ENG-002/003, SRS-LOGIC-ENG-001 | FR-ENG-002/003 |

---

## 15. Module 12 — Notification Engine (Split Scope — New Cross-Scope Finding)

*(BRS Section 4.12, SRS Module 12)*

### 15.1 A New Instance of the Platform/Tenant Cross-Scope Question
`notification_event_type_definition` is, by SRS's own description, "platform-level metadata... not tenant-editable" (SRS-LOGIC-NOT-002) — the same category of thing as the `tenant_company` registry, meaning it should live in the platform database. But `tenant_channel_config` (which tenants *do* configure) needs to reference it, and a tenant's own database can't hold a real foreign key into a separate platform database — the identical structural issue as Issue 2 (platform-wide serial number), just recurring in a new place.

**Resolution applied, consistent with Issue 2's approved principle** (avoid cross-database coordination, keep each tenant database self-sufficient): `notification_event_type_definition` is authored once in the platform database, then **replicated as a read-only reference copy into every tenant database** at provisioning time and whenever the platform adds a new event type. `tenant_channel_config.event_type_id` references this local replicated copy with a real, enforced FK — no cross-database call needed at runtime. Flagging this clearly, consistent with the rigor applied to Issue 2, without pausing the batch — it follows directly from a principle you already approved.

### 15.2 Entities (Tenant Scope — includes the replicated reference table)

**notification_event_type_definition** *(replicated reference table — authored in the platform database, copied read-only into each tenant database)* — id UUID PK, name VARCHAR(100) NOT NULL, is_critical BOOLEAN NOT NULL, default_channels JSONB NOT NULL, Tier 1 (in the platform database, where it's actually authored); in each tenant's replicated copy, treated as read-only reference data (no local edits expected, refreshed by the replication process, not user action).

**tenant_channel_config** — id UUID PK, event_type_id UUID NOT NULL FK→notification_event_type_definition(id) *(real FK — same tenant database, per the replication above)*, is_critical BOOLEAN NOT NULL *(denormalized copy from the event type, specifically to make the next constraint enforceable)*, in_app_enabled BOOLEAN NOT NULL DEFAULT true, push_enabled BOOLEAN, email_enabled BOOLEAN, whatsapp_enabled BOOLEAN, sms_enabled BOOLEAN DEFAULT false, Tier 1.
- **Check (data-layer):** `NOT is_critical OR in_app_enabled` — directly enforces BR-NOT-002 ("cannot disable In-App for critical events") as a real database constraint, made possible by denormalizing `is_critical` onto this row.
- **Unique (data-layer):** `(event_type_id)` — *(CR-004, Canonical Edition v1.1: enforces the one-configuration-per-event-type relationship at the database level, aligning the schema with the 1:1 cardinality already stated in Section 15.3 — the relationship was correctly documented as 1:1; this constraint had simply never been added.)*

**dispatch_log** — id UUID PK, event_type_id UUID NOT NULL, recipient_type VARCHAR(20) NOT NULL CHECK IN ('app_user','customer'), recipient_id UUID NOT NULL, channel VARCHAR(20) NOT NULL, outcome VARCHAR(20) NOT NULL CHECK IN ('sent','delivered','failed'), Tier 3. *(CR-003, Canonical Edition v1.1: `recipient_type` discriminator added, resolving the prior single-column ambiguous forward reference — recipient may be an internal `app_user` or an external `customer`, resolved by type at the application layer.)*

**notification_template** — id UUID PK, event_type_id UUID NOT NULL FK→notification_event_type_definition(id), channel VARCHAR(20) NOT NULL, content TEXT NOT NULL, Tier 1.
- **Unique:** (event_type_id, channel) where is_deleted=false.

### 15.3 Relationships & Cardinality
`notification_event_type_definition (1) → (1) tenant_channel_config` (per tenant, per event type). `notification_event_type_definition (1) → (N) notification_template`.

### 15.4 Dynamic Attribute Handling
Not applicable.

### 15.5 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| notification_event_type_definition | SRS-LOGIC-NOT-002 | FR-NOT-001 |
| tenant_channel_config | SRS-FR-NOT-002/005 | FR-NOT-002, BR-NOT-001/002 |
| dispatch_log | SRS-FR-NOT-003 | FR-NOT-003 |
| notification_template | SRS-FR-NOT-006 | FR-NOT-006, BR-NOT-003 |

---

## 16. Module 13 — Document Management (Tenant Scope)

*(BRS Section 4.13, SRS Module 13 — this module resolves several existing forward references)*

### 16.1 Entities

**document** — id UUID PK, category VARCHAR(50) NOT NULL, current_version_id UUID *(soft/deferred reference — see note below)*, Tier 1.
- `current_version_id` is not declared as an enforced FK, since `document_version` itself references `document` — a circular dependency. The application always sets this to a valid `document_version.id` on version creation; this is a deliberate, common exception to the "prefer FK enforcement" principle for genuinely circular table pairs.

**document_version** — id UUID PK, document_id UUID NOT NULL FK→document(id), version_number INTEGER NOT NULL, file_ref VARCHAR(500) NOT NULL, uploaded_by UUID (forward reference — Security/RBAC), Tier 3 (versions are never edited or deleted individually — "prior versions retained" per BRS).
- **Unique:** (document_id, version_number).

**document_link** — id UUID PK, document_id UUID NOT NULL FK→document(id), linked_entity_type VARCHAR(50) NOT NULL, linked_entity_id UUID NOT NULL *(polymorphic, application-enforced — linking to any entity platform-wide is too broad for the Location-style supertype pattern; a lightweight type+id pair is the proportionate choice here)*, Tier 1.
- **Unique:** (document_id, linked_entity_type, linked_entity_id) where is_deleted=false.

**access_log** — id UUID PK, document_id UUID NOT NULL FK→document(id), actor_id UUID (forward reference), action VARCHAR(20) NOT NULL CHECK IN ('upload','download','preview'), Tier 3.

### 16.2 This Module Resolves Two Existing Forward References
`asset_document_link.document_id` and `floor_layout.image_document_id` (both Pending) can now be added as real foreign keys pointing to `document(id)` — updated to Implemented in the Register below.

### 16.3 Relationships & Cardinality
`document (1) → (N) document_version`. `document (1) → (N) document_link (N) → any entity (polymorphic)`. `document (1) → (N) access_log`.

### 16.4 Dynamic Attribute Handling
Not applicable.

### 16.5 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| document | SRS-FR-DOC-001/003 | FR-DOC-001/003 |
| document_version | SRS-FR-DOC-002/009 | FR-DOC-002/009, BR-DOC-002 |
| document_link | SRS-FR-DOC-010 | FR-DOC-010 |
| access_log | SRS-FR-DOC-005 | FR-DOC-005 |

---

## 17. Module 14 — AI Module (Tenant Scope)

*(BRS Section 4.14, SRS Module 14)*

### 17.1 Entities

**ai_request_log** — id UUID PK, request_type VARCHAR(30) NOT NULL, module_reference VARCHAR(50), confidence_scores JSONB, outcome VARCHAR(20) CHECK IN ('accepted','modified','rejected'), Tier 3.

**knowledge_base_entry** — id UUID PK, asset_domain_id UUID NOT NULL FK→asset_domain_definition(id) [Module 2], issue_description TEXT NOT NULL, resolution TEXT NOT NULL, Tier 1.

### 17.2 Relationships & Cardinality
`asset_domain_definition (1) → (N) knowledge_base_entry`.

### 17.3 Dynamic Attribute Handling
Not applicable.

### 17.4 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| ai_request_log | SRS-FR-AI-008 | FR-AI-008 |
| knowledge_base_entry | SRS-FR-AI-003, BR-AI-002 | FR-AI-003 |

---

## 18. Module 15 — Approval Workflow Engine (Tenant Scope)

*(BRS Section 4.15, SRS Module 15)*

### 18.1 Entities

**approval_chain_definition** — id UUID PK, name VARCHAR(150) NOT NULL, chain_type VARCHAR(20) NOT NULL DEFAULT 'sequential' CHECK IN ('sequential','parallel'), trigger_module VARCHAR(50) NOT NULL, trigger_threshold NUMERIC(14,2), Tier 1.
- **Unique:** lower(name) where is_deleted=false.

**approval_chain_level** — id UUID PK, chain_id UUID NOT NULL FK→approval_chain_definition(id), level_order SMALLINT NOT NULL CHECK (level_order > 0), approver_role VARCHAR(50) NOT NULL, Tier 1.
- **Unique:** (chain_id, level_order) — this, combined with a NOT NULL chain_id, is what enforces BR-APR-001 ("at least one level") at the data layer: a chain with zero levels simply has zero rows here, and the application blocks attaching a chain with no levels to a trigger condition.

**approval_instance** — id UUID PK, chain_id UUID NOT NULL FK→approval_chain_definition(id), source_entity_type VARCHAR(50) NOT NULL, source_entity_id UUID NOT NULL *(polymorphic, app-enforced — the triggering transaction could be a PO, a discount, a refund, etc.; the wide variety of source types makes a lightweight type+id pair the proportionate choice, same reasoning as Module 13's document_link)*, current_level SMALLINT NOT NULL DEFAULT 1, status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK IN ('pending','approved','rejected'), Tier 1.

**approval_decision** — id UUID PK, instance_id UUID NOT NULL FK→approval_instance(id), level SMALLINT NOT NULL, actor_id UUID (forward reference), decision VARCHAR(20) NOT NULL CHECK IN ('approved','rejected'), comment TEXT, Tier 3.
- **Check (data-layer):** `decision <> 'rejected' OR comment IS NOT NULL` — enforces BR-APR-002 ("rejection requires a comment") directly as a database constraint.

**delegation_record** — id UUID PK, original_approver_id UUID (forward reference), delegate_id UUID (forward reference), start_date DATE NOT NULL, end_date DATE NOT NULL CHECK (end_date >= start_date), Tier 1.

### 18.2 Relationships & Cardinality
`approval_chain_definition (1) → (N) approval_chain_level`. `approval_chain_definition (1) → (N) approval_instance (1) → (N) approval_decision`.

### 18.3 Dynamic Attribute Handling
Not applicable.

### 18.4 New Forward References
`approval_decision.actor_id`, `delegation_record.original_approver_id`/`delegate_id` → Security/RBAC.

### 18.5 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| approval_chain_definition, approval_chain_level | SRS-FR-APR-001/004/005 | FR-APR-001/004/005, BR-APR-001 |
| approval_instance | SRS-FR-APR-002 | FR-APR-002 |
| approval_decision | SRS-FR-APR-003 | FR-APR-003, BR-APR-002 |
| delegation_record | SRS-FR-APR-006 | FR-APR-006, BR-APR-003 |

---

## 19. Module 16 — Customer Self-Service Portal (Tenant Scope)

*(BRS Section 4.16, SRS Module 16 — introduces no new business entities; reads/writes existing tables)*

### 19.1 Entities

**portal_session** — id UUID PK, customer_id UUID NOT NULL FK→customer(id), auth_token_hash VARCHAR(255) NOT NULL, expires_at TIMESTAMPTZ NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now().
- A deliberately minimal column set (just `created_at`, no full audit set) — a session record is transient infrastructure, not a business record; it's likely that actual session management is handled by an authentication layer outside this business schema entirely in practice (a Phase 8 architecture choice), and this table exists here mainly to document the scoping mechanism (Section 19.2) conceptually.

### 19.2 The Scoping Mechanism (Restated at the Schema Level)
Per SRS-LOGIC-POR-001, every query issued within a Portal session must carry `customer_id = session.customer_id` as a mandatory, non-optional filter — applied at the query-construction layer (a Phase 8 concern), not something this schema itself can enforce via a constraint, since it governs *how queries are written*, not what a single row can contain. No new tables are needed beyond `portal_session` — the Portal reads/writes `service_ticket`, `invoice`, `amc_contract`, etc. exactly as designed in their own modules.

### 19.3 Dynamic Attribute Handling
Not applicable.

### 19.4 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| portal_session | SRS-LOGIC-POR-001 | BR-POR-001 |

---

## 20. Module 17 — Accounting / General Ledger (Tenant Scope)

*(BRS Section 4.17, SRS Module 17)*

### 20.1 Entities

**chart_of_accounts** — id UUID PK, account_name VARCHAR(150) NOT NULL, account_type VARCHAR(30) NOT NULL CHECK IN ('asset','liability','equity','revenue','expense'), Tier 1.
- **Unique:** lower(account_name) where is_deleted=false.

**journal_entry** — id UUID PK, entry_date DATE NOT NULL, source_reference VARCHAR(100), **Tier 2** (immutable content — BR-ACC-002 forbids editing a posted entry; a rare administrative soft-delete is conceivable for genuine duplicate-posting cleanup).

**journal_entry_line** — id UUID PK, entry_id UUID NOT NULL FK→journal_entry(id), account_id UUID NOT NULL FK→chart_of_accounts(id), debit NUMERIC(14,2) NOT NULL DEFAULT 0 CHECK (debit >= 0), credit NUMERIC(14,2) NOT NULL DEFAULT 0 CHECK (credit >= 0), Tier 3.
- **Constraint (data-layer, via trigger — not a plain CHECK):** `SUM(debit) = SUM(credit)` per `entry_id` is a multi-row aggregate, which a standard Postgres CHECK constraint cannot express (CHECK constraints only see the current row). BR-ACC-001's balanced-entry requirement is instead enforced via an `AFTER INSERT` constraint trigger on this table that rejects the transaction if the parent entry's lines don't sum to zero net — still data-layer enforcement in spirit (the database rejects an unbalanced write), just via a trigger rather than a plain constraint. Flagging this explicitly since it's a different *mechanism* than every other constraint in this document, even though it serves the same "prefer data-layer enforcement" principle.

**voucher** — id UUID PK, voucher_type VARCHAR(20) NOT NULL CHECK IN ('payment','receipt'), payee_type VARCHAR(20) NOT NULL CHECK IN ('vendor','customer','other'), payee_id UUID NULL, payee_name VARCHAR(200) NULL, amount NUMERIC(14,2) NOT NULL CHECK (amount > 0), payment_mode VARCHAR(20) NOT NULL, account_id UUID NOT NULL FK→chart_of_accounts(id), reference VARCHAR(200), Tier 1. *(CR-002, Canonical Edition v1.1: `payee_type`/`payee_id`/`payee_name` replace the prior single-column ambiguous `payee_id` — a Voucher's payee may be a `vendor`, a `customer`, or a one-off party in neither master.)*
- **Check (data-layer):** exactly one of (`payee_id` populated and matching `payee_type` of 'vendor' or 'customer') or (`payee_name` populated, when `payee_type = 'other'`).

### 20.2 Relationships & Cardinality
`journal_entry (1) → (N) journal_entry_line (N) → (1) chart_of_accounts`. `voucher (N) → (1) chart_of_accounts`.

### 20.3 Dynamic Attribute Handling
Not applicable.

### 20.4 New Forward Reference
`voucher.payee_id` → could resolve to `vendor` (already designed, Module 6) *or* a not-yet-designed generic payee concept — flagged as ambiguous rather than assumed; noted in the Register as needing clarification alongside the Pending entries.

### 20.5 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| chart_of_accounts | SRS-FR-ACC-001/010 | FR-ACC-001/010 |
| journal_entry(_line) | SRS-FR-ACC-002 | FR-ACC-002, BR-ACC-001/002/003 |
| voucher | SRS-FR-ACC-006 | FR-ACC-006 |

---

## 21. Module 18 — Payment Gateway, Subscription & Licensing Management (Split Scope)

*(BRS Section 4.18, SRS Module 18 — genuinely spans both scopes, reflecting the confirmed dual-use platform/tenant design)*

### 21.1 Platform Scope

**platform_subscription** — id UUID PK, tenant_company_id UUID NOT NULL FK→tenant_company(id) *(a real FK — both tables are platform-scope, no cross-database issue here)*, plan_type VARCHAR(30) NOT NULL CHECK IN ('trial','monthly','quarterly','half_yearly','yearly','lifetime'), status VARCHAR(20) NOT NULL, term_start DATE, term_end DATE, Tier 1.

**platform_payment_transaction** — id UUID PK, tenant_company_id UUID NOT NULL FK→tenant_company(id), subscription_id UUID NOT NULL FK→platform_subscription(id), amount NUMERIC(14,2) NOT NULL, status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK IN ('pending','processing','success','failed','cancelled','refunded','partially_refunded'), Tier 1.

**platform_refund_record** — id UUID PK, transaction_id UUID NOT NULL FK→platform_payment_transaction(id), amount NUMERIC(14,2) NOT NULL CHECK (amount > 0), Tier 1.
- **Check (app-level, aggregate):** cumulative refunds ≤ original transaction amount (BR-PAY-005) — same aggregate-across-rows category as the GRN and credit-note checks earlier.

### 21.2 Tenant Scope

**tenant_payment_config** — id UUID PK, enabled BOOLEAN NOT NULL DEFAULT false, provider_name VARCHAR(50), encrypted_credentials_ref VARCHAR(255) *(an opaque reference to a secrets-management mechanism — the schema stores the reference, never the secret itself; how secrets are actually managed is a Phase 8 concern)*, Tier 1.
- `enabled` defaults to `false` — directly implements BR-PAY-006 ("OFF by default").

**tenant_payment_transaction** — id UUID PK, source_entity_type VARCHAR(50) NOT NULL, source_entity_id UUID NOT NULL *(polymorphic — Invoice/AMC/Service Job/etc., app-enforced, same reasoning as Module 15's approval_instance)*, amount NUMERIC(14,2) NOT NULL, status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK IN (same set as platform_payment_transaction), Tier 1.

**tenant_refund_record** — id UUID PK, transaction_id UUID NOT NULL FK→tenant_payment_transaction(id), amount NUMERIC(14,2) NOT NULL CHECK (amount > 0), approval_instance_id UUID NOT NULL FK→approval_instance(id) *(a real FK — Module 15 already exists in this same tenant database)*, Tier 1.

### 21.3 Why Two Separate Tables Per Concept, Not One With a Scope Flag
A single `payment_transaction` table with a `scope` discriminator column was considered and rejected: BR-PAY-006 requires the two levels to be *fully independent*, and a shared table with a flag is a weaker separation than two genuinely distinct tables — it would be easier to accidentally write a query that crosses scopes (e.g., forgetting a `WHERE scope = 'tenant'` filter) than to accidentally query the wrong table entirely. Two tables make the independence structural, not just conventional.

### 21.4 Relationships & Cardinality
`tenant_company (1) → (N) platform_subscription (1) → (N) platform_payment_transaction (1) → (N) platform_refund_record`. `tenant_payment_transaction (1) → (N) tenant_refund_record (N) → (1) approval_instance`.

### 21.5 Dynamic Attribute Handling
Not applicable.

### 21.6 New Forward Reference
None — this module was designed after Module 15 (Approval Workflow Engine) in the same rollout, so `tenant_refund_record.approval_instance_id` resolves as a real FK immediately, with no Register entry needed.

### 21.7 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| platform_subscription | SRS-FR-SUB-001–004 | FR-SUB-001–004 |
| platform_payment_transaction, tenant_payment_transaction | SRS-FR-PAY-001–008 | FR-PAY-001–008 |
| tenant_payment_config | SRS-FR-TPAY-001–005 | FR-TPAY-001–005, BR-PAY-006 |
| platform_refund_record, tenant_refund_record | SRS-FR-REF-001–003 | FR-REF-001–003, BR-PAY-005 |

---

## 22. Module 19 — Reports & Dashboard (Tenant Scope)

*(BRS Section 4.19, SRS Module 19)*

### 22.1 Entities

**dashboard_layout** — id UUID PK, role_name VARCHAR(50) NOT NULL, widget_list JSONB NOT NULL, Tier 1.
- **Unique:** lower(role_name) where is_deleted=false.

**report_schedule** — id UUID PK, report_name VARCHAR(100) NOT NULL, frequency VARCHAR(20) NOT NULL CHECK IN ('daily','weekly','monthly'), recipients JSONB NOT NULL, format VARCHAR(10) NOT NULL DEFAULT 'pdf' CHECK IN ('pdf','excel','csv'), Tier 1.
- Recipient permission-scoping (BR-REP-002) — validating every recipient in `recipients` actually has permission for the report's underlying data — is an application-level check at schedule-save time, not expressible as a database constraint (it requires evaluating each recipient's RBAC scope against the specific report definition).

**report_execution_log** — id UUID PK, report_name VARCHAR(100), actor_id UUID (forward reference), outcome VARCHAR(20), Tier 3.

### 22.2 Relationships & Cardinality
No direct FKs to other modules' tables — this module *reads* data from every other module at query time (per BRS's dependency matrix, a terminus), rather than storing references to it.

### 22.3 Dynamic Attribute Handling
Not applicable.

### 22.4 New Forward Reference
`report_execution_log.actor_id` → Security/RBAC.

### 22.5 Traceability Matrix

| Table | SRS Reference | BRS Reference |
|---|---|---|
| dashboard_layout | SRS-FR-REP-004 | FR-REP-004 |
| report_schedule | SRS-FR-REP-003 | FR-REP-003, BR-REP-002 |
| report_execution_log | SRS Module 19 | FR-REP-001 |

---

## 23. Cross-Cutting Platform Foundation

These entities aren't owned by any single BRS/SRS module — they're the shared identity/access layer every module's `actor_id`, `assigned_engineer_id`, `owner_id`, and `recipient_id` columns actually point to. Documented here, as a baseline, rather than invented ad hoc inside whichever module happened to need one first.

### 23.1 `platform_admin_user` (Platform Scope)
1. **Purpose:** Represents a Super Admin staff account — the small number of people who operate the platform itself across all tenants (per BRS Section 4.19/4.18's Super Admin role).
2. **Ownership:** Platform database only. Never replicated into tenant databases.
3. **Relationships:** Referenced by `platform_admin_tenant_access` (23.8) and, within the platform database, by `tenant_company`'s `created_by`/`updated_by` columns.
4. **Referencing modules:** Platform-level operations only (Module 18's platform-scope tables, tenant provisioning).
5. **Why cross-cutting:** Super Admin identity has nothing to do with any single tenant's business data — it's infrastructure for operating the product itself.

### 23.2 `app_user` (Tenant Scope)
1. **Purpose:** Represents any internal staff member who logs into a tenant's instance — Company Admin, Branch Manager, Purchase Officer, Store Officer, Sales Executive, CRM Coordinator, Service Coordinator, Field Engineer, IT Head/Approver, Accounts, Auditor. Columns: id UUID PK, name VARCHAR(150) NOT NULL, email VARCHAR(200) NOT NULL, status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK IN ('active','inactive'), Tier 1.
2. **Ownership:** Tenant scope — one full set per tenant database, per BRS's DB-per-tenant model. Unique: lower(email) where is_deleted=false.
3. **Relationships:** Referenced by `user_role` (23.5), `auth_credential` (23.6), `user_session` (23.7), and by every `actor_id`/`created_by`/`updated_by`/`deleted_by` column across all 84 business tables.
4. **Referencing modules:** All 19 — every module has at least one column that ultimately means "which user did this."
5. **Why cross-cutting:** Identity isn't a business capability of any one module (Purchase, Service, Accounting); it's the substrate every module's audit trail and permission check is built on.

### 23.3 `role` (Platform-Authored, Tenant-Replicated)
1. **Purpose:** The named roles from BRS's Permission Matrix (Section 9) and every module's own Permission Matrix (SRS Part 10) — Company Admin, Branch Manager, Purchase Officer, etc. Columns: id UUID PK, name VARCHAR(50) NOT NULL, Tier 1 (in the platform database, where it's authored). **Unique: lower(name) where is_deleted=false** *(CR-005, Canonical Edition v1.2 — makes explicit what BRS Section 9's fixed, uniquely-named role enumeration and this section's own "fixed by product design" framing already implied; matches the pattern already used by every sibling definition table).*
2. **Ownership:** Same pattern as `notification_event_type_definition` (Section 15.1) — authored once at the platform level (the role list is fixed by product design, not tenant-configurable), replicated as a read-only reference copy into every tenant database. Chosen for the identical reason: a tenant database can't hold a real FK into a separate platform database, and the role list itself doesn't vary by tenant.
3. **Relationships:** Referenced by `role_permission` (23.4) and `user_role` (23.5).
4. **Referencing modules:** All 19, indirectly (every module's Permission Matrix is expressed in terms of these role names).
5. **Why cross-cutting:** The role taxonomy is a platform-wide product decision (BRS Section 9), not something any individual module defines or owns.

### 23.4 `permission` and `role_permission` (Platform-Authored, Tenant-Replicated)
1. **Purpose:** `permission` enumerates the discrete actions a role can be granted (e.g., "create_purchase_order," "approve_refund," "view_financial_reports") — one row per action named across every module's own Permission Matrix. Columns: id UUID PK, name VARCHAR(100) NOT NULL, Tier 1 *(CR-006, Canonical Edition v1.2 — explicit column list, matching `role`'s own shape; `name` sized to 100 characters per this section's own longer example permission names. No additional business attributes introduced beyond what was already implemented.)*. `role_permission` maps each `role` to its granted `permission`s.
2. **Ownership:** Same platform-authored/tenant-replicated pattern as `role` — the baseline mapping is fixed by BRS/SRS design (every module's Permission Matrix table is exactly this mapping, expressed in prose), not a per-tenant configurable feature.
3. **Relationships:** `role_permission` is a join table. Columns: id UUID PK *(per platform convention — Phase 4 Methodology Section 1.2: "every table carries id (primary key)... applied uniformly by convention, not re-derived per module")*, `role_id FK→role(id)`, `permission_id FK→permission(id)`. **Unique: (role_id, permission_id) where is_deleted=false** *(CR-007, Canonical Edition v1.2 — the one genuinely missing piece; primary key strategy and both foreign keys were already unambiguous from existing frozen text, not newly clarified here).*
4. **Referencing modules:** All 19 — every module's Permission Matrix section is this table's data, module by module.
5. **Why cross-cutting:** Same reasoning as `role` — this is the codification of a platform-wide access model spanning every module, not owned by any single one.

### 23.5 `user_role` (Tenant Scope)
1. **Purpose:** Which role(s) a specific `app_user` holds. Columns: id UUID PK, user_id UUID NOT NULL FK→app_user(id), role_id UUID NOT NULL FK→role(id) *(real FK — role's replicated copy lives in this same tenant database)*, branch_id UUID FK→branch(id) *(nullable — supports BRS's "Branch Manager scoped to their own branch" pattern; null means tenant-wide)*, Tier 1.
2. **Ownership:** Tenant scope. Unique: (user_id, role_id, branch_id) where is_deleted=false.
3. **Relationships:** Joins `app_user` to `role`; the optional `branch_id` is what makes role-scoping (tenant-wide vs. branch-specific) a real, queryable fact rather than an application-only assumption.
4. **Referencing modules:** All 19, indirectly — this is what every module's RBAC check ultimately queries.
5. **Why cross-cutting:** A user's role assignment isn't a fact owned by Purchase or Service or any module — it's platform infrastructure every module's permission check reads from.

### 23.6 `auth_credential` (Tenant Scope, Conceptual Only)
1. **Purpose:** Records how a given `app_user` authenticates. Columns: id UUID PK, user_id UUID NOT NULL FK→app_user(id), auth_provider VARCHAR(30) NOT NULL (e.g., 'password', 'sso'), provider_ref VARCHAR(255) (external identity-provider subject ID, if SSO), **credential_secret VARCHAR(255) NULL** (the password hash, when auth_provider='password' — implemented in code at Milestone M1B under a documented DECISION citing this section's own "Phase 8 concern" framing, but never until this v1.3 pass formally added to this document's own column list; corrected here alongside CR-008's own addition below, both housekeeping and new in the same edit), **failed_login_count INTEGER NOT NULL DEFAULT 0, locked_until TIMESTAMPTZ NULL** *(CR-008, Canonical Edition v1.3 — implements BRS SEC-002's "failed-login lockout after a configurable threshold." `locked_until` NULL means not currently locked; a non-NULL future timestamp means locked until that time, per CR-008's configurable-duration requirement.)*, Tier 1.
2. **Ownership:** Tenant scope.
3. **Relationships:** One-to-one (typically) with `app_user`; conceptually one-to-many if a user could authenticate multiple ways.
4. **Referencing modules:** None directly business-facing — this underlies the platform's own login flow (BRS/SRS Security baseline, `SEC-001`/`002`), not a module deliverable.
5. **Why cross-cutting:** Authentication mechanics apply identically regardless of which module a user is about to work in. **Deliberately conceptual only** — actual password hashing, JWT issuance, and SSO protocol details are Phase 6 (API) / Phase 8 (Development) concerns; this table only establishes that the concept exists and where it attaches. CR-008 (RC-1 remediation) is the explicit Phase 8 completion this section anticipated for SEC-002 specifically.

### 23.7 `user_session` (Tenant Scope, Conceptual Only)
1. **Purpose:** Tracks an active login session for an internal user — same conceptual role as `portal_session` (Module 16, Section 19.1) but for staff rather than customers. Columns: id UUID PK, user_id UUID NOT NULL FK→app_user(id), token_hash VARCHAR(255) NOT NULL, expires_at TIMESTAMPTZ NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now().
2. **Ownership:** Tenant scope. Minimal column set, same reasoning as `portal_session` — likely superseded by an actual auth/session-management layer at Phase 8, documented here mainly to confirm the mechanism exists and is consistent between staff and customer login.
3. **Relationships:** Belongs to `app_user`.
4. **Referencing modules:** None directly — underlies the platform's session-management baseline (`SEC-001`/`002`).
5. **Why cross-cutting:** Session tracking is identical infrastructure regardless of which module a session is being used to access.

### 23.8 `platform_admin_tenant_access` (Platform Scope) — resolves "tenant_user mapping"
1. **Purpose:** Which `platform_admin_user`(s) can access which `tenant_company`(s) — since a Super Admin operates across potentially all 20+ tenants, this is the mapping that governs that cross-tenant access. Columns: id UUID PK, platform_admin_user_id UUID NOT NULL FK→platform_admin_user(id), tenant_company_id UUID NOT NULL FK→tenant_company(id), access_level VARCHAR(20) NOT NULL DEFAULT 'full', Tier 1.
2. **Ownership:** Platform database.
3. **Relationships:** Joins `platform_admin_user` to `tenant_company`.
4. **Referencing modules:** Module 18's platform-scope tables (billing operations touch multiple tenants).
5. **Why cross-cutting:** This is explicitly about *crossing* tenant boundaries, which is definitionally not something any per-tenant module table can express — it has to live at the platform layer.
6. **Naming note:** Your list called this "tenant_user mapping." Interpreted as *Super Admin-to-tenant* access, not *app_user-to-tenant*, because within a single tenant's own database, `app_user` already implicitly belongs to that tenant by virtue of which database it lives in — a separate mapping table would be redundant there. Flagging this interpretation explicitly in case a different mapping was intended.

### 23.9 Audit Actor References — Not a New Entity, a Resolution Statement
Every `created_by`/`updated_by`/`deleted_by` column across all 84 existing business tables, and every `actor_id` column in the Tier 3 append-only logs (`asset_history_event`, `ticket_history_event`, `approval_decision`, `access_log`, `dispatch_log`, `ai_request_log`, `report_execution_log`), now resolves to `app_user(id)` — a real foreign key, not a forward reference. This single fact resolves the majority of the Database Dependency Register's Pending entries (Section 24).

### 23.10 Notification Recipient References
`dispatch_log.recipient_id` (Module 12) can resolve to either an internal `app_user` (staff notifications) or an external `customer` (Module 1's customer table, for Portal-related notifications) — genuinely two different target types. Resolved with a discriminator: `dispatch_log.recipient_type VARCHAR(20) NOT NULL CHECK IN ('app_user','customer')` alongside the existing `recipient_id`, resolved by type at the application layer (same polymorphic pattern already used for `document_link` and `approval_instance`'s source references).

### 23.11 Approval Actor References
`approval_decision.actor_id`, `delegation_record.original_approver_id`, `delegation_record.delegate_id` (Module 15) all resolve to `app_user(id)` directly — covered by 23.9, no separate table needed.

### 23.12 Engineer/User Relationship — Clarified, Not a New Entity
There is no separate "Engineer" table. A Field Engineer is simply an `app_user` whose `user_role` includes the "Field Engineer" role (23.5) — `service_ticket.assigned_engineer_id` resolves directly to `app_user(id)`. This mirrors how "Company Admin," "Branch Manager," and every other role are handled — role is an assignment, not a distinct identity table per role.

### 23.13 Resolving the One Remaining Ambiguity: `voucher.payee_id`
Section 20.4 flagged this rather than assumed it. Now resolved: a Voucher's payee can be a `vendor` (Payment voucher), a `customer` (Receipt voucher), or a one-off payee not in either master (e.g., a utility payment, a reimbursement) — three genuine cases, not two. Resolution: `voucher.payee_type VARCHAR(20) NOT NULL CHECK IN ('vendor','customer','other')`, `voucher.payee_id UUID` (nullable — populated only when `payee_type` is 'vendor' or 'customer'), `voucher.payee_name VARCHAR(200)` (populated only when `payee_type = 'other'`). Check constraint: exactly one of (`payee_id` matching type) or (`payee_name`, when type='other') is populated.

---

## 24. Full Database Design Consistency Audit (Rerun)

Performed by direct inspection **and** automated parsing of the completed document (all 19 modules plus the Cross-Cutting Platform Foundation), not by assertion.

| Check | Method | Result |
|---|---|---|
| No duplicate table definitions | Parsed every table definition across calibration, batch-module, and platform-foundation formatting styles | **PASS** — 93 unique tables (84 business + 9 cross-cutting: `platform_admin_user`, `app_user`, `role`, `permission`, `role_permission`, `user_role`, `auth_credential`, `user_session`, `platform_admin_tenant_access`), 0 duplicates. (Automated parsing matches 92 via header-pattern detection; `role_permission` is fully specified in prose within Section 23.4 rather than under its own subheading, accounting for the difference — confirmed by manual inspection, not just the script.) |
| All 19 modules present | Verified Modules 1–19 (Sections 2–3, 6–22) | **PASS** |
| Naming convention compliance | Checked every table name, including the 9 new ones, against `snake_case`, singular | **PASS** — 0 violations |
| Every table traces to an SRS/BRS ID or a documented cross-cutting justification | Checked every module's Traceability Matrix, plus Section 23's Purpose/Ownership/Reason fields for the 9 new tables | **PASS** |
| Tier assignment applied consistently | Checked every table, including the new ones, against the three-tier rule (Section 5) | **PASS** |
| BRS/SRS unchanged | No edits made to either frozen document during this phase | **PASS** — confirmed by construction |
| Cross-module referential check | Traced every forward reference from creation to resolution | **PASS — full resolution, see below** |
| Cross-cutting entities fully documented and integrated | Checked all 9 platform-foundation entities against your 5-point template (Purpose/Ownership/Relationships/Referencing Modules/Reason) | **PASS** — 9/9 complete |

### 24.1 Database Dependency Register — Final State

| Original Entry | Resolution |
|---|---|
| `asset.purchase_record_id → purchase_order` | Implemented (Section 9, Module 6) |
| `asset.amc_contract_id → amc_contract` | Implemented (Section 12, Module 9) |
| `service_ticket.amc_contract_id → amc_contract` | Implemented (Section 12, Module 9) |
| `asset_document_link.document_id → document` | Implemented (Section 16, Module 13) |
| `floor_layout.image_document_id → document` | Implemented (Section 16, Module 13) |
| `tenant_refund_record.approval_instance_id → approval_instance` | Implemented (resolved same-batch, Section 21) |
| `asset_history_event.actor_id`, `purchase_requisition.requested_by`, `service_ticket.assigned_engineer_id`, `ticket_history_event.actor_id`, `ticket_approval_record.actor_id`, `follow_up_task.owner_id`, `approval_decision.actor_id`, `delegation_record.original_approver_id`/`delegate_id`, `report_execution_log.actor_id` | **Implemented — all resolve to `app_user(id)`** (Section 23.2, 23.9) |
| `voucher.payee_id` (ambiguous) | **Resolved** — `payee_type` discriminator added (vendor/customer/other), Section 23.13 |

**Final Register state: 0 Pending, 0 Implemented-only, all entries Verified** (every referenced table now exists in this same document; nothing is deferred).

**No Critical or High severity architectural issues remain.**

---

## 25. Phase 4 Status Recommendation

All three of your freeze criteria are now met:
- **All Dependency Register entries resolved** — 0 Pending, every entry Verified (Section 24.1).
- **No Critical or High severity architectural issues remain** — confirmed by the rerun audit (Section 24).
- **Cross-cutting platform entities fully documented and integrated** — 9 entities (Section 23), each with Purpose/Ownership/Relationships/Referencing Modules/Reason, and each one's actual foreign key relationships now wired into the modules that needed them.

**Recommendation: Phase 4 (Database Architecture) is ready to be declared Complete, Approved, and Frozen**, on your confirmation — same discipline as Phase 2 and Phase 3: once you confirm, this document locks, and any further change (business, technical, or schema) requires a formally approved Change Request.
