# ADR-001 — Riverpod State Management

**Status:** Accepted

## Context

Development Blueprint Section 8 (frozen, Phase 7) specified *requirements*
for Flutter state management without naming a specific package: state must
be testable independent of the UI layer, must support optimistic local
updates that reconcile on sync (the Engineer App's offline queue, Blueprint
Section 11), and must re-derive UI visibility reactively from the current
user's role/permission state (the "Hidden, not Disabled" principle, UI/UX
Design's frozen enterprise standard). A concrete package had to be chosen
once Milestone M0 moved from planning to actual buildable code.

## Decision

Use **Riverpod** (`flutter_riverpod`) as the state management and
dependency-injection layer across all three build targets (Back Office,
Engineer App, Customer Portal).

## Alternatives Considered

- **Provider** — Riverpod's predecessor; rejected because it depends on
  `BuildContext` for reads, which makes the "testable independent of UI"
  requirement (Blueprint Section 8) harder to satisfy cleanly — a unit test
  for a provider needs a widget tree in Provider, not in Riverpod.
- **Bloc** — a strong, disciplined pattern with good testability, but its
  event/state boilerplate per feature is heavier than this project's
  19-module scope comfortably justifies; Riverpod's provider composition
  gives similar testability with less ceremony per module.
- **GetX** — rejected: its service-locator style works against Coding
  Standards Section 13's dependency injection rule ("never reached from
  global/module-level mutable state") more than it supports it.

## Consequences

- Every module's Flutter feature (starting at Milestone M1) defines its
  state as Riverpod providers, composed from `lib/core/state/providers.dart`'s
  foundational providers (`apiClientProvider`, `authTokenProvider`).
- Testing a module's business-facing state requires no widget pump —
  providers are constructed and read directly in unit tests.
- Contributors need Riverpod familiarity; this is a real onboarding cost,
  accepted because the alternative (rolling a custom DI/state solution)
  costs more across 19 modules than the learning curve of one well-
  documented package.
- Code generation (`riverpod_generator`) was deliberately NOT adopted in
  the M0 skeleton — providers are hand-written — to keep the skeleton's
  build step simple; this can be revisited once the pattern proves out
  across a few real modules.

## Future Review Criteria

Revisit this decision if: (a) provider composition becomes unwieldy
past ~5 modules built on it (a concrete signal, not a vague feeling), or
(b) the offline-sync optimistic-update pattern (Blueprint Section 11)
proves awkward to express in Riverpod once Module 11's real feature code
is built at Milestone M5 — that's the first point this ADR's assumption
gets a real stress test.
