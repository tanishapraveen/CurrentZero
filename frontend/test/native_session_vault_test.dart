import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/security/native_session_vault.dart';
import 'package:security_analyzer_v1/core/security/secure_store.dart';

final class RecordingSecureStore implements SecureStore {
  final values = <String, String>{};
  final operations = <String>[];

  @override
  Future<void> delete(String key) async {
    operations.add('delete:$key');
    values.remove(key);
  }

  @override
  Future<String?> read(String key) async {
    operations.add('read:$key');
    return values[key];
  }

  @override
  Future<void> write(String key, String value) async {
    operations.add('write:$key');
    values[key] = value;
  }
}

void main() {
  const first = 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA';
  const second = 'BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB';

  test('native credentials use only the secure-store boundary', () async {
    final store = RecordingSecureStore();
    final vault = NativeSessionVault(store);

    await vault.replaceAnonymous(first);
    await vault.replaceAuthenticated(first);
    await vault.replaceAuthenticated(second);

    expect(await vault.readAnonymous(), first);
    expect(await vault.readAuthenticated(), second);
    expect(
      store.operations,
      containsAll(<String>[
        'write:${NativeSessionVault.anonymousKey}',
        'write:${NativeSessionVault.authenticatedKey}',
      ]),
    );
    expect(store.values.keys, everyElement(startsWith('quishguard.native.')));
  });

  test(
    'credential replacement completes before the new value is read',
    () async {
      final store = RecordingSecureStore();
      final vault = NativeSessionVault(store);
      await vault.replaceAuthenticated(first);
      await vault.replaceAuthenticated(second);

      expect(await vault.readAuthenticated(), second);
      expect(
        store.operations.where((item) => item.startsWith('write:')).length,
        2,
      );
    },
  );

  test('malformed stored credentials are removed instead of used', () async {
    final store = RecordingSecureStore()
      ..values[NativeSessionVault.authenticatedKey] = 'ordinary-file-value';
    final vault = NativeSessionVault(store);

    expect(await vault.readAuthenticated(), isNull);
    expect(store.values, isNot(contains(NativeSessionVault.authenticatedKey)));
  });
}
