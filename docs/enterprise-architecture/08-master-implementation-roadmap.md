# MN OneERP — Master Implementation Roadmap

**Document Status:** APPROVED — FROZEN
**Phase:** "Phase 8" per your framing — Complete
**Source of Truth:** All six frozen phases plus the frozen Development Blueprint (Phase 7). This roadmap turns the Blueprint's Module Dependency Order (Section 16) and Development Sequence (Section 17) into concrete, checkpointed milestones — it makes no new architectural decisions.

## Formal Declaration

> **Phase 8 (Master Implementation Roadmap) is COMPLETE.**
> **Phase 8 is APPROVED.**
> **Phase 8 is FROZEN.**

Final Architectural Decisions locked in: the phased Service → AMC → Foreign Key activation strategy is the permanent enterprise migration standard. Definition of Done remains centralized, referenced (never duplicated) by every milestone. Integration Checkpoints are mandatory enterprise validation gates — shared enterprise services (Notification Engine, Approval Workflow, Authentication, Audit Logging) must be validated before downstream modules begin implementation. SaaS and On-Premise deployment validation proceed in parallel as first-class, co-equal enterprise targets. No further architectural modifications without a formally approved Change Request.

**Enterprise Planning is now COMPLETE** — Vision, BRS, SRS, Database Design, API Design, UI/UX, Development Blueprint, and this Roadmap are all frozen. The architecture is stable. The project is ready for implementation.

---

## 0. Scope Boundary

Same discipline as every phase before it: this document sequences and gates *work*, in milestones, checkpoints, and completion criteria. It contains no code, no SQL, no widget trees, no endpoint definitions — consistent with your explicit rules. Where a milestone references "implementing Module N's API," that means executing the already-frozen API Design Section for Module N, not designing anything new here.

---

## 1. Milestone Structure (Complete Module Implementation Order)

Nine milestones, each directly inheriting its module grouping from the frozen Development Blueprint Section 16 — not re-derived, re-used verbatim so the roadmap and the Blueprint can never drift apart.

| Milestone | Modules | Why This Position |
|---|---|---|
| **M0 — Foundation** | Cross-Cutting Platform Foundation (`app_user`/`role`/`permission`/auth) + Module 1 (Organization) | Everything else depends on identity and location existing first |
| **M1 — Shared Backbones** | Module 12 (Notification Engine), Module 15 (Approval Workflow Engine), Module 13 (Document Management) | Phase 4's Dependency Matrix identified these as the platform's most-depended-upon modules (12 and 10 downstream consumers) — built early so every later module can rely on them rather than stub them |
| **M2 — Core Asset/Location Layer** | Module 2 (Asset Management), Module 3 (Digital Mapping), Module 4 (Asset Relationships), Module 5 (Inventory) | The physical/infrastructure backbone every transactional module references |
| **M3 — Transactional Core** | Module 6 (Purchase), Module 7 (Sales/Billing) | Depends on Inventory (M2); establishes the platform's first end-to-end money-and-goods flows |
| **M4 — Service & Coverage Layer** | Module 8 (Service Management — core), Module 9 (AMC), Module 8 (AMC linkage — completion pass) | Per the frozen phased dependency strategy: Service's core ticket engine ships without AMC-awareness first, AMC ships next, then Service's AMC linkage is completed in a short follow-up pass — never built as one entangled unit |
| **M5 — Extended Business Modules** | Module 10 (CRM), Module 11 (Engineer Mobile App), Module 14 (AI Module), Module 17 (Accounting) | Each depends on M2–M4 already existing (Engineer App needs Asset + Service; Accounting needs Sales + Purchase transactions to post from) |
| **M6 — Payment Gateway** | Module 18 | Depends on Module 15 (refund approval) and Module 17 (reconciliation) already existing |
| **M7 — Customer Portal** | Module 16 | A scoped view over Modules 7, 8, 9, 18 — depends on all of them |
| **M8 — Reporting Terminus** | Module 19 | Reads from every other module; correctly built last |

**M9 (not a module milestone)** — GA hardening, covered in Sections 6–9 below.

---

## 2. Backend Implementation Milestones

Each milestone's backend work follows the Blueprint's Development Sequence (Section 17): schema confirmed → service layer (one unit per `BR-###`/`SRS-LOGIC-###`) → API routers per that module's API Design Operations.

| Milestone | Backend Scope |
|---|---|
| M0 | `app/foundation/`, `app/platform/` (Phase 4 Section 23 entities), Module 1's full service+router layer |
| M1 | Module 12, 15, 13's full service+router layer — including the internal-only "Raise Event" and "Submit for Approval" call surfaces other modules will depend on |
| M2 | Modules 2–5's full service+router layer, including the `location` supertype mechanics (Phase 4 Section 2.1) and the exclusion-constraint-backed overlap checks (rack U-position, later reused for AMC) |
| M3 | Modules 6–7's full service+router layer |
| M4 | Module 8's service+router layer *without* AMC-aware code paths → Module 9's full service+router layer → a short completion pass adding Module 8's AMC-linkage logic (the `EXCLUDE` constraint and coverage-check call) |
| M5 | Modules 10, 11 (server-side sync-queue processing, per Blueprint Section 11), 14 (AI Provider interface implementation), 17 |
| M6 | Module 18's platform-scope and tenant-scope services, kept genuinely separate per the Blueprint Section 3 structure |
| M7 | Module 16's scoped-read/write layer over M3/M4/M6 |
| M8 | Module 19's aggregation/reporting layer |

---

## 3. Flutter Implementation Milestones

Per target (Blueprint Section 4), since not every module applies to every target:

| Milestone | Back Office | Engineer App | Customer Portal (Flutter Web) |
|---|---|---|---|
| M0 | Login, org/hierarchy screens (UI/UX Section 3) | Login (offline-capable auth, Blueprint Section 9) | — |
| M1 | Notification Center, Approval screens, Document Repository (UI/UX Sections 15–17) | Notification Center (lightweight), Document tab (embedded) | — |
| M2 | Asset List/Detail, Mapping, Relationships, Inventory screens (UI/UX Sections 4, 6–8) | Read-only cached Asset lookups (QR-scan journey groundwork) | — |
| M3 | Purchase and Sales/Billing screens (UI/UX Sections 9–10) | — | — |
| M4 | Service Management and AMC screens (UI/UX Sections 11–12) | — (Job Execution ships in M5 with the rest of Module 11) | — |
| M5 | CRM, AI Tools, Accounting screens (UI/UX Sections 13, 17, 20) | **Full Job Execution flow, offline sync engine integration (UI/UX Section 14)** — this is the milestone where the Engineer App becomes genuinely usable end-to-end | — |
| M6 | Platform Billing, Tenant Payment Settings (UI/UX Section 21) | — | — |
| M7 | — | — | **Full Portal build** (UI/UX Section 19) |
| M8 | Dashboards, Report Catalog (UI/UX Section 22) | — | — |

---

## 4. Database Migration Order

Follows Milestone order (Section 1) exactly, since Phase 4's own Database Dependency Register already encodes this sequence:

1. **M0:** Platform database (`tenant_company`, `platform_admin_user`, `platform_admin_tenant_access`, authored `role`/`permission`/`role_permission`) + per-tenant `app_user`/`user_role`/`auth_credential`/`user_session` + Module 1's `location`, `branch`, `customer`, `site`, `building`, `floor`, `room`, `rack`, `custom_attribute_definition`, `site_type_definition`.
2. **M1:** Module 12/15/13's tables, including the replicated `notification_event_type_definition` and `role`/`permission` copies (Phase 4 Section 15.1) — this is the first migration batch that exercises the platform→tenant replication pattern.
3. **M2:** Module 2–5's tables — `asset`, `asset_domain_definition`, `asset_domain_schema`, `asset_history_event`, `asset_document_link` (this last one's FK to `document` now resolves for real, since M1 already shipped `document`); Module 3's mapping tables including the `EXCLUDE` constraint on `rack_mapping`; Module 4's relationship tables; Module 5's ledger tables.
4. **M3:** Module 6–7's tables — including `asset.purchase_record_id`'s FK finally resolving against `purchase_order`.
5. **M4:** Module 8's tables *without* the `amc_contract_id` FK active on `service_ticket`/`asset` → Module 9's tables (`amc_contract`, `amc_covered_asset` with its own `EXCLUDE` constraint) → a follow-up migration adding the `amc_contract_id` FKs now that the target table exists — this is the literal database-level execution of M4's phased strategy, not just a code-level one.
6. **M5:** Module 10, 11 (`offline_action_queue`), 14, 17's tables.
7. **M6:** Module 18's platform-scope and tenant-scope tables, including `tenant_refund_record.approval_instance_id` resolving against Module 15 (already shipped in M1).
8. **M7:** Module 16's `portal_session` (its only table — everything else is a read/write scope over existing tables, not new schema).
9. **M8:** Module 19's `dashboard_layout`, `report_schedule`, `report_execution_log`.

Every migration is sequential and additive (Blueprint Section 21) — no migration in a later milestone ever rewrites an earlier one; a deferred FK (Section 5 below) is always a *new* migration adding a constraint, never an edit to the migration that created the column.

---

## 5. API Implementation Order

Mirrors Milestone order exactly (Section 1), since API Design's own module numbering already matches. One structural note carried from the Database Dependency Register: **any API operation whose response would include a not-yet-built module's data returns that field as absent/null until the dependency ships**, rather than the operation itself being deferred — e.g., Module 8's ticket operations exist from M4 onward, but a ticket's AMC-contract reference field simply doesn't resolve to anything until M4's follow-up migration lands, consistent with how the schema itself phases the same dependency.

---

## 6. Integration Checkpoints

A checkpoint is a point where multiple modules' pieces must work together, verified as a whole — not just individually passing tests.

| Checkpoint | After Milestone | What Gets Verified Together |
|---|---|---|
| IC-1: Identity & Access | M0 | Login → role/permission resolution → hierarchy CRUD respecting Branch-scoping, end to end, across backend and Back Office Flutter together |
| IC-2: Shared Backbone Round-Trip | M1 | A test business action (even a minimal one) successfully raises a notification through Module 12 and routes an approval through Module 15 — proving the "shared backbone" architecture actually works before 15+ modules come to depend on it |
| IC-3: Asset & Mapping Consistency | M2 | The `location` supertype pattern (Phase 4 Section 2.1) is exercised across Modules 2 and 3 together — an asset placed at a Rack correctly resolves through both its own detail view and the Rack Elevation view |
| IC-4: First End-to-End Transaction | M3 | A full Purchase-to-Stock-to-Sale cycle, exercising Modules 5, 6, 7, and the M1 backbones (approval on the PO, notification on GRN) together |
| IC-5: Service/AMC Phased Linkage | M4 (after the follow-up migration) | A ticket correctly links to an AMC contract, and the earlier-built ticket flow (pre-linkage) continues working unaffected — proving the phased strategy didn't leave a regression |
| IC-6: Offline Sync Loop | M5 | The Engineer App's full offline journey (SRS Module 11's own User Journey, UI/UX Section 14.3) — queue while offline, reconnect, ordered replay, conflict surfaced correctly if induced deliberately in test |
| IC-7: Payment Reconciliation | M6 | A tenant-level payment correctly updates an invoice's status (M3) and reconciles against Accounting (M5) |
| IC-8: Portal End-to-End | M7 | A customer raises a ticket via Portal → it appears identically in the internal Coordinator's queue (M4) → they pay an invoice via Portal → it reconciles (IC-7's flow, customer-initiated this time) |
| IC-9: Full Platform Reporting | M8 | A report/dashboard correctly aggregates data across every prior milestone's modules, respecting RBAC scoping throughout |

---

## 7. Testing Checkpoints

Directly executing the Blueprint's approved Testing Strategy (Section 19, Phase 7) — not a separate testing plan.

- **Per-module gate (every milestone):** unit tests (one per `BR-###`/`SRS-LOGIC-###`) and integration tests (one per API Design operation) for that milestone's modules must pass before merging to `develop` (Blueprint Section 18's branching model) — this is a hard gate, not a goal.
- **Per-checkpoint gate (Section 6 above):** the relevant End-to-End test(s), drawn directly from UI/UX's already-written User Journeys, must pass at each Integration Checkpoint.
- **Continuous, from M0 onward:** the multi-tenant isolation suite (Blueprint Section 19) runs at *every* checkpoint, not just once — given how architecturally central DB-per-tenant isolation is, this suite never gets a "we already checked that" pass.
- **M5-specific:** the dedicated offline-sync suite (Blueprint Section 19) runs exhaustively at IC-6, covering ordered replay, partial-failure recovery, and conflict detection as distinct, separately-verified scenarios.

---

## 8. Deployment Checkpoints

| Deployment | After | What's Deployed |
|---|---|---|
| DC-1: Internal Walking Skeleton | M1 | Foundation + shared backbones, deployed to an internal environment — proves the deployment pipeline itself (Blueprint Section 20) works before there's much to deploy |
| DC-2: Internal Alpha | M3 | Core asset/transactional modules — internal users can perform a real, if incomplete, business cycle |
| DC-3: SaaS Staging | M4 | First deployment to a SaaS-representative staging environment (not just internal), including a real tenant-provisioning exercise |
| DC-4: On-Premise Packaging Test | M4 (parallel to DC-3) | First production of an On-Premise deployable package (Blueprint Section 20's second pipeline) — verified to run genuinely air-gapped, per BRS Section 5.1, this early rather than discovered as a gap near GA |
| DC-5: Pilot/Beta | M6 | A limited real-tenant pilot, once Payment Gateway (money-handling) is in place |
| DC-6: Feature-Complete Release Candidate | M8 | All 19 modules present; hardening begins |
| DC-7: General Availability | M9 | Both SaaS and On-Premise pipelines produce a GA-tagged release |

---

## 9. Version Milestones

Following the Blueprint's semantic versioning strategy (Section 21):

| Version | Milestone | Meaning |
|---|---|---|
| v0.1.0 | M1 (DC-1) | Foundation + shared backbones — not yet usable for real business |
| v0.3.0 | M3 (DC-2) | First real end-to-end business cycle (Purchase→Sale) |
| v0.5.0 | M4 (DC-3/DC-4) | Service + AMC live; both deployment pipelines proven |
| v0.7.0 | M5 | Engineer App, CRM, AI, Accounting live |
| v0.8.0 | M6 (DC-5) | Payment Gateway live; pilot-ready |
| v0.9.0 | M7 | Customer Portal live |
| v0.9.5 | M8 (DC-6) | All 19 modules present — release candidate |
| v1.0.0 | M9 (DC-7) | General Availability |

---

## 10. Definition of Done

Defined once here, applied identically at **every** milestone in Section 1 — never restated or varied per milestone, consistent with the "avoid duplication" documentation standard that's applied since BRS.

A milestone is Done when, and only when, all of the following hold:

1. **Schema:** every table for the milestone's modules is migrated and present in a test environment (Section 4); any deferred FK from an earlier milestone that this milestone resolves has its follow-up migration applied and verified.
2. **Backend service layer:** every `BR-###` and `SRS-LOGIC-###` for the milestone's modules has a corresponding, passing unit test that cites that rule ID directly (Blueprint Section 22).
3. **Backend API layer:** every operation in the milestone's modules' API Design Operations sections has a corresponding, passing integration test, including its documented error categories (API Design Section 2.6).
4. **Flutter:** every screen in the milestone's modules' UI/UX Screen Inventory is implemented for every applicable target (Section 3, this document), with every documented state (Empty/Loading/Error/Success) actually reachable and verified, not just the happy path.
5. **Integration:** if this milestone concludes an Integration Checkpoint (Section 6), that checkpoint's cross-module scenario passes end-to-end.
6. **Testing:** the continuous multi-tenant isolation suite passes; if this is M5, the offline-sync suite passes exhaustively.
7. **Traceability intact:** every implemented rule, operation, and screen remains traceable to its frozen BRS/SRS/Database/API Design/UI-UX source (Blueprint Section 23) — nothing was implemented that doesn't trace back, and nothing frozen was silently reinterpreted during implementation.
8. **CI green, reviewed, merged:** the milestone's code has passed the full CI pipeline (Blueprint Section 20) and been through code review per the branching strategy (Blueprint Section 18) before being considered Done.
9. **No open Critical or High severity issues** in that milestone's own scope, mirroring the same audit standard applied at every design phase's freeze.

**A milestone is never partially Done.** Consistent with every prior phase's freeze discipline: a milestone either meets all nine criteria and is Done, or it isn't Done yet — there is no intermediate "mostly done" status carried forward into the next milestone's start.
