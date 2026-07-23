# Models

SQLAlchemy ORM models. Populated at Milestone M1A (Identity Foundation)
with `app_user`, `role`, `permission`, `role_permission`, `user_role`;
extended at Milestone M1B (Authentication Foundation) with
`auth_credential` and `user_session` — the two Cross-Cutting Foundation
entities deliberately deferred from M1A, now completing the set (Phase 4
Section 23's full nine cross-cutting entities, minus the platform-scope
ones still reserved for `app/platform/`).

`mixins.py` holds the shared Tier 1 audit-column mixin. `user_session`
deliberately does NOT use it — see its own docstring for why.

All other entity models (Modules 1-19) remain unbuilt — added module by
module per Master Implementation Roadmap Section 3.
