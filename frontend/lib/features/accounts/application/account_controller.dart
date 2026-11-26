import 'package:flutter/foundation.dart';

import '../../../core/network/analysis_api_client.dart';
import '../data/account_api.dart';
import '../domain/account_models.dart';

final class AccountController extends ChangeNotifier {
  AccountController(this._gateway);

  final AccountGateway _gateway;
  AccountUser? user;
  bool busy = false;
  bool initialized = false;
  bool sessionReady = false;
  String? message;
  String? errorMessage;
  final Map<String, String> fieldErrors = <String, String>{};
  List<AnalysisHistoryItem> history = const <AnalysisHistoryItem>[];
  ProgressSummary? progress;
  bool historyLoading = false;
  bool progressLoading = false;
  String? historyError;
  String? progressError;
  List<AnalysisHistoryItem> transferCandidates = const <AnalysisHistoryItem>[];
  final Set<String> selectedTransferIds = <String>{};

  bool get signedIn => user != null;

  Future<void> initialize() async {
    if (busy || sessionReady) return;
    initialized = false;
    await _run(() async {
      final session = await _gateway.initialize();
      user = session.user;
      sessionReady = true;
      if (signedIn) await _refreshPrivateData();
    });
    initialized = true;
    notifyListeners();
  }

  Future<void> register(String email, String password) async {
    await _run(() async {
      message = await _gateway.register(email: email, password: password);
    });
  }

  Future<void> login(String email, String password) async {
    await _run(() async {
      user = await _gateway.login(email: email, password: password);
      message =
          'Signed in. Your unsaved activity stays private until you choose it.';
      final preview = await _gateway.loadTransferPreview();
      transferCandidates = preview?.candidates ?? const <AnalysisHistoryItem>[];
      selectedTransferIds
        ..clear()
        ..addAll(preview?.selectedIds ?? const <String>[]);
      await _refreshPrivateData();
    });
  }

  Future<void> requestPasswordReset(String email) async {
    await _run(() async {
      message = await _gateway.requestPasswordReset(email);
    });
  }

  Future<void> requestEmailVerification(String email) async {
    await _run(() async {
      message = await _gateway.requestEmailVerification(email);
    });
  }

  Future<void> completePasswordReset(String code, String newPassword) async {
    await _run(() async {
      message = await _gateway.completePasswordReset(code, newPassword);
      _clearUserData();
    });
  }

  Future<void> completeEmailVerification(String code) async {
    await _run(() async {
      message = await _gateway.completeEmailVerification(code);
      if (user != null) {
        user = AccountUser(
          userId: user!.userId,
          email: user!.email,
          emailVerified: true,
        );
      }
    });
  }

  Future<void> logout() async {
    await _run(() async {
      await _gateway.logout();
      _clearUserData();
      message = 'You are signed out.';
    });
  }

  Future<void> deleteAccount(String password) async {
    await _run(() async {
      await _gateway.deleteAccount(password);
      _clearUserData();
      message = 'Your account data was deleted.';
    });
  }

  Future<void> transferSelected() async {
    if (selectedTransferIds.isEmpty) return;
    await _run(() async {
      await _gateway.transferSelected(selectedTransferIds.toList());
      transferCandidates = const <AnalysisHistoryItem>[];
      selectedTransferIds.clear();
      await _refreshPrivateData();
      message = 'Selected analyses were added to your history.';
    });
  }

  Future<bool> saveAnalysis(String analysisId) async {
    if (!signedIn) {
      message = 'Sign in before saving this result.';
      notifyListeners();
      return false;
    }
    var saved = false;
    await _run(() async {
      await _gateway.saveAnalysis(analysisId);
      await _refreshPrivateData();
      message = 'Analysis saved to your history.';
      saved = true;
    });
    return saved;
  }

  Future<SavedAnalysisDetail?> openSavedAnalysis(String analysisId) async {
    final expectedUserId = user?.userId;
    if (expectedUserId == null) return null;
    SavedAnalysisDetail? result;
    await _run(() async {
      result = await _gateway.loadSavedAnalysis(analysisId);
    });
    return user?.userId == expectedUserId ? result : null;
  }

  void setTransferSelected(String analysisId, bool selected) {
    if (selected) {
      selectedTransferIds.add(analysisId);
    } else {
      selectedTransferIds.remove(analysisId);
    }
    notifyListeners();
  }

  Future<void> refresh() => _run(_refreshPrivateData);

  Future<void> _refreshPrivateData() async {
    if (!signedIn) return;
    final expectedUserId = user!.userId;
    List<AnalysisHistoryItem>? loadedHistory;
    ProgressSummary? loadedProgress;
    String? loadedHistoryError;
    String? loadedProgressError;
    var sessionExpired = false;
    historyLoading = true;
    progressLoading = true;
    historyError = null;
    progressError = null;
    notifyListeners();
    await Future.wait<void>([
      () async {
        try {
          loadedHistory = await _gateway.loadHistory();
        } on ApiException catch (error) {
          if (error.statusCode == 401) {
            sessionExpired = true;
          } else {
            loadedHistoryError = 'Some history information could not load.';
          }
        } on Object {
          loadedHistoryError = 'Some history information could not load.';
        } finally {
          historyLoading = false;
        }
      }(),
      () async {
        try {
          loadedProgress = await _gateway.loadProgress();
        } on ApiException catch (error) {
          if (error.statusCode == 401) {
            sessionExpired = true;
          } else {
            loadedProgressError = 'Some progress information could not load.';
          }
        } on Object {
          loadedProgressError = 'Some progress information could not load.';
        } finally {
          progressLoading = false;
        }
      }(),
    ]);
    if (sessionExpired) {
      _clearUserData();
      errorMessage = 'Session expired. Sign in again to continue.';
      return;
    }
    if (user?.userId != expectedUserId) return;
    if (loadedHistory != null) history = loadedHistory!;
    if (loadedProgress != null) progress = loadedProgress;
    historyError = loadedHistoryError;
    progressError = loadedProgressError;
  }

  Future<void> _run(Future<void> Function() action) async {
    busy = true;
    message = null;
    errorMessage = null;
    fieldErrors.clear();
    notifyListeners();
    try {
      await action();
    } on ApiException catch (error) {
      errorMessage = error.message;
      for (final detail in error.details) {
        fieldErrors[_fieldName(detail.field)] = detail.message;
      }
    } on Object {
      errorMessage = 'That action could not be completed. Please try again.';
    } finally {
      busy = false;
      notifyListeners();
    }
  }

  String? fieldError(String field) => fieldErrors[field];

  void clearFieldError(String field) {
    if (fieldErrors.remove(field) != null) notifyListeners();
  }

  void _clearUserData() {
    user = null;
    history = const <AnalysisHistoryItem>[];
    progress = null;
    historyLoading = false;
    progressLoading = false;
    historyError = null;
    progressError = null;
    transferCandidates = const <AnalysisHistoryItem>[];
    selectedTransferIds.clear();
  }
}

String _fieldName(String value) {
  final segments = value.split('.');
  return segments.isEmpty ? value : segments.last;
}
