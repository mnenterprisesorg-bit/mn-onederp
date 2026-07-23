# Contributing to MN OneERP

Every contributor — human or AI — follows
[`docs/enterprise-architecture/09-coding-standards.md`](docs/enterprise-architecture/09-coding-standards.md)
without exception. That document is the engineering constitution; this
file is the practical on-ramp to it.

## Before you write any code

1. Read the relevant section(s) of the frozen Enterprise Architecture
   Package (`docs/enterprise-architecture/`) for whatever you're
   building. Every requirement, screen, API operation, and database
   entity is already specified there — implementation translates it,
   it doesn't invent it.
2. Check `docs/adr/` for any decision already made about *how* to
   implement, not just *what* to implement.
3. If something you need isn't covered by either — a genuine gap, not
   just something you haven't found yet — that's a Change Request, not a
   judgment call made silently in code. See "When something's missing"
   below.

## Workflow

- Branch from `develop`, name it `feature/module-N-<short-description>`
  (Development Blueprint Section 18).
- One logical change per commit; commit messages cite the specific
  `BR-###`/`SRS-FR-###`/`SRS-LOGIC-###` or module the change implements
  (Coding Standards Section 10).
- Open a PR against `develop`. CI must pass (lint, format, file-size
  limits, tests) before review.
- PRs are reviewed against the checklist in Coding Standards Section 11 —
  traceability, module isolation, size limits, naming, error handling,
  security, dependency injection, and "does this silently contradict any
  frozen spec."

## Code organization

Follow the module numbering established since the BRS
(`app/module_NN_<name>/` on the backend, `lib/features/module_NN_<name>/`
on the frontend) — see Development Blueprint Sections 3-4. Don't invent a
different organization for a new module; consistency across all 19
modules is itself part of the standard.

## When something's missing

If implementation reveals a genuine gap, contradiction, or infeasibility
in a frozen document, that's a Change Request — raised explicitly,
reviewed, and approved through the same process every prior change to a
frozen document has followed (see `docs/enterprise-architecture/04a-database-architecture-change-requests.md`
for a worked example). It is never a silent code-level workaround left
undocumented (Coding Standards Section 12).

## AI-assisted contributions

Held to the identical standard as human-written code — see Coding
Standards Section 12 in full. In short: cite the frozen spec section
being implemented, flag ambiguity with a `DECISION:` comment rather than
inventing business logic silently, never modify a frozen planning
document while generating code, and go through the same review checklist
as everyone else.
