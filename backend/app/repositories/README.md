# Repositories

Data-access layer. `base.py` (M1A) holds generic CRUD shared by most
repositories. `user_session.py` (M1B) deliberately does NOT extend
`base.py` — see its own docstring for why (no `is_deleted` column on
that table). `auth_credential.py` (M1B) does extend it normally.

All other module repositories remain unbuilt.
