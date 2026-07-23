# Services

Business logic layer. M1A: data-lifecycle orchestration for the five
Identity Foundation entities. M1B: `password.py`, `authentication.py`
(login/refresh/logout). M1C: `authorization.py` — RBAC/permission
evaluation. CR-008 (SEC-002 remediation): `password_policy.py`
(configurable strength validation) and `authentication.py` extended
with failed-login lockout, `set_password`/`change_password`. Framework-
agnostic throughout — no service file raises an HTTPException or
imports FastAPI; that translation happens at the dependency layer.

All other module services remain unbuilt.
