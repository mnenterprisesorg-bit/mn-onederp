NOTE — naming overlap, flagged: the M0 local dev environment
(`docker-compose.yml`, the backend's own `Dockerfile`) already exists at
`infra/docker-compose.yml` and `backend/Dockerfile`, not inside this
folder. This folder is reserved for additional Docker artifacts (e.g., a
production-optimized multi-stage Dockerfile variant, an On-Premise-
specific image) beyond the single dev-environment compose file already
built and reviewed. Not moved here in this pass — relocating reviewed M0
infrastructure is a decision left open, not made silently.
