# MN OneERP — Enterprise Coding Standards & AI Code Generation Rules

**Document Status:** APPROVED — FROZEN
**Purpose:** The permanent coding constitution for the entire project — binding on every contributor, human or AI, for every line of code written from this point forward.
**Source of Truth:** All eight frozen planning documents (Vision → BRS → SRS → Database Design → API Design → UI/UX → Development Blueprint → Master Implementation Roadmap). This document adds no new architecture — it makes the Development Blueprint's Sections 6, 7, and 22 concrete and enforceable, with real numbers and real gates.

## Formal Declaration

> **Phase 9 (Enterprise Coding Standards & AI Code Generation Rules) is COMPLETE.**
> **Phase 9 is APPROVED.**
> **Phase 9 is FROZEN.**

This document is the permanent engineering constitution for MN OneERP. Tenant Context Enforcement stands as the highest-priority security rule. AI Code Generation Constraints, Module Isolation (aligned to BR-CORE-001), and the three-point rule enforcement model (CI / Code Review / Change Request) are all approved as binding. Zero Critical, zero High issues.

**Enterprise Architecture is now COMPLETE.** All nine planning artifacts are frozen — Vision, BRS, SRS, Database Design, API Design, UI/UX Design, Development Blueprint, Master Implementation Roadmap, and this document. No further architectural or documentation modifications are permitted except through the formal Change Request process. The project is authorized to begin implementation.

---

## 1. Folder Ownership Rules

- Every module folder (`app/module_NN_name/` and `lib/features/module_NN_name/`, per Blueprint Sections 3–4) **owns** its own `models/`, `schemas/`, `services/`, `routers/`, `tests/` — exclusively. No other module's code may import from another module's `models/` or `services/` internals.
- **Cross-module interaction happens only through the target module's own public service interface** — never its models, never its routers directly, never a shared database session used to reach into another module's tables by hand. This is the same "internal mechanics never surface" principle enforced since BRS/SRS/Phase 4/API Design, generalized from data/API boundaries to module-to-module code boundaries.
- `app/foundation/`, `app/platform/`, and the two Shared Backbones (`module_12_notification/`, `module_15_approval/`) are the only folders every other module may depend on without restriction — everything else follows the Module Dependency Order (Roadmap Section 1) and must not introduce a new circular dependency beyond the one already explicitly phased (Service ↔ AMC).
- `app/integrations/` folders (AI provider, payment providers, Maps, Firebase, WhatsApp, Email) are owned exclusively by the module that's their primary consumer for configuration, but callable by any module needing them through a defined interface — never duplicated per module.
- No folder outside `docs/` may contain a copy, paraphrase, or "cheat sheet" of a frozen specification — the frozen documents are the only source of truth; code cites them by ID (Section 5), it does not restate them.

---

## 2. Maximum File Length

- **Backend (Python):** 400 lines per file, including imports and blank lines. A `services/` file approaching this limit is a signal that the module's business logic covers more than one cohesive responsibility (Section 13) and should be split — e.g., `services/branch_service.py` and `services/hierarchy_service.py` instead of one `services/organization_service.py` carrying both.
- **Flutter (Dart):** 300 lines per file. Screens exceeding this are split into the screen itself plus extracted, named sub-components — never left as one long build method.
- **Test files** are exempt from this limit (a module's full test suite for a `BR-###` set may legitimately run long), but individual test functions still follow Section 3's per-function limit.
- A file over the limit blocks PR approval (Section 10) until split — this is a hard gate, not a guideline.

---

## 3. Maximum Function Length

- **40 lines per function/method** (backend and Flutter alike), excluding its docstring/comment header (Section 5).
- A function implementing one `BR-###`/`SRS-LOGIC-###` rule that needs more than 40 lines is a signal the rule itself has sub-steps that deserve their own named helper functions — the top-level function should read as a clear sequence of named steps, not a long unbroken block.
- Flutter `build()` methods follow the same limit — complex screens are composed from smaller, separately-defined widgets (still respecting Section 0's earlier prohibition on writing actual widget code in *planning* documents; this rule governs the *implementation* phase that follows this document).

---

## 4. Maximum Class Responsibility

Single Responsibility, enforced concretely, not left as an abstract principle:
- One service class handles one cohesive group of business rules within a module — not one class per module regardless of size. A module whose business rules span genuinely distinct concerns (e.g., Module 8's ticket lifecycle vs. its SLA-timer mechanics) gets separate service classes, composed together, rather than one large class.
- A router file exposes one resource's operations (per API Design's Resource Model) — not multiple unrelated resources sharing a file for convenience.
- A repository/data-access class handles queries for one entity (or one small, genuinely inseparable cluster, like `site`/`building`/`floor`/`room`/`rack` sharing the `location` supertype pattern) — never a generic "do anything to the database" class.
- **Test for this rule:** if a class's name needs "and" to describe what it does, it has more than one responsibility.

---

## 5. Commenting Standards

- **Every function implementing a business rule cites its exact ID** (`BR-###`, `SRS-LOGIC-###`, or `SRS-FR-###`) in its docstring/header comment, plus a one-line plain-language restatement of what it enforces — this is the single practice that keeps the six-phase traceability chain (Blueprint Section 23) alive inside the actual codebase, not just the documentation.
- **Every module's entry point** (its `__init__` or main service file) carries a header comment naming exactly which BRS section, SRS module, Phase 4 section, API Design section, and UI/UX section it implements — the same cross-reference table already built once in the Blueprint (Section 23), restated at the point of use rather than requiring a developer to go look it up separately.
- Comments explain **why a rule exists or what it protects against**, not what the code already makes obvious line-by-line — a comment restating `i += 1` as "increment i" is not acceptable; a comment explaining *why* an exclusion constraint prevents a specific overlap scenario is.
- Any place where a frozen specification was genuinely silent or ambiguous and an implementation decision had to be made gets a `# DECISION:` comment explaining the choice and pointing to the Change Request (if one was raised) or flagging that one is needed — never a silent judgment call left undocumented.

---

## 6. Naming Conventions

Restates and makes binding the Development Blueprint's Section 7, with zero tolerance for drift:
- **Backend:** `snake_case` files/functions/variables, `PascalCase` classes — matching Phase 4's table-naming convention exactly, so `app_user` (table) → `app_user.py` (model file) → `AppUser` (class) is always predictable, never guessed.
- **Flutter:** `camelCase` variables/functions, `PascalCase` classes, file names matching their feature.
- **Every name uses the exact terminology already established in the frozen documents** — a concept called "Lifecycle Transition" since SRS Module 2 is never renamed "Status Change" or "Update State" in code. Inventing new terminology at implementation time is treated as a naming violation, not a stylistic choice.
- No abbreviations beyond what BRS/SRS themselves already use (e.g., "AMC" is fine, since BRS uses it throughout; inventing a further-abbreviated internal short form is not).

---

## 7. Error Handling Standards

- Every raised exception in the backend maps to exactly one of API Design's defined error categories (Section 2.6: input validation, permission, not-found, business-rule conflict) — a new, uncategorized exception type is not introduced without updating the frozen Error Response Model first (a Change Request), never invented ad hoc mid-implementation.
- **No bare `except:` / catch-all suppression, anywhere.** Every caught exception is either handled meaningfully (translated to a defined error category) or re-raised — never silently swallowed.
- Exactly one top-level exception boundary per application (Blueprint Section 14) catches genuinely unexpected exceptions, logs them fully (Section 8), and returns a generic client-facing message with a traceable reference ID — internal detail (stack traces, database errors, file paths) is never returned to any client, checked explicitly in code review (Section 10).
- Every business-rule violation's error message states which rule was violated in terms a caller (or the UI built against it) can act on — matching the specific UI/UX Error State already designed for it, never a generic "operation failed."

---

## 8. Logging Standards

- Distinct from the business audit trail (Phase 4's Tier 1/2/3 columns and history tables) — technical/operational logs are never a substitute for, or confused with, the actual audit record.
- Every mutating operation logs at minimum: actor, tenant, module/operation, outcome, timestamp — structured (not free-text), queryable, and correlated to a request ID.
- Log levels used consistently: `ERROR` only for genuine, unexpected failures; a routine validation rejection (a caller sending a duplicate name) is `INFO` or below, never `ERROR` — reserving `ERROR` for things that actually need attention.
- **Never logged, at any level, under any circumstance:** passwords, full payment credentials (masked references only, per BR-PAY-004), unmasked government/financial identifiers, or any data category the frozen Privacy/Security sections restrict — logging is not exempt from the same data-handling rules the application itself follows.

---

## 9. Security Rules

- Every database query is constructed through the shared tenant-context utility (Blueprint Section 5/9) — there is no code path, anywhere, that could construct a query without an established tenant scope. This is the single most important rule in this document, given how architecturally central DB-per-tenant isolation is.
- Every API operation's authorization check runs **first**, before any business logic executes — an unauthorized caller never reaches far enough into a function to learn anything about what it would have done.
- No secret (API keys, database credentials, payment provider credentials) ever appears in code, comments, commit history, or logs — only opaque references to a secrets-management mechanism (Phase 4's `encrypted_credentials_ref` pattern), consistent since Phase 4.
- All queries are parameterized (ORM-enforced by default; any raw query is treated as a code-review red flag requiring explicit justification).
- Every input is validated server-side regardless of what client-side validation the Flutter app already performed — the frozen principle (API Design Section 2.4) that the API never trusts the client is absolute, with zero exceptions for "trusted" internal clients.

---

## 10. Git Commit Standards

- Every commit message references the specific `BR-###`/`SRS-FR-###`/`SRS-LOGIC-###` or Module number it implements — a commit implementing no traceable rule is a signal it's doing something outside the frozen scope, which should not happen without a Change Request.
- One logical change per commit — no grab-bag "misc fixes" commits mixing unrelated concerns, since traceability (the point above) becomes impossible to verify otherwise.
- No direct pushes to `develop` or `main` — every change arrives via a reviewed PR (Blueprint Section 18), full stop.
- A commit that touches more than one module's folder is treated as a review flag (Section 1's isolation principle) unless it's a genuinely cross-cutting foundation/backbone change, which itself should be rare after M1 (Roadmap Section 1).

---

## 11. Code Review Checklist

Applied identically to every PR, human-authored or AI-generated (Section 12) — no PR merges without every item checked:

1. **Traceability:** does every new function/endpoint/screen cite the specific frozen ID it implements?
2. **Tests present:** unit test(s) citing the rule ID, integration test(s) citing the API operation, present and passing?
3. **Module isolation:** no direct access to another module's `models/`/internals — only its public service interface?
4. **Size limits:** no file over 400/300 lines (Section 2), no function over 40 lines (Section 3)?
5. **Naming:** matches frozen documentation terminology exactly (Section 6)?
6. **Error handling:** every new exception maps to a defined category (Section 7), no bare `except`?
7. **Logging:** no sensitive data logged (Section 8)?
8. **Security:** tenant-context utility used for every query; authorization checked first; no secrets present (Section 9)?
9. **Dependency injection:** dependencies passed in, not self-instantiated or reached from global state (Section 15)?
10. **No documentation drift:** does this PR silently contradict any frozen spec? (If yes: stop, raise a Change Request — do not merge a silent reinterpretation.)

---

## 12. AI Generation Constraints

Specific to AI-assisted or AI-generated code (Claude Code or equivalent), given this entire project's own planning process has been AI-assisted end to end — the same rigor applies to the code as applied to the documents:

- AI-generated code must cite the exact frozen specification section it implements in its generation prompt/context and in the resulting code's comments (Section 5) — generation without a specific, named source section is not permitted.
- **AI must never invent business logic beyond what's frozen.** Where a frozen spec is genuinely silent or ambiguous on an implementation-level detail, AI-generated code flags it explicitly (a `# DECISION:` comment, Section 5, or an equivalent surfaced question) rather than silently deciding and moving on — mirroring exactly how this entire planning process has handled every ambiguity across eight phases.
- AI-generated code is **never exempt** from the Code Review Checklist (Section 11) — it is reviewed with the same rigor as human-written code, by a human reviewer, before merge.
- AI must never modify any of the eight frozen planning documents while generating application code. If implementation reveals a genuine gap, contradiction, or infeasibility in a frozen document, that becomes a Change Request against that document — raised explicitly, reviewed, and approved through the same process every other change to a frozen document has followed — never a silent code-level workaround left undocumented.
- AI-generated commit messages and PR descriptions follow Section 10/11 identically — no different standard for AI-authored work.

---

## 13. Dependency Injection Rules

- Services receive their dependencies (database session, other services they call, configuration) via constructor or parameter injection — **never self-instantiated internally, never reached from global/module-level mutable state.**
- This is what keeps the service layer testable independent of the framework (Blueprint Section 1/6) — a service's unit test constructs it with test doubles for its dependencies, never needing a running database or API server to verify one `BR-###` rule.
- A service depending on another module's service (Section 1's cross-module rule) receives that dependency injected too — it does not import and instantiate the other module's service class directly inside its own code.
- Flutter state/view-model layers follow the same principle: a screen's state depends on injected API-client/repository instances, never constructs its own directly, for the same testability reason.

---

## 14. Module Isolation Rules

The concrete enforcement mechanism behind Section 1, restated as a standalone, non-negotiable rule set given its importance:

1. A module may call another module's **public service interface** — never its models, routers, or database tables directly.
2. The only modules every other module may depend on without following the Module Dependency Order are the Cross-Cutting Platform Foundation and the two Shared Backbones (Notification Engine, Approval Workflow Engine) — everything else respects the order in Roadmap Section 1.
3. No new circular dependency may be introduced beyond the one already explicitly phased and resolved (Service ↔ AMC, Roadmap Section 1/M4) — if implementation reveals what looks like a new circular need, that's a Change Request against the Development Blueprint, not a workaround.
4. A module's tests never require another module's database tables to be populated beyond what that module's own public service interface would provide — if a test needs to reach into another module's internals to set up its scenario, that's a sign the interface boundary is wrong, not that the test should bypass it.
5. Deleting or disabling a module (per BRS's modular/plugin-based architecture, BR-CORE-001) must never break another module's ability to start up or serve its own unrelated requests — module isolation is what makes per-tenant module toggling actually work, not just a code-organization preference.

---

## 15. Enforcement

Every rule above is enforced at one of three points, never left to individual discretion:
- **Automated (CI, Blueprint Section 20):** file/function length limits, formatting, linting, naming-pattern checks where mechanically detectable, test presence and passage.
- **Code review (Section 11):** traceability, module isolation, dependency injection, security checklist items — anything requiring human (or AI-reviewer) judgment against the frozen specifications.
- **Change Request process:** anything this document's rules would otherwise block but which reveals a genuine gap in a frozen document — never resolved by quietly breaking a rule instead.

---

## 16. Status

**FROZEN.** This was the last planning artifact before implementation. All nine phases of MN OneERP's enterprise architecture are now complete and frozen. No application source code has been generated under this document. Implementation begins at Milestone M0 (Master Implementation Roadmap Section 1) only once explicitly directed.
