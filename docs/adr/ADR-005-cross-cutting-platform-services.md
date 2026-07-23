# ADR-005 — Cross-Cutting Platform Services

**Status:** Accepted (frozen at Phase 4 Section 23 / Development Blueprint
Section 16 / Master Implementation Roadmap Section 1)

## Context

Phase 4's Database Dependency Matrix found that two modules — Notification
Engine (Module 12) and Approval Workflow Engine (Module 15) — are
referenced by more downstream modules (12 and 10, respectively) than any
other. Identity/access entities (`app_user`, `role`, `permission`) are
referenced by literally every module's audit columns. Build order had to
account for this, or every early module would either stub these
dependencies or block on them arriving out of order.

## Decision

Build the **Cross-Cutting Platform Foundation** (identity/access) and the
two **shared backbone modules** (Notification Engine, Approval Workflow
Engine, plus Document Management) *before* any ordinary business module,
as Milestones M0 and M1 respectively (Master Implementation Roadmap
Section 1) — not interleaved with business modules, and not deferred
until something else needs them.

## Alternatives Considered

- **Build modules in their BRS/SRS numbering order (Module 1, 2, 3...)**
  — rejected: Module 12 (Notification) and Module 15 (Approval) are deep
  in the numbering but have the *most* downstream dependents; building
  numerically would mean 11 modules built before their most-depended-upon
  shared service exists, each one either stubbing notifications/approvals
  or leaving them unimplemented until Module 12/15's turn.
- **Build shared services on-demand, the first time a module needs one**
  — rejected: this front-loads architectural risk onto whichever module
  happens to be first to need (say) the Approval Workflow Engine — that
  module's own development would be blocked building infrastructure that
  isn't really its concern, and the shared service would end up shaped by
  one module's specific needs rather than designed generically upfront
  (which Phase 4/API Design already did correctly).
- **Stub the shared services (fake notification send, fake approval
  auto-approve) and build real ones later** — rejected: stubs create a
  false sense of a working system; a module "integrated" with a stub
  approval engine hasn't actually validated its own approval-gated
  business rules (e.g., BR-SVC-001's approval-gated ticket closure) at all
  — the validation the Integration Checkpoints (Master Implementation
  Roadmap Section 6) exist to provide would be meaningless against stubs.

## Consequences

- Milestones M0-M1 produce no ordinary business-facing functionality by
  themselves — this is explicit and expected (Roadmap's own Deployment
  Checkpoint DC-1, "Internal Walking Skeleton," is framed exactly this
  way: proving the foundation works, not delivering a business feature).
- Every business module from M2 onward can genuinely integrate with real
  Notification/Approval/Document services from day one, rather than
  integrating with a stub and reworking that integration later.
- IC-2 (Integration Checkpoint, Roadmap Section 6) exists specifically to
  prove this decision pays off: "a test business action successfully
  raises a notification through Module 12 and routes an approval through
  Module 15 — proving the shared backbone architecture actually works
  before 15+ modules come to depend on it."

## Future Review Criteria

Revisit only if a future module (post-M1) is found to need a shared
service that isn't Notification, Approval, Document Management, or the
identity/access Foundation — i.e., if Phase 4's own Dependency Matrix
turns out to have missed a third genuinely cross-cutting backbone. No
such gap is known as of this ADR; this is a placeholder criterion, not a
known issue.
