## What this changes

<!-- Brief description. -->

## Traceability

<!--
Coding Standards Section 10: every commit/PR cites what it implements.
List the specific BR-###/SRS-FR-###/SRS-LOGIC-### IDs or module section,
or the ADR, this PR implements.
-->

## Checklist (Coding Standards Section 11)

- [ ] Traceability: every new function/endpoint/screen cites the frozen ID it implements
- [ ] Tests: unit test(s) cite the rule ID; integration test(s) cite the API operation; both pass
- [ ] Module isolation: no direct access to another module's internals — public service interface only
- [ ] Size limits: no file over 400 (backend) / 300 (Flutter) lines; no function over 40 lines
- [ ] Naming matches frozen documentation terminology exactly
- [ ] Error handling: every new exception maps to a defined category; no bare `except`
- [ ] Logging: no sensitive data logged
- [ ] Security: tenant-context utility used for every query; authorization checked first; no secrets present
- [ ] Dependency injection: dependencies passed in, not self-instantiated or reached from global state
- [ ] No silent contradiction of any frozen spec — if this PR reveals one, a Change Request is linked below, not silently worked around

## Related issues / Change Requests

<!-- Link them. -->
