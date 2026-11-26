import 'dart:convert';

import 'package:http/http.dart' as http;

final class ApiErrorDetail {
  const ApiErrorDetail({
    required this.field,
    required this.message,
    required this.errorType,
  });

  final String field;
  final String message;
  final String errorType;
}

final class ApiException implements Exception {
  const ApiException({
    required this.code,
    required this.message,
    required this.statusCode,
    this.retryAfterSeconds,
    this.details = const <ApiErrorDetail>[],
  });

  final String code;
  final String message;
  final int statusCode;
  final int? retryAfterSeconds;
  final List<ApiErrorDetail> details;

  @override
  String toString() => message;
}

final class AnalysisApiClient {
  AnalysisApiClient({
    required this.client,
    required this.baseUri,
    this.transport = ApiTransport.legacy,
  });

  static const temporarySessionHeader = 'X-QuishGuard-Temporary-Session';
  static const csrfHeader = 'X-CSRF-Token';
  static const anonymousAuthorizationHeader = 'X-Anonymous-Authorization';
  static final RegExp _temporarySessionPattern = RegExp(r'^[A-Za-z0-9_-]{43}$');

  final http.Client client;
  final Uri baseUri;
  final ApiTransport transport;
  String? _temporarySession;
  String? _csrfToken;
  String? _nativeAccessToken;
  String? _nativeAnonymousToken;

  String? get nativeAnonymousToken => _nativeAnonymousToken;

  void useWebCsrf(String token) {
    _csrfToken = token;
  }

  void useNativeAnonymousToken(String token) {
    _nativeAnonymousToken = token;
    _nativeAccessToken ??= token;
  }

  void useNativeAuthenticatedToken(String token) {
    _nativeAccessToken = token;
  }

  void clearNativeAuthenticatedToken() {
    _nativeAccessToken = _nativeAnonymousToken;
  }

  void clearModernSession() {
    _csrfToken = null;
    _nativeAccessToken = null;
    _nativeAnonymousToken = null;
  }

  Future<Map<String, Object?>> post(
    String path,
    Map<String, Object?> request, {
    bool includeSession = true,
    Map<String, String> additionalHeaders = const <String, String>{},
  }) async {
    final headers = _sessionHeaders(
      includeSession: includeSession,
      mutation: true,
    )..addAll(additionalHeaders);
    headers['Content-Type'] = 'application/json';
    final response = await client.post(
      baseUri.resolve(path),
      headers: headers,
      body: jsonEncode(request),
    );
    return _decodeResponse(response);
  }

  Future<Map<String, Object?>> postWithoutBody(
    String path, {
    bool includeSession = true,
    Map<String, String> additionalHeaders = const <String, String>{},
  }) async {
    final response = await client.post(
      baseUri.resolve(path),
      headers: _sessionHeaders(includeSession: includeSession, mutation: true)
        ..addAll(additionalHeaders),
    );
    return _decodeResponse(response);
  }

  Future<Map<String, Object?>> postBytes(
    String path,
    List<int> body, {
    required String contentType,
    bool includeSession = true,
  }) async {
    final headers = _sessionHeaders(
      includeSession: includeSession,
      mutation: true,
    )..['Content-Type'] = contentType;
    final response = await client.post(
      baseUri.resolve(path),
      headers: headers,
      body: body,
    );
    return _decodeResponse(response);
  }

  Future<Map<String, Object?>> get(
    String path, {
    Map<String, String> additionalHeaders = const <String, String>{},
  }) async {
    final response = await client.get(
      baseUri.resolve(path),
      headers: _sessionHeaders(includeSession: true, mutation: false)
        ..addAll(additionalHeaders),
    );
    return _decodeResponse(response);
  }

  Future<Map<String, Object?>> getPublic(String path) async {
    final response = await client.get(baseUri.resolve(path));
    return _decodeResponse(response);
  }

  Map<String, String> _sessionHeaders({
    required bool includeSession,
    required bool mutation,
  }) {
    final headers = <String, String>{};
    if (!includeSession) {
      return headers;
    }
    if (transport == ApiTransport.native) {
      final credential = _nativeAccessToken;
      if (credential != null) {
        headers['Authorization'] = 'Bearer $credential';
      }
      return headers;
    }
    if (transport == ApiTransport.web) {
      final csrfToken = _csrfToken;
      if (mutation && csrfToken != null) {
        headers[csrfHeader] = csrfToken;
      }
      return headers;
    }
    final temporarySession = _temporarySession;
    if (temporarySession != null) {
      headers[temporarySessionHeader] = temporarySession;
    }
    return headers;
  }

  Map<String, Object?> _decodeResponse(http.Response response) {
    _retainTemporarySession(response);

    final Object? decoded;
    try {
      decoded = jsonDecode(response.body);
    } on FormatException {
      throw ApiException(
        code: 'invalid_response',
        message: 'The analyzer returned an unreadable response. Try again.',
        statusCode: response.statusCode,
      );
    }

    final payload = jsonMap(decoded);
    if (response.statusCode >= 200 && response.statusCode < 300) {
      return payload;
    }
    throw _parseApiException(
      payload,
      response.statusCode,
      int.tryParse(response.headers['retry-after'] ?? ''),
    );
  }

  void _retainTemporarySession(http.Response response) {
    final candidate = response.headers[temporarySessionHeader.toLowerCase()];
    if (candidate != null && _temporarySessionPattern.hasMatch(candidate)) {
      _temporarySession = candidate;
    }
  }
}

enum ApiTransport { legacy, web, native }

Map<String, Object?> jsonMap(Object? value) {
  if (value is Map<String, Object?>) {
    return value;
  }
  if (value is Map<String, dynamic>) {
    return value.cast<String, Object?>();
  }
  throw const FormatException('Expected a JSON object');
}

ApiException _parseApiException(
  Map<String, Object?> payload,
  int statusCode,
  int? retryAfterSeconds,
) {
  try {
    final error = jsonMap(payload['error']);
    final detailsValue = error['details'];
    final details = <ApiErrorDetail>[];
    if (detailsValue is List<Object?>) {
      for (final item in detailsValue) {
        final detail = jsonMap(item);
        details.add(
          ApiErrorDetail(
            field: detail['field'] as String,
            message: detail['message'] as String,
            errorType: detail['error_type'] as String,
          ),
        );
      }
    }
    return ApiException(
      code: error['code'] as String,
      message: error['message'] as String,
      statusCode: statusCode,
      retryAfterSeconds: retryAfterSeconds,
      details: List<ApiErrorDetail>.unmodifiable(details),
    );
  } on Object {
    return ApiException(
      code: 'request_failed',
      message: 'The analyzer could not complete the request. Try again.',
      statusCode: statusCode,
    );
  }
}
