Reserved: observability configuration (metrics, tracing, alerting) —
distinct from the application-level logging already built at M0
(`backend/app/core/logging.py`), which is structured *output*, not a
monitoring *system*. Empty — no monitoring stack has been chosen yet;
that choice isn't made anywhere in the frozen Enterprise Architecture
Package and is open for a future decision.
