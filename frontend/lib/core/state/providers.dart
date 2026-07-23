/// Dependency injection foundation (Flutter side).
///
/// Traces to: Coding Standards Section 13 (Dependency Injection Rules),
/// Development Blueprint Section 8 (State Management Strategy).
///
/// Every target's `main_*.dart` wraps its app in a `ProviderScope` (see
/// `lib/targets/*/main_*.dart`) so these providers are available
/// throughout that target's widget tree without any widget reaching for
/// global mutable state directly (Coding Standards Section 13).
library;

import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../api/api_client.dart';

/// The current auth token. A SKELETON placeholder — the real
/// implementation reads from secure local storage and refreshes on
/// expiry; that's business-adjacent auth-flow logic deferred to the same
/// pass that builds the Cross-Cutting Platform Foundation's login screen,
/// consistent with this milestone's scope boundary (framework only).
final authTokenProvider = StateProvider<String?>((ref) => null);

/// Which backend base URL this build target talks to. Overridden per
/// target/environment via `--dart-define` at build time — never
/// hardcoded per target, so the same lib/core code serves all three.
final apiBaseUrlProvider = Provider<String>((ref) {
  const fromEnv = String.fromEnvironment('API_BASE_URL');
  return fromEnv.isNotEmpty ? fromEnv : 'http://localhost:8000/api/v1';
});

/// The single, shared [ApiClient] instance — constructed once, injected
/// everywhere else needs it (Coding Standards Section 13). No feature
/// code constructs its own Dio instance.
final apiClientProvider = Provider<ApiClient>((ref) {
  final baseUrl = ref.watch(apiBaseUrlProvider);
  return ApiClient(
    baseUrl: baseUrl,
    tokenProvider: () async => ref.read(authTokenProvider),
  );
});
