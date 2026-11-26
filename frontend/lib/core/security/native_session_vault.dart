import 'secure_store.dart';

final class NativeSessionVault {
  const NativeSessionVault(this._store);

  static const authenticatedKey = 'quishguard.native.auth.v1';
  static const anonymousKey = 'quishguard.native.anonymous.v1';
  static final RegExp _credentialPattern = RegExp(r'^[A-Za-z0-9_-]{43}$');

  final SecureStore _store;

  Future<String?> readAuthenticated() => _readValidated(authenticatedKey);

  Future<String?> readAnonymous() => _readValidated(anonymousKey);

  Future<void> replaceAuthenticated(String credential) =>
      _writeValidated(authenticatedKey, credential);

  Future<void> replaceAnonymous(String credential) =>
      _writeValidated(anonymousKey, credential);

  Future<void> clearAuthenticated() => _store.delete(authenticatedKey);

  Future<void> clearAnonymous() => _store.delete(anonymousKey);

  Future<String?> _readValidated(String key) async {
    final credential = await _store.read(key);
    if (credential == null) {
      return null;
    }
    if (!_credentialPattern.hasMatch(credential)) {
      await _store.delete(key);
      return null;
    }
    return credential;
  }

  Future<void> _writeValidated(String key, String credential) async {
    if (!_credentialPattern.hasMatch(credential)) {
      throw ArgumentError.value(
        credential.length,
        'credential',
        'Invalid shape',
      );
    }
    await _store.write(key, credential);
  }
}
