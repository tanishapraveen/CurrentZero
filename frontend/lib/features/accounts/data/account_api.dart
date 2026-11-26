import 'dart:math';

import '../../../core/network/analysis_api_client.dart';
import '../../../core/security/native_session_vault.dart';
import '../domain/account_models.dart';

final class AccountSessionSnapshot {
  const AccountSessionSnapshot({this.user});

  final AccountUser? user;
}

abstract interface class AccountGateway {
  ApiTransport get transport;

  Future<AccountSessionSnapshot> initialize();
  Future<String> register({required String email, required String password});
  Future<AccountUser> login({required String email, required String password});
  Future<String> requestPasswordReset(String email);
  Future<String> requestEmailVerification(String email);
  Future<String> completePasswordReset(String code, String newPassword);
  Future<String> completeEmailVerification(String code);
  Future<void> logout();
  Future<void> deleteAccount(String password);
  Future<List<AnalysisHistoryItem>> loadHistory();
  Future<SavedAnalysisDetail> loadSavedAnalysis(String analysisId);
  Future<ProgressSummary> loadProgress();
  Future<TransferPreview?> loadTransferPreview();
  Future<void> transferSelected(List<String> analysisIds);
  Future<void> saveAnalysis(String analysisId);
}

final class HttpAccountGateway implements AccountGateway {
  HttpAccountGateway(
    this._client,
    this._nativeVault, {
    required this.transport,
    Random? random,
  }) : _random = random ?? Random.secure();

  final AnalysisApiClient _client;
  final NativeSessionVault? _nativeVault;
  final Random _random;

  @override
  final ApiTransport transport;

  @override
  Future<AccountSessionSnapshot> initialize() async {
    return switch (transport) {
      ApiTransport.web => _initializeWeb(),
      ApiTransport.native => _initializeNative(),
      ApiTransport.legacy => const AccountSessionSnapshot(),
    };
  }

  Future<AccountSessionSnapshot> _initializeWeb() async {
    try {
      final response = await _client.postWithoutBody(
        '/api/v1/auth/web/session',
        includeSession: false,
      );
      _client.useWebCsrf(response['csrf_token'] as String);
      return AccountSessionSnapshot(
        user: AccountUser.fromJson(jsonMap(response['user'])),
      );
    } on ApiException catch (error) {
      if (error.statusCode != 401) rethrow;
    }
    try {
      final response = await _client.postWithoutBody(
        '/api/v1/anonymous/web/session',
        includeSession: false,
      );
      _client.useWebCsrf(response['csrf_token'] as String);
    } on ApiException catch (error) {
      if (error.statusCode != 401) rethrow;
      final response = await _client.postWithoutBody(
        '/api/v1/anonymous/web',
        includeSession: false,
      );
      _client.useWebCsrf(response['csrf_token'] as String);
    }
    return const AccountSessionSnapshot();
  }

  Future<AccountSessionSnapshot> _initializeNative() async {
    final vault = _requireVault();
    final anonymous = await vault.readAnonymous();
    if (anonymous != null) {
      _client.useNativeAnonymousToken(anonymous);
    }
    final authenticated = await vault.readAuthenticated();
    if (authenticated != null) {
      _client.useNativeAuthenticatedToken(authenticated);
      try {
        final response = await _client.get('/api/v1/auth/native/me');
        return AccountSessionSnapshot(
          user: AccountUser.fromJson(jsonMap(response['user'])),
        );
      } on ApiException catch (error) {
        if (error.statusCode != 401) rethrow;
        await vault.clearAuthenticated();
        _client.clearNativeAuthenticatedToken();
      }
    }
    if (anonymous == null) {
      final response = await _client.postWithoutBody(
        '/api/v1/anonymous/native',
        includeSession: false,
      );
      final credential = response['access_token'] as String;
      await vault.replaceAnonymous(credential);
      _client.useNativeAnonymousToken(credential);
    }
    return const AccountSessionSnapshot();
  }

  @override
  Future<String> register({
    required String email,
    required String password,
  }) async {
    final response = await _client.post(
      '/api/v1/auth/register',
      <String, Object?>{'email': email, 'password': password},
      includeSession: false,
    );
    return response['message'] as String;
  }

  @override
  Future<AccountUser> login({
    required String email,
    required String password,
  }) async {
    final path = transport == ApiTransport.web
        ? '/api/v1/auth/web/login'
        : '/api/v1/auth/native/login';
    final response = await _client.post(path, <String, Object?>{
      'email': email,
      'password': password,
    }, includeSession: false);
    if (transport == ApiTransport.web) {
      _client.useWebCsrf(response['csrf_token'] as String);
    } else {
      final credential = response['access_token'] as String;
      await _requireVault().replaceAuthenticated(credential);
      _client.useNativeAuthenticatedToken(credential);
    }
    return AccountUser.fromJson(jsonMap(response['user']));
  }

  @override
  Future<String> requestPasswordReset(String email) async {
    final response = await _client.post(
      '/api/v1/auth/password-reset/request',
      <String, Object?>{'email': email},
      includeSession: false,
    );
    return response['message'] as String;
  }

  @override
  Future<String> requestEmailVerification(String email) async {
    final response = await _client.post(
      '/api/v1/auth/email-verification/request',
      <String, Object?>{'email': email},
      includeSession: false,
    );
    return response['message'] as String;
  }

  @override
  Future<String> completePasswordReset(String code, String newPassword) async {
    final response = await _client.post(
      '/api/v1/auth/password-reset/complete',
      <String, Object?>{'token': code, 'new_password': newPassword},
      includeSession: false,
    );
    if (transport == ApiTransport.native) {
      await _requireVault().clearAuthenticated();
      _client.clearNativeAuthenticatedToken();
    } else {
      _client.clearModernSession();
      final anonymous = await _client.postWithoutBody(
        '/api/v1/anonymous/web/session',
        includeSession: false,
      );
      _client.useWebCsrf(anonymous['csrf_token'] as String);
    }
    return response['message'] as String;
  }

  @override
  Future<String> completeEmailVerification(String code) async {
    final response = await _client.post(
      '/api/v1/auth/email-verification/complete',
      <String, Object?>{'token': code},
      includeSession: false,
    );
    return response['message'] as String;
  }

  @override
  Future<void> logout() async {
    final path = transport == ApiTransport.web
        ? '/api/v1/auth/web/logout'
        : '/api/v1/auth/native/logout';
    await _client.postWithoutBody(path);
    if (transport == ApiTransport.native) {
      await _requireVault().clearAuthenticated();
      _client.clearNativeAuthenticatedToken();
    } else {
      final restored = await _client.postWithoutBody(
        '/api/v1/anonymous/web/session',
        includeSession: false,
      );
      _client.useWebCsrf(restored['csrf_token'] as String);
    }
  }

  @override
  Future<void> deleteAccount(String password) async {
    final path = transport == ApiTransport.web
        ? '/api/v1/auth/web/account-deletion'
        : '/api/v1/auth/native/account-deletion';
    await _client.post(path, <String, Object?>{'password': password});
    if (transport == ApiTransport.native) {
      await _requireVault().clearAuthenticated();
      _client.clearNativeAuthenticatedToken();
    } else {
      _client.clearModernSession();
      final bootstrap = await _client.postWithoutBody(
        '/api/v1/anonymous/web',
        includeSession: false,
      );
      _client.useWebCsrf(bootstrap['csrf_token'] as String);
    }
  }

  @override
  Future<List<AnalysisHistoryItem>> loadHistory() async {
    final response = await _client.get('/api/v2/history');
    final analyses = response['analyses'] as List<Object?>;
    return analyses
        .map((item) => AnalysisHistoryItem.fromJson(jsonMap(item)))
        .toList(growable: false);
  }

  @override
  Future<SavedAnalysisDetail> loadSavedAnalysis(String analysisId) async =>
      SavedAnalysisDetail.fromJson(
        await _client.get('/api/v2/history/${Uri.encodeComponent(analysisId)}'),
      );

  @override
  Future<ProgressSummary> loadProgress() async =>
      ProgressSummary.fromJson(await _client.get('/api/v1/progress'));

  @override
  Future<TransferPreview?> loadTransferPreview() async {
    try {
      final response = await _client.get(
        '/api/v1/transfer/preview',
        additionalHeaders: _anonymousTransferHeaders(),
      );
      return TransferPreview.fromJson(response);
    } on ApiException catch (error) {
      if (error.statusCode == 404) return null;
      rethrow;
    }
  }

  @override
  Future<void> transferSelected(List<String> analysisIds) async {
    await _client.post(
      '/api/v1/transfer',
      <String, Object?>{'analysis_ids': analysisIds},
      additionalHeaders: <String, String>{
        ..._anonymousTransferHeaders(),
        'Idempotency-Key': _newIdempotencyKey(),
      },
    );
  }

  @override
  Future<void> saveAnalysis(String analysisId) => _client.postWithoutBody(
    '/api/v2/analyses/${Uri.encodeComponent(analysisId)}/save',
  );

  Map<String, String> _anonymousTransferHeaders() {
    if (transport != ApiTransport.native) return const <String, String>{};
    final credential = _client.nativeAnonymousToken;
    if (credential == null) return const <String, String>{};
    return <String, String>{
      AnalysisApiClient.anonymousAuthorizationHeader: 'Bearer $credential',
    };
  }

  String _newIdempotencyKey() {
    const alphabet =
        'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
    return List<String>.generate(
      43,
      (_) => alphabet[_random.nextInt(alphabet.length)],
      growable: false,
    ).join();
  }

  NativeSessionVault _requireVault() {
    final vault = _nativeVault;
    if (vault == null) {
      throw StateError('Native transport requires a secure session vault');
    }
    return vault;
  }
}
