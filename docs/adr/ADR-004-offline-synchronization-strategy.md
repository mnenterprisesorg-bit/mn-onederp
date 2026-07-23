# ADR-004 — Offline Synchronization Strategy

**Status:** Accepted (frozen at SRS Module 11 / Development Blueprint
Section 11; engine skeleton implemented at Milestone M0)

## Context

BRS and SRS Module 11 require the Engineer Mobile App to be fully usable
with zero connectivity: queue actions locally, replay them in order on
reconnect, detect conflicts, and never silently overwrite business data
(BR-ENG-002). This needed both a specified *behavior* (already frozen in
SRS/API Design) and a concrete *engine* once actual Flutter code was
written.

## Decision

A single, reusable **`OfflineActionQueueEngine`** (`lib/core/sync/`),
generic across action types, implementing: an ordered local queue,
sequential replay that never blocks on a single failure, and a distinct
per-action outcome type — `SyncSuccess` / `SyncFailure` / `SyncConflict` —
with conflict modeled as its own case, not a failure.

## Alternatives Considered

- **Per-feature sync logic (each module implements its own offline queue
  if it needs one)** — rejected: Development Blueprint Section 11 was
  explicit that this must be "a single, reusable engine... not logic
  embedded in the Engineer App's feature code," specifically so any future
  offline-capable feature reuses it rather than reimplementing
  SRS-LOGIC-ENG-001/002 from scratch, with the risk of a subtly different
  (and wrong) reimplementation each time.
- **Last-write-wins conflict resolution** — rejected outright: directly
  contradicts BR-ENG-002 ("never silently overwriting business data").
  Not a live alternative under this project's frozen requirements, but
  recorded here because it's the default a naive sync implementation
  reaches for, and this ADR exists partly to make clear why that path was
  never taken.
- **Server-authoritative conflict resolution (server's version always
  wins)** — same rejection as last-write-wins, for the same BR-ENG-002
  reason: silently discarding the engineer's offline-captured work is
  exactly the failure mode the business rule prohibits.

## Consequences

- Any offline-capable feature (currently only the Engineer App is
  specified as one) depends on this one engine rather than building its
  own — enforced by Coding Standards Section 14 (module isolation: shared
  mechanism, not per-module reimplementation).
- The M0 skeleton's engine is generic and untyped as to action content
  (`payload` is `Map<String, dynamic>`, mirroring Phase 4's own
  `offline_action_queue.payload JSONB` design) — action-type-specific
  logic (check-in, photo-add, material-log, signature-capture,
  job-complete) is deliberately NOT in this engine; it belongs to Module
  11's own feature code once built.
- Local persistence (Drift/SQLite) is a declared dependency in the M0
  skeleton but no table schema exists yet — the engine currently operates
  on an in-memory list. Wiring it to durable local storage is required
  before this engine is genuinely offline-capable in a shipped build, and
  is explicitly not yet done.

## Future Review Criteria

Mandatory review once Module 11's actual feature code is built (Master
Implementation Roadmap Milestone M5): does the generic engine's outcome
model (`SyncSuccess`/`SyncFailure`/`SyncConflict`) hold up against the
five real action types, or does a real action type reveal a case this
generic model didn't anticipate? That's the first real test of this
engine's design, not this ADR's own reasoning alone.
