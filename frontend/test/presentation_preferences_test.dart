import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/preferences/presentation_preferences.dart';
import 'package:security_analyzer_v1/features/onboarding/presentation/introduction_page.dart';
import 'package:security_analyzer_v1/features/preferences/presentation/preferences_page.dart';

void main() {
  group('PresentationPreferenceStore', () {
    test('uses a distinct allowlisted namespace and rejects unknown keys', () async {
      final backend = MemoryPresentationPreferenceBackend();
      const credentialKey = 'quishguard.native.auth.v1';
      backend.values[credentialKey] = 'unrelated-credential-fixture';
      final store = PresentationPreferenceStore(backend);

      await store.setOnboardingStatus(OnboardingStatus.completed);
      await store.setReduceMotionOverride(true);

      expect(
        backend.values.keys,
        containsAll(<String>{
          '${PresentationPreferenceStore.namespace}${PresentationPreferenceStore.onboardingVersionKey}',
          '${PresentationPreferenceStore.namespace}${PresentationPreferenceStore.onboardingStatusKey}',
          '${PresentationPreferenceStore.namespace}${PresentationPreferenceStore.reducedMotionKey}',
        }),
      );
      expect(
        () => store.writeAllowed('account_id', 'must-not-be-written'),
        throwsArgumentError,
      );
      expect(backend.values.values, isNot(contains('must-not-be-written')));

      await store.reset();
      expect(backend.values, <String, String>{
        credentialKey: 'unrelated-credential-fixture',
      });
    });

    test('stale or invalid onboarding values never suppress a new version', () async {
      final backend = MemoryPresentationPreferenceBackend();
      backend.values['${PresentationPreferenceStore.namespace}onboarding_version'] =
          'older-introduction';
      backend.values['${PresentationPreferenceStore.namespace}onboarding_status'] =
          'completed';
      backend.values['${PresentationPreferenceStore.namespace}reduced_motion'] =
          'unexpected';

      final preferences = await PresentationPreferenceStore(backend).load();

      expect(preferences.onboardingStatus, OnboardingStatus.notSeen);
      expect(
        preferences.shouldOfferOnboarding(
          PresentationPreferenceStore.currentOnboardingVersion,
        ),
        isTrue,
      );
      expect(preferences.reduceMotionOverride, isFalse);
    });
  });

  testWidgets('introduction teaches approved concepts and records completion', (
    tester,
  ) async {
    final backend = MemoryPresentationPreferenceBackend();
    final controller = PresentationPreferencesController(
      PresentationPreferenceStore(backend),
    );
    await controller.load();
    var finished = false;
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: IntroductionPage(
            preferences: controller,
            onFinished: () => finished = true,
          ),
        ),
      ),
    );

    expect(find.text('Check before you act'), findsOneWidget);
    await tester.ensureVisible(find.byKey(const Key('introduction-next')));
    await tester.tap(find.byKey(const Key('introduction-next')));
    await tester.pump();
    expect(
      find.text(
        'Risk asks: “How concerning are the signs the app found?” Confidence asks: “How much useful evidence did the app have?”',
      ),
      findsOneWidget,
    );
    expect(
      find.text(
        'Takeaway: Low Risk with Low confidence does not mean the content is safe.',
      ),
      findsOneWidget,
    );
    for (var index = 0; index < 2; index++) {
      await tester.ensureVisible(find.byKey(const Key('introduction-next')));
      await tester.tap(find.byKey(const Key('introduction-next')));
      await tester.pump();
    }
    await tester.ensureVisible(find.byKey(const Key('introduction-finish')));
    await tester.tap(find.byKey(const Key('introduction-finish')));
    await tester.pump();

    expect(finished, isTrue);
    expect(controller.preferences.onboardingStatus, OnboardingStatus.completed);
  });

  testWidgets(
    'introduction remains usable at 320 pixels and 200 percent text',
    (tester) async {
      tester.view.physicalSize = const Size(320, 720);
      tester.view.devicePixelRatio = 1;
      tester.platformDispatcher.textScaleFactorTestValue = 2;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
      final controller = PresentationPreferencesController(
        PresentationPreferenceStore(MemoryPresentationPreferenceBackend()),
      );
      await controller.load();

      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: IntroductionPage(preferences: controller, onFinished: () {}),
          ),
        ),
      );

      expect(find.byKey(const Key('introduction-step-1')), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets(
    'preference page updates motion and resets only presentation state',
    (tester) async {
      final backend = MemoryPresentationPreferenceBackend();
      final controller = PresentationPreferencesController(
        PresentationPreferenceStore(backend),
      );
      await controller.load();
      await controller.completeOnboarding();
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(body: PreferencesPage(controller: controller)),
        ),
      );

      await tester.tap(find.byKey(const Key('reduce-motion-setting')));
      await tester.pump();
      expect(controller.preferences.reduceMotionOverride, isTrue);

      await tester.tap(find.text('Reset presentation preferences'));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const Key('confirm-preference-reset')));
      await tester.pumpAndSettle();

      expect(controller.preferences.reduceMotionOverride, isFalse);
      expect(controller.preferences.onboardingStatus, OnboardingStatus.notSeen);
      expect(backend.values, isEmpty);
    },
  );
}
