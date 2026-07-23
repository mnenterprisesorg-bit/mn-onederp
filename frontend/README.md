# MN OneERP — Frontend

One Flutter workspace, three build targets — a **permanent enterprise
standard** approved at Phase 7 freeze (Development Blueprint Section 0,
Note 2), not a per-milestone choice. This is the **Milestone M0 skeleton
only** — see `/docs/enterprise-architecture/` at the repository root for
the frozen Enterprise Architecture Package.

## Structure

- `lib/core/` — API client, state/DI foundation (Riverpod), offline sync engine, shared bootstrap shell
- `lib/features/` — reserved, empty (module features arrive per Master Implementation Roadmap Section 3)
- `lib/targets/back_office/`, `lib/targets/engineer_app/`, `lib/targets/customer_portal/` — one entry point per target, each currently a bootstrap-only shell

## One-time setup (requires the Flutter SDK, not available in this scaffolding pass)

```bash
flutter create --platforms=android,ios,web --org com.mnonederp .
flutter pub get
```

This generates the native `android/`, `ios/`, `web/` platform folders
around the `lib/` structure already established here — those folders are
Flutter-CLI-generated boilerplate, not hand-authored, so they're
intentionally not included in this scaffolding pass.

## Running each target

```bash
# Back Office (desktop-first)
flutter run -t lib/targets/back_office/main_back_office.dart -d macos   # or windows/linux

# Engineer App (mobile-first)
flutter run -t lib/targets/engineer_app/main_engineer_app.dart -d <device>

# Customer Portal (Flutter Web)
flutter run -t lib/targets/customer_portal/main_customer_portal.dart -d chrome
```

## Coding Standards

`analysis_options.yaml` encodes what Dart's analyzer can enforce
mechanically from `/docs/enterprise-architecture/09-coding-standards.md`.
File/function length limits (300/40 lines) are enforced via
`infra/ci/check-file-sizes.sh` and code review, not the analyzer alone.
