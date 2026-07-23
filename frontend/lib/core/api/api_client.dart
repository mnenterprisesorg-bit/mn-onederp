/// Typed API client.
///
/// Traces to: Development Blueprint Section 10 (API Integration Strategy
/// — "Flutter consumes the backend exclusively through the typed API
/// client — no feature code constructs raw HTTP calls independently").
///
/// This is a SKELETON: the client wrapper, error-category mapping, and
/// auth-header injection are real; no module-specific endpoint methods
/// exist yet (those arrive with each module's own Flutter feature pass,
/// per Master Implementation Roadmap Section 3).
library;

import 'package:dio/dio.dart';

/// The error categories from API Design Section 2.6 — every backend error
/// maps to exactly one of these, and every one of these maps to exactly
/// one UI/UX Error State per module (already fully specified in the
/// frozen UI/UX Design document). This enum is the single place that
/// mapping is codified, per Coding Standards Section 4 (single
/// responsibility) — feature code switches on this enum, never on a raw
/// HTTP status code.
enum ApiErrorCategory {
  inputValidation, // 400
  permission, // 403
  notFound, // 404
  businessRuleConflict, // 409
  unknown,
}

class ApiException implements Exception {
  ApiException({required this.category, required this.message, this.referenceId});

  final ApiErrorCategory category;
  final String message;
  final String? referenceId;

  @override
  String toString() => 'ApiException(${category.name}): $message';
}

/// Wraps [Dio] with the platform's auth-header injection and the
/// category-mapping error interceptor. Constructed once and injected
/// (Coding Standards Section 13 — never self-instantiated inside a
/// feature) via the [apiClientProvider] in `lib/core/state/providers.dart`.
class ApiClient {
  ApiClient({required String baseUrl, required this.tokenProvider})
      : _dio = Dio(BaseOptions(baseUrl: baseUrl)) {
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await tokenProvider();
          if (token != null) {
            options.headers['Authorization'] = 'Bearer $token';
          }
          handler.next(options);
        },
        onError: (DioException error, handler) {
          handler.reject(_mapError(error));
        },
      ),
    );
  }

  final Dio _dio;

  /// Supplies the current auth token — injected rather than read from
  /// global state, so this client is testable with a fake provider.
  final Future<String?> Function() tokenProvider;

  Dio get raw => _dio;

  DioException _mapError(DioException error) {
    final status = error.response?.statusCode;
    final category = switch (status) {
      400 => ApiErrorCategory.inputValidation,
      403 => ApiErrorCategory.permission,
      404 => ApiErrorCategory.notFound,
      409 => ApiErrorCategory.businessRuleConflict,
      _ => ApiErrorCategory.unknown,
    };
    final body = error.response?.data;
    final message = (body is Map && body['message'] is String)
        ? body['message'] as String
        : 'Something went wrong. Please try again.';
    final referenceId = (body is Map && body['reference_id'] is String)
        ? body['reference_id'] as String
        : null;
    return error.copyWith(
      error: ApiException(category: category, message: message, referenceId: referenceId),
    );
  }
}
