# MN OneERP — Development Blueprint

**Document Status:** APPROVED — FROZEN (Phase 7 Complete)
**Phase:** "Phase 7" per your framing — Complete
**Source of Truth:** Phase 1 Vision + Phase 2 BRS + Phase 3 SRS + Phase 4 Database Architecture + Phase 5 API Design + Phase 6 UI/UX Design (all Frozen). This document defines *how the team builds what's already fully specified* — it introduces no new business capability, no new data, no new operation, no new experience.

## Formal Phase 7 Declaration

> **Phase 7 (Development Blueprint) is COMPLETE.**
> **Phase 7 is APPROVED.**
> **Phase 7 is FROZEN.**

Final Architectural Decisions locked in: Customer Portal implemented as Flutter Web within the unified Flutter frontend (permanent enterprise standard). Module Dependency Order per the frozen Database Dependency Matrix approved, with Notification Engine and Approval Workflow Engine built early as foundation services. Service Management/AMC phased dependency strategy approved. Testing Strategy approved (Business Rules → Unit Tests, API Operations → Integration Tests, UI/UX User Journeys → End-to-End Tests). Zero Critical, zero High issues. No further architectural modifications without a formally approved Change Request.

---

## 0. Scope Boundary and Two Notes Before Starting

**Scope boundary**, same discipline as every phase before it: every section below describes *structure, strategy, and convention* — directory names and their purpose, patterns and their rationale — never actual code, actual file contents, actual SQL, or actual widget/route implementations. Where a "folder structure" is shown, it is names and one-line purposes only, exactly as Phase 4 showed table/column names without DDL.

**Note 1 — phase numbering:** this is a new planning artifact not present in the original 11-phase list (which went straight from UI/UX to Backend to Frontend). It functions as the bridge between Phases 4–6 (fully specified) and what were originally Phases 8–9 (Backend/Frontend implementation) — proceeding under your framing since it's clearly a deliberate, sensible addition, not a slip.

**Note 2 — one interpretation I'm making explicit rather than assuming:** SRS Module 16 states the Customer Portal is "responsive across desktop and mobile browsers (no native app required)," while Phase 1 fixed Flutter as *the* frontend framework. Flutter supports web as a build target, so this Blueprint treats the **Portal as a Flutter Web build** — same framework, same shared code, satisfying "no native app" without introducing a second frontend technology. If a separate, non-Flutter web stack was actually intended for the Portal, this changes Sections 3–4 meaningfully — flagging now rather than building on an unconfirmed assumption.

---

## 1. Overall Solution Architecture

Four logical layers, consistent with everything established since Phase 4:

- **Client layer:** three Flutter build targets sharing one codebase — Back-Office (desktop/tablet-first, per UI/UX's classification), Engineer App (mobile-first, offline-capable), Customer Portal (mobile-first, Flutter Web, online-only).
- **API layer:** FastAPI application implementing every operation from Phase 5's API Design, enforcing every validation layer from API Design Section 2.4, sitting behind Nginx (per Phase 1's fixed stack) for TLS termination and routing.
- **Business logic layer:** a service layer inside the backend implementing every `BR-###`/`SRS-LOGIC-###` rule — deliberately separated from the API/routing layer so business rules are testable independent of HTTP concerns (Section 6, Section 19).
- **Data layer:** PostgreSQL, one database per tenant plus one shared platform database (Phase 4 Section 1.1/Section 23), accessed only through the service layer — no direct database access from the API/routing layer.

**External integrations** (self-hosted AI service, Payment Gateway providers, Google Maps, Firebase, WhatsApp Business API, Email/SMTP) sit outside this core, accessed through dedicated integration modules in the backend — never called directly from client code, consistent with API Design's principle that clients only ever talk to MN OneERP's own API.

---

## 2. Repository Structure

**Recommendation: a single monorepo**, not separate backend/frontend repositories. Reasoning: API contract changes (Phase 5) routinely require synchronized backend and Flutter changes; a monorepo lets both move in one commit/PR/review, with CI validating both sides together — the coordination cost of multiple repos outweighs the benefit at this project's scale (a modular but single-product platform, not a marketplace of independent services).

Top-level structure: a `backend/` directory (Section 3), a `frontend/` directory (Section 4), a `shared/` directory (Section 5) for anything genuinely used by both, a `docs/` directory holding this entire phase sequence's frozen documents (BRS, SRS, Database Architecture, API Design, UI/UX, this Blueprint) as the living source of truth, and an `infra/` directory for deployment/CI configuration (Section 20) — kept separate from application code.

---

## 3. Backend Folder Structure

Organized in the same layered fashion as Section 1, with every business module mirroring the exact numbering used since BRS (Module 1 = Organization, through Module 19 = Reports) for direct traceability — a developer looking at `module_08_service/` knows immediately it corresponds to BRS Section 4.8, SRS Module 8, Phase 4 Section 11, API Design Section 12, UI/UX Section 11.

- **`app/core/`** — configuration loading (Section 15), security/authentication utilities (Section 9), shared dependencies (permission-checking, tenant-context resolution).
- **`app/platform/`** — the platform-scope concerns from Phase 4 Section 23: `tenant_company`, `platform_admin_user`, `platform_admin_tenant_access`, plus the authored (non-replicated) copies of `role`/`permission`/`role_permission`.
- **`app/foundation/`** — the Cross-Cutting Platform Foundation's tenant-scope pieces: `app_user`, `user_role`, `auth_credential`, `user_session` — built once, referenced by every module, never redefined per module (Section 22).
- **`app/module_01_organization/` through `app/module_19_reports/`** — one directory per BRS/SRS/Phase 4/API Design module, each internally structured identically:
  - `models/` — ORM representations of that module's Phase 4 tables.
  - `schemas/` — request/response shapes matching API Design's Resource Model (Section 2.2/module-specific Section 2).
  - `services/` — business logic, one function/class per `BR-###`/`SRS-LOGIC-###` rule, each citing its rule ID.
  - `routers/` — the API operations from that module's API Design Operations section, calling into `services/`, never directly into `models/`.
  - `tests/` — unit and integration tests for this module specifically (Section 19).
- **`app/integrations/`** — one subdirectory per external system (ai_provider, payment_providers, maps, firebase, whatsapp, email) — each behind an interface matching what SRS/API Design already specified (e.g., the AI Provider interface from SRS Module 14 Section 15.3), so a provider swap touches only its own subdirectory.
- **`app/shared_services/`** — genuinely cross-cutting backend services referenced by many modules: Notification Engine (Module 12) and Approval Workflow Engine (Module 15) live here conceptually even though they're numbered modules, because Phase 4's Dependency Matrix already established them as the platform's two true shared backbones (12 and 10 downstream consumers respectively) — flagged in code structure the same way it was flagged architecturally.

---

## 4. Flutter Folder Structure

One Flutter workspace, three build targets, mirroring the platform's own role/context split established in UI/UX (Section 1.15's classification):

- **`lib/core/`** — the typed API client (Section 10), shared state-management infrastructure (Section 8), the offline sync engine (Section 11, built once, used by any target that needs it), shared design primitives referenced across targets (per UI/UX's shared-component principle — Dynamic Field Renderer, Kanban board, timeline, confidence indicator — named once here, not redefined per feature).
- **`lib/features/module_01_organization/` through `lib/features/module_19_reports/`** — mirrors the backend's exact module numbering, each containing that module's screens (per UI/UX's Screen Inventory), state, and API integration — a developer moves between backend and frontend for the same module without any naming translation.
- **`lib/targets/back_office/`, `lib/targets/engineer_app/`, `lib/targets/customer_portal/`** — each target's entry point and navigation shell, composing only the `features/` modules relevant to it (per UI/UX's own module-to-context mapping: Engineer App composes Module 11 plus read-only slices of 1/2/8; Customer Portal composes Module 16 plus its own scoped views into 7/8/9; Back Office composes everything else).

---

## 5. Shared Libraries

- **Cross-backend-and-frontend:** the API contract itself — Phase 5's Resource Model, Operations, and Error Response categories are the single source of truth both sides implement against, ideally kept in sync via a generated or shared schema definition rather than hand-duplicated in both codebases (a concrete Phase 8 tooling decision, flagged here as a requirement, not resolved).
- **Within Flutter:** the offline sync engine (Section 11) is a standalone package within `lib/core/`, not duplicated logic inside Module 11's feature code — any future offline-capable feature reuses it rather than reimplementing SRS-LOGIC-ENG-001/002.
- **Within backend:** tenant-context resolution (which tenant database a request is scoped to) and permission-checking (Phase 4 Section 23's `role`/`user_role` evaluation) are shared utilities every module's routers depend on identically — never reimplemented per module.

---

## 6. Coding Standards

- Automated formatting and linting enforced in CI (Section 20) — not a matter of individual preference or manual review.
- Business logic lives in the service layer (Section 3), never in routers or Flutter widgets — a router/screen orchestrates and displays; it does not decide whether a lifecycle transition is valid.
- No magic values — every enum-like value (lifecycle statuses, payment statuses, etc.) is a named constant matching its Phase 4 CHECK constraint's allowed values exactly, so the database and the code can never silently drift apart.
- Every module's code structure matches Section 3/4 exactly — no module invents its own internal organization.

---

## 7. Naming Conventions

- **Backend (Python):** `snake_case` for files, functions, variables — matching Phase 4's table-naming convention (Section 1.8, Phase 4) so a table name and its corresponding model/file name are recognizable at a glance. `PascalCase` for classes. API resource/operation names match API Design's Resource Model terms exactly (Section 2.2) — never renamed or abbreviated differently in code than in the frozen documentation.
- **Frontend (Dart):** `camelCase` for variables/functions, `PascalCase` for classes, file names matching the feature/module they belong to.
- **Cross-cutting:** every business-rule-implementing function/method, in either codebase, includes its `BR-###`/`SRS-LOGIC-###` ID directly in its name or immediately-adjacent documentation (Section 22) — the traceability chain that's run through every phase since BRS extends all the way into the code itself.

---

## 8. State Management Strategy

Requirements-driven rather than a specific package name (Section 0's scope boundary):
- State must be testable independent of the UI layer — business/display logic in state, not scattered across screens.
- Must support **optimistic local updates that reconcile on sync** for the Engineer App — a queued offline action reflects in the UI immediately (Section 11), then reconciles (or flags conflict) once the server confirms, per SRS-LOGIC-ENG-002.
- Must **re-derive UI visibility reactively** from the current user's role/permission state (Phase 4 Section 23.5) — the "Hidden, not Disabled" principle (UI/UX's frozen standard) requires that a permission change is reflected in what's rendered, not just what's clickable.
- Must support the same state shape being consumed differently across the three build targets (Section 4) without duplicating the underlying data-fetching logic per target.

---

## 9. Authentication & Authorization Flow

- **Staff (Back Office, Engineer App):** JWT-based (Phase 1's fixed choice), issued on login against `app_user`/`auth_credential` (Phase 4 Section 23.2/23.6), carrying the user's resolved role/permission claims so the API layer can authorize without a database round-trip on every request.
- **Offline authentication (Engineer App):** a locally cached, time-limited session token (Phase 4 Section 23.7 `user_session`) that must re-validate on the next successful sync — cannot be used indefinitely offline, per SRS Module 11's own security requirement.
- **Customer (Portal):** a separately-scoped token tied to `customer` (Module 1), never carrying staff role/permission claims — structurally incapable of crossing into staff permission space, mirroring SRS-LOGIC-POR-001's scoping principle at the authentication layer itself, not just the query layer.
- Every API request, regardless of token type, resolves its tenant-database context from the token before any business logic runs (Section 5's shared tenant-context utility) — there is no code path that processes a request without first establishing which tenant's database it's scoped to.

---

## 10. API Integration Strategy

- Flutter consumes the backend exclusively through the typed API client (Section 4/5) — no feature code constructs raw HTTP calls independently.
- **API versioning:** URL-path versioned (e.g., a version segment ahead of the resource path), so On-Premise deployments that lag behind a SaaS release can still be served by an older API version without breaking their installed Flutter client — directly serving BRS's dual-deployment requirement (Section 5.1) at the API layer.
- Every error category from API Design's Error Response Model (Section 2.6) maps to exactly one client-side handling path, which in turn maps to exactly one UI/UX Error State (already fully specified per module) — the mapping is fixed platform-wide, not decided per screen.

---

## 11. Offline Synchronization Strategy

Implements SRS Module 11 and API Design Section 15 as a single, reusable engine (Section 5) rather than logic embedded in the Engineer App's feature code:
- Local action queue, ordered by client-generated sequence number.
- Replay on reconnect, one action at a time, in order — a failure on action N never blocks 1 through N−1 from having already committed (SRS-LOGIC-ENG-001).
- Conflict detection via version comparison (SRS-LOGIC-ENG-002) — never resolved by simply taking the latest write; both versions surface for manual resolution, per the frozen BR-ENG-002 principle.
- The same engine is available to any future offline-capable feature without reimplementation — a structural guarantee, not just a convention.

---

## 12. File & Media Storage Strategy

Storage is accessed through an interface, never a hardcoded backend, directly implementing Phase 4/SRS Module 13's design: cloud object storage for SaaS tenants, local filesystem storage for On-Premise tenants (BRS Section 5.1's no-cloud-dependency requirement) — the **same application code** runs against either, with the storage backend resolved from deployment configuration (Section 15), never a code branch checking "if SaaS then... else...".

---

## 13. Logging & Audit Strategy

Two genuinely separate concerns, never conflated:
- **Technical/operational logging** — errors, performance, request tracing — structured and queryable, correlated to a request ID, tenant, and actor where available, used for debugging and system health, not a business record.
- **Business audit trail** — Phase 4's Tier 1/2/3 audit columns and Tier 3 history tables (`asset_history_event`, `ticket_history_event`, etc.) — this *is* a business record, permanent and soft-delete-only, exactly as already specified; the application layer's only job is to populate it correctly and completely, never to substitute technical logging for it or vice versa.

---

## 14. Error Handling Strategy

- Input/business/permission validation failures (API Design Section 2.4) are expected, routine outcomes — handled explicitly, mapped to a defined category (Section 2.6), never treated as exceptional.
- Genuinely unexpected exceptions are caught at a single top-level boundary in the backend, logged internally with full detail (Section 13), and returned to the client as a generic message with a traceable reference ID — **internal details (stack traces, database errors, file paths) are never exposed to any client**, regardless of role, consistent with standard security practice and never contradicted anywhere in this project's frozen documents.
- Every error the backend can produce has a corresponding, already-specified UI treatment (UI/UX's per-module Error States) — no error category exists in the API without a defined client-side response.

---

## 15. Configuration & Environment Management

- Deployment-mode-specific behavior (SaaS vs. On-Premise) is entirely configuration-driven — environment variables/config files select the storage backend (Section 12), whether online payment is available (BR-PAY-001), and platform-vs-on-premise integration availability — **the same compiled/packaged application runs in both modes**, satisfying BRS's explicit "without changing application code" requirement at the build/deployment level, not just the design level.
- Secrets (payment provider credentials, database connections) are never embedded in code or plain configuration files — referenced via the same "opaque reference to a secrets-management mechanism" pattern already established in Phase 4 (`encrypted_credentials_ref`), with the actual secrets-management tooling choice deferred to Phase 8 implementation.

---

## 16. Module Dependency Order

Derived directly from Phase 4's own Dependency Matrix (Section 16, Phase 2 BRS / carried through Phase 4/5), not re-derived from scratch:

1. **Foundation:** Cross-Cutting Platform Foundation (`app_user`/`role`/`permission`/auth) + Module 1 (Organization) — everything else depends on these.
2. **Shared backbones, built early precisely because Phase 4 identified them as the most-depended-upon modules:** Module 12 (Notification Engine, 12 downstream consumers) and Module 15 (Approval Workflow Engine, 10 downstream consumers), plus Module 13 (Document Management, referenced by nearly every module for attachments).
3. **Core asset/location layer:** Module 2 (Asset Management), Module 3 (Digital Mapping), Module 4 (Asset Relationships), Module 5 (Inventory).
4. **Transactional modules:** Module 6 (Purchase), Module 7 (Sales/Billing).
5. **Service and coverage layer:** Module 8 (Service Management) and Module 9 (AMC) — **flagged as a genuine near-circular dependency** (AMC-covered assets generate service tickets; tickets can reference AMC contracts) — resolved the same way Phase 4 resolved forward references: build Module 8's core ticket engine first without the AMC linkage active, add the linkage once Module 9 exists, exactly mirroring the Database Dependency Register's own Pending → Implemented pattern.
6. Module 10 (CRM), Module 11 (Engineer Mobile App — depends on 2 and 8 existing first), Module 14 (AI Module), Module 17 (Accounting).
7. Module 18 (Payment Gateway) — depends on 15 (Approval, for refunds) and 17 (Accounting, for reconciliation) already existing.
8. Module 16 (Customer Portal) — depends on 7, 8, 9, 18 already existing, since it's a scoped view over all of them.
9. **Terminus:** Module 19 (Reports & Dashboard) — depends on everything, built last by design (it's a read-only aggregator, per its own API Design/UI/UX characterization).

---

## 17. Development Sequence

Within each module, in the order Section 16 determines *which* module is next:
1. Confirm the module's Phase 4 schema is provisioned (migration applied, Section 12/Phase 4's versioning approach).
2. Implement the service layer — one unit per `BR-###`/`SRS-LOGIC-###`, each independently testable (Section 19) before any API surface exists.
3. Implement the API routers per that module's API Design Operations section, calling only into the service layer.
4. Implement the Flutter feature — API integration, state (Section 8), screens per UI/UX's already-frozen specification.
5. Integration and end-to-end tests (Section 19) using UI/UX's own User Journeys as the test scenarios.

This is a **vertical slice per module**, not a horizontal "all backends then all frontends" approach — each module reaches a genuinely working, tested state before the next one starts, consistent with the module-by-module calibration discipline used throughout every design phase.

---

## 18. Git Branching Strategy

A structured, GitFlow-adjacent model, chosen for an enterprise product needing stable releases alongside ongoing module-by-module development and occasional hotfixes:
- `main` — always production-stable, tagged per release (Section 21).
- `develop` — integration branch where completed modules (Section 16/17) land.
- `feature/module-N-<name>` branches — one per module (or a well-scoped piece of one), merged to `develop` only once that module's own tests (Section 19) pass.
- `release/*` branches — cut from `develop` for release stabilization.
- `hotfix/*` branches — cut from `main` for urgent production fixes, merged back to both `main` and `develop`.

---

## 19. Testing Strategy

Four layers, each with a concrete source for its test cases rather than invented from scratch:
- **Unit tests** — one per `BR-###`/`SRS-LOGIC-###` business rule (Section 3's service layer), directly citing the rule ID it verifies — every business rule in the frozen BRS/SRS has a findable, corresponding test.
- **Integration tests** — one per API Design operation (Section 5/varies, per module), verifying the full request-validation-response cycle including the Error Response Model categories.
- **End-to-end tests** — one per UI/UX User Journey (already fully specified per module, Section 3) — these are directly reusable as E2E scenarios without re-authoring them.
- **Cross-cutting suites:** a dedicated **multi-tenant isolation** suite (verifying no request can ever cross a tenant-database boundary, given how central that guarantee is architecturally) and a dedicated **offline sync** suite (covering SRS-LOGIC-ENG-001/002's ordered-replay and conflict-detection behavior specifically, given its complexity).

---

## 20. CI/CD & Deployment Strategy

- Every PR: automated lint, format-check, and the full unit/integration test suite (Section 19) — no merge without passing.
- Merge to `develop`/`main`: automated build of backend container images and Flutter build artifacts per target (Section 4).
- **Two distinct deployment pipelines**, reflecting BRS's dual-deployment model from Phase 1 onward: a **SaaS pipeline** deploying automatically to MN OneERP's own shared infrastructure, and an **On-Premise pipeline** producing a self-contained deployable package (per Phase 4 Section 5.1's air-gapped requirement) for a client to install on their own infrastructure — not a shared pipeline with a branch, two genuinely separate delivery paths for two genuinely separate deployment realities.

---

## 21. Versioning Strategy

- **Platform version:** semantic versioning (major.minor.patch) for overall releases.
- **API version:** URL-path versioned (Section 10), incremented only on breaking changes — additive changes (a new optional field, a new operation) don't require a version bump, protecting On-Premise clients running an older Flutter build against a newer API version wherever compatible.
- **Database schema version:** the sequential migration-ledger approach already established in Phase 4 (Section 1.10) — every schema change is a new, sequential migration, never a retroactive edit to an already-released one.

---

## 22. Coding Guidelines for Future Contributors

- Every business-rule implementation cites its `BR-###`/`SRS-LOGIC-###`/`SRS-FR-###` ID (Section 7) — the single practice that keeps the entire six-phase traceability chain (BRS → SRS → Database → API → UI/UX → code) intact all the way into the actual codebase, not just the documentation.
- New modules follow Section 3/4's structure exactly — no module reinvents its own organization.
- No direct database access outside the service/repository layer (Section 1) — a router or a Flutter screen never queries the database directly.
- No business logic in Flutter — the backend is the single, authoritative source of business rule enforcement (API Design Section 2.1's own principle, carried into this Blueprint as a coding-level rule, not just an architectural one); Flutter reflects and requests, it does not decide.
- Any deviation from a frozen phase's specification (BRS/SRS/Database/API/UI-UX) found during implementation is a signal to raise a Change Request — never a silent code-level workaround that leaves the documentation wrong.

---

## 23. Traceability to Frozen Vision, BRS, SRS, Database, API, and UI/UX

| Blueprint Section | Derived From |
|---|---|
| Module folder structure (3, 4) | The consistent module numbering used since BRS Section 4, preserved through SRS, Phase 4, API Design, and UI/UX without renumbering |
| Module Dependency Order (16) | Phase 4/BRS Section 16's Cross-Module Dependency Matrix — Notification Engine and Approval Workflow Engine's "most downstream consumers" finding directly drives their early build position |
| Authentication & Authorization (9) | Phase 4 Section 23's Cross-Cutting Platform Foundation entities and relationships |
| Offline Synchronization (11) | SRS Module 11 and API Design Section 15, verbatim in strategy, not reinterpreted |
| File & Media Storage (12) | SRS Module 13 and BRS Section 5.1's On-Premise no-cloud-dependency requirement |
| Error Handling (14) | API Design Section 2.6's Error Response Model, mapped one-to-one to UI/UX's per-module Error States |
| State Management requirements (8) | UI/UX's Role-Based Visibility ("Hidden, not Disabled") and Offline Behaviour sections, per module |
| Testing Strategy (19) | BRS/SRS Business Rules (unit tests), API Design Operations (integration tests), UI/UX User Journeys (E2E tests) — reused directly, not re-authored |
| CI/CD dual pipelines (20) | BRS's dual-deployment (SaaS/On-Premise) requirement, present since Phase 1 |

This Blueprint introduces no capability, rule, screen, or data element beyond what Phases 1–6 already froze — every section above is a *build strategy* for something already fully specified.
