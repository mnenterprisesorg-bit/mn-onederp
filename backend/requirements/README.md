# Requirements

This project's actual dependency source is `pyproject.toml` (PEP 621),
not requirements.txt files — see Milestone M0. This folder is reserved in
case the team later wants locked, hash-pinned requirement files generated
from pyproject.toml (e.g., via `pip-compile`) for reproducible deployment
builds, split by environment (`base.txt`, `dev.txt`, `production.txt`).
Not populated in this pass — flagging the pyproject.toml/requirements.txt
relationship explicitly rather than creating two competing, unreconciled
dependency sources.
