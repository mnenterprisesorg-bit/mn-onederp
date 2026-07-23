# Security Policy

## Reporting a Vulnerability

**Do not open a public GitHub issue for a security vulnerability.**

Report it privately to the project maintainers. Until a dedicated
security contact address is established, use GitHub's private vulnerability
reporting feature on this repository (Security tab → "Report a
vulnerability") rather than a public issue, discussion, or PR.

Include: what you found, how to reproduce it, and its potential impact.
You'll receive an acknowledgment; fixes are prioritized by severity.

## Architectural Security Guarantees

These are load-bearing, not aspirational — see the cited sections for the
full reasoning.

- **Tenant isolation is structural, not conventional.** Every tenant's
  data lives in its own database (`docs/adr/ADR-002-database-per-tenant.md`).
  Every database query is required to go through the shared tenant-
  context utility (`docs/enterprise-architecture/09-coding-standards.md`
  Section 9, `docs/adr/ADR-003-tenant-context-resolution.md`) — there is
  no sanctioned code path that constructs a cross-tenant query.
- **No secret ever appears in code, comments, commit history, or logs**
  (Coding Standards Section 9) — only opaque references to a secrets-
  management mechanism. If you find a committed secret, report it as a
  vulnerability, not a code-style issue — it may need rotation, not just
  removal.
- **The API never trusts client-side validation** (Coding Standards
  Section 9, API Design Section 2.4) — every input is revalidated
  server-side regardless of what the Flutter client already checked.
- **Internal error detail is never exposed to any client** (Coding
  Standards Section 7) — stack traces, database errors, and file paths
  stay server-side, logged with a reference ID a client can cite when
  reporting an issue, never returned directly.

## Current Status

This repository is at Milestone M0 (framework scaffolding) — no business
data, no real tenant databases, no production deployment exists yet. Two
explicitly-marked TODOs in the current codebase
(`backend/app/db/tenant_context.py`, `backend/app/core/security.py`) mean
the *current* skeleton's tenant identification is a placeholder (a
client-supplied header, not a verified claim) and must not be treated as
production-secure until the Cross-Cutting Platform Foundation milestone
closes both. This is documented, not hidden — see
`docs/adr/ADR-003-tenant-context-resolution.md`'s Consequences section.

## Supported Versions

No versioned release exists yet (pre-v0.1.0, per
`docs/enterprise-architecture/08-master-implementation-roadmap.md`
Section 9). This section will be populated at the first tagged release.
