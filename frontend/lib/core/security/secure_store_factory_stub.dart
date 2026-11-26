import 'secure_store.dart';

SecureStore createSecureStore() => _UnavailableSecureStore();

final class _UnavailableSecureStore implements SecureStore {
  Never _unavailable() =>
      throw UnsupportedError('Native secure storage is unavailable on Web');

  @override
  Future<void> delete(String key) async => _unavailable();

  @override
  Future<String?> read(String key) async => _unavailable();

  @override
  Future<void> write(String key, String value) async => _unavailable();
}
