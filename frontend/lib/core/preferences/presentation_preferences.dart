import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

enum OnboardingStatus { notSeen, dismissed, completed }

@immutable
class PresentationPreferences {
  const PresentationPreferences({
    this.onboardingVersion,
    this.onboardingStatus = OnboardingStatus.notSeen,
    this.reduceMotionOverride = false,
  });

  final String? onboardingVersion;
  final OnboardingStatus onboardingStatus;
  final bool reduceMotionOverride;

  bool shouldOfferOnboarding(String currentVersion) =>
      onboardingVersion != currentVersion ||
      onboardingStatus == OnboardingStatus.notSeen;
}

abstract interface class PresentationPreferenceBackend {
  Future<String?> read(String key);

  Future<void> write(String key, String value);

  Future<void> delete(String key);
}

final class SecurePresentationPreferenceBackend
    implements PresentationPreferenceBackend {
  const SecurePresentationPreferenceBackend();

  static const FlutterSecureStorage _storage = FlutterSecureStorage(
    aOptions: AndroidOptions(),
  );

  @override
  Future<void> delete(String key) => _storage.delete(key: key);

  @override
  Future<String?> read(String key) => _storage.read(key: key);

  @override
  Future<void> write(String key, String value) =>
      _storage.write(key: key, value: value);
}

final class MemoryPresentationPreferenceBackend
    implements PresentationPreferenceBackend {
  final Map<String, String> values = <String, String>{};

  @override
  Future<void> delete(String key) async => values.remove(key);

  @override
  Future<String?> read(String key) async => values[key];

  @override
  Future<void> write(String key, String value) async => values[key] = value;
}

final class PresentationPreferenceStore {
  const PresentationPreferenceStore(this._backend);

  static const currentOnboardingVersion = 'v2-introduction-1';
  static const namespace = 'security_analyzer.presentation.v2.';
  static const onboardingVersionKey = 'onboarding_version';
  static const onboardingStatusKey = 'onboarding_status';
  static const reducedMotionKey = 'reduced_motion';
  static const allowedKeys = <String>{
    onboardingVersionKey,
    onboardingStatusKey,
    reducedMotionKey,
  };

  final PresentationPreferenceBackend _backend;

  Future<PresentationPreferences> load() async {
    final values = await Future.wait([
      readAllowed(onboardingVersionKey),
      readAllowed(onboardingStatusKey),
      readAllowed(reducedMotionKey),
    ]);
    final storedVersion = values[0];
    final status = storedVersion == currentOnboardingVersion
        ? _parseStatus(values[1])
        : OnboardingStatus.notSeen;
    return PresentationPreferences(
      onboardingVersion: storedVersion,
      onboardingStatus: status,
      reduceMotionOverride: values[2] == 'reduce',
    );
  }

  Future<void> setOnboardingStatus(OnboardingStatus status) async {
    if (status == OnboardingStatus.notSeen) {
      await Future.wait([
        deleteAllowed(onboardingVersionKey),
        deleteAllowed(onboardingStatusKey),
      ]);
      return;
    }
    await writeAllowed(onboardingVersionKey, currentOnboardingVersion);
    await writeAllowed(onboardingStatusKey, status.name);
  }

  Future<void> setReduceMotionOverride(bool reduceMotion) async {
    if (reduceMotion) {
      await writeAllowed(reducedMotionKey, 'reduce');
    } else {
      await deleteAllowed(reducedMotionKey);
    }
  }

  Future<void> reset() async {
    await Future.wait([for (final key in allowedKeys) deleteAllowed(key)]);
  }

  Future<String?> readAllowed(String logicalKey) =>
      _backend.read(_storageKey(logicalKey));

  Future<void> writeAllowed(String logicalKey, String value) =>
      _backend.write(_storageKey(logicalKey), value);

  Future<void> deleteAllowed(String logicalKey) =>
      _backend.delete(_storageKey(logicalKey));

  String _storageKey(String logicalKey) {
    if (!allowedKeys.contains(logicalKey)) {
      throw ArgumentError.value(
        logicalKey,
        'logicalKey',
        'Presentation preference key is not allowlisted',
      );
    }
    return '$namespace$logicalKey';
  }

  static OnboardingStatus _parseStatus(String? value) => switch (value) {
    'dismissed' => OnboardingStatus.dismissed,
    'completed' => OnboardingStatus.completed,
    _ => OnboardingStatus.notSeen,
  };
}

final class PresentationPreferencesController extends ChangeNotifier {
  PresentationPreferencesController(this._store);

  final PresentationPreferenceStore _store;
  PresentationPreferences preferences = const PresentationPreferences();
  bool loaded = false;
  bool busy = false;
  bool loadFailed = false;

  Future<void> load() async {
    if (busy) return;
    busy = true;
    loadFailed = false;
    notifyListeners();
    try {
      preferences = await _store.load();
    } on Object {
      loadFailed = true;
    } finally {
      loaded = true;
      busy = false;
      notifyListeners();
    }
  }

  Future<void> dismissOnboarding() =>
      _setOnboardingStatus(OnboardingStatus.dismissed);

  Future<void> completeOnboarding() =>
      _setOnboardingStatus(OnboardingStatus.completed);

  Future<void> setReduceMotionOverride(bool value) async {
    busy = true;
    notifyListeners();
    try {
      await _store.setReduceMotionOverride(value);
      preferences = PresentationPreferences(
        onboardingVersion: preferences.onboardingVersion,
        onboardingStatus: preferences.onboardingStatus,
        reduceMotionOverride: value,
      );
      loadFailed = false;
    } on Object {
      loadFailed = true;
    } finally {
      busy = false;
      notifyListeners();
    }
  }

  Future<void> reset() async {
    busy = true;
    notifyListeners();
    try {
      await _store.reset();
      preferences = const PresentationPreferences();
      loadFailed = false;
    } on Object {
      loadFailed = true;
    } finally {
      busy = false;
      notifyListeners();
    }
  }

  Future<void> _setOnboardingStatus(OnboardingStatus status) async {
    busy = true;
    notifyListeners();
    try {
      await _store.setOnboardingStatus(status);
      preferences = PresentationPreferences(
        onboardingVersion: PresentationPreferenceStore.currentOnboardingVersion,
        onboardingStatus: status,
        reduceMotionOverride: preferences.reduceMotionOverride,
      );
      loadFailed = false;
    } on Object {
      loadFailed = true;
    } finally {
      busy = false;
      notifyListeners();
    }
  }
}
