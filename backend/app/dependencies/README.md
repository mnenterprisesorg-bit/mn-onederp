# Dependencies (module-specific)

Populated at M1A (`identity.py`), M1B (`authentication.py`), and M1C
(`authorization.py` — `require_permission`/`require_role`/
`require_branch_access` dependency factories, FastAPI's idiomatic
equivalent of a "permission decorator"). M1C also split
`authentication.py`'s single `get_authentication_service` into three
tenant-resolution-specific variants (login/refresh/logout each resolve
tenant identity differently) — see that file's own module docstring.
