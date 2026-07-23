Reserved. NOTE: the M0 authentication mechanism (JWT create/verify,
current-principal resolution) currently lives in `app/core/security.py`,
not here — same reasoning as `app/dependencies/README.md`. This folder is
available for security concerns that grow beyond that single file (e.g.,
permission-evaluation logic once `role`/`permission` models exist) rather
than a relocation of what's already built and reviewed.
