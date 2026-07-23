NOTE — naming overlap, flagged rather than silently resolved: the
project's actual, working core (API client, Riverpod DI, offline sync
engine, all built and reviewed at Milestone M0) lives at `lib/core/`, per
Development Blueprint Section 4's frozen "one Flutter workspace" folder
structure. This top-level `core/` is empty and reserved — it does not
duplicate or replace `lib/core/`. Consolidating the two (or deciding this
one should be removed) is a decision left open, not made silently here.
