import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/app.dart';
import 'package:security_analyzer_v1/core/navigation/app_route.dart';
import 'package:security_analyzer_v1/core/preferences/presentation_preferences.dart';
import 'package:security_analyzer_v1/core/theme/app_theme.dart';
import 'package:security_analyzer_v1/features/accounts/application/account_controller.dart';
import 'package:security_analyzer_v1/features/accounts/data/account_api.dart';
import 'package:security_analyzer_v1/features/accounts/domain/account_models.dart';
import 'package:security_analyzer_v1/features/education/data/education_api.dart';
import 'package:security_analyzer_v1/features/education/domain/education_models.dart';
import 'package:security_analyzer_v1/features/education/domain/learn_models.dart';
import 'package:security_analyzer_v1/features/history_lab/data/history_film.dart';
import 'package:security_analyzer_v1/features/learning_studio/data/learning_studio_api.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_game_models.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_studio_models.dart';
import 'package:security_analyzer_v1/features/message_analysis/data/message_analysis_api.dart';
import 'package:security_analyzer_v1/features/message_analysis/domain/message_models.dart';
import 'package:security_analyzer_v1/features/qr_analysis/application/qr_analysis_controller.dart';
import 'package:security_analyzer_v1/features/qr_analysis/data/qr_analysis_api.dart';
import 'package:security_analyzer_v1/features/qr_analysis/domain/qr_models.dart';
import 'package:security_analyzer_v1/features/url_analysis/data/url_analysis_api.dart';
import 'package:security_analyzer_v1/features/url_analysis/domain/analysis_models.dart';
import 'package:video_player_platform_interface/video_player_platform_interface.dart';

import 'history_narrated_preview_test.dart' show NarrationPlatform;
import 'support/fixtures.dart';

final class _FixtureUrlGateway implements UrlAnalysisGateway {
  @override
  Future<AnalysisResult> analyzeUrl(String url) async =>
      passiveDevelopmentResultFixture();
}

final class _FixtureQrGateway implements QrAnalysisGateway {
  @override
  Future<QrAnalysisResponse> analyzeQr(QrSubmission submission) async =>
      qrUrlResponseFixture();
}

final class _FixtureMessageGateway implements MessageAnalysisGateway {
  @override
  Future<MessageAnalysisResult> analyzeMessage(
    MessageSubmission submission,
  ) async => messageResponseFixture();
}

final class _FixtureQrPicker implements QrImagePicker {
  @override
  Future<SelectedQrImage?> pickImage() async => SelectedQrImage(
    filename: 'safe-qr-fixture.png',
    mediaType: 'image/png',
    bytes: Uint8List.fromList([1, 2, 3, 4]),
  );
}

final class _FixtureEducationGateway implements EducationGateway {
  @override
  Future<KnowledgeCheckAnswerResult> answerKnowledgeCheck({
    required String analysisId,
    required String checkId,
    required String selectedAnswerId,
  }) async => knowledgeCheckAnswerFixture();

  @override
  Future<KnowledgeCheck> loadKnowledgeCheck(String analysisId) async =>
      knowledgeCheckFixture();

  @override
  Future<InvestigatorReport> loadInvestigator(String analysisId) async =>
      investigatorResponseFixture();

  @override
  Future<TodayYouLearned> loadTodayYouLearned(String analysisId) async =>
      todayYouLearnedFixture();
}

final class _FixtureLearnGateway implements LearnGateway {
  @override
  Future<LearnTopicDetail> loadTopic(String topicId) async =>
      learnTopicDetailFixture().topic;

  @override
  Future<LearnTopicList> loadTopics() async => learnTopicListFixture();
}

final class _UnusedAccountGateway extends Fake implements AccountGateway {}

final class _FixtureLearningStudioGateway
    implements LearningStudioGateway, LearningGameGateway {
  @override
  Future<LearningCatalogSnapshot> loadCatalog() async {
    final decoded = jsonDecode(
      File('assets/learning/v2/catalog.v2.snapshot.json').readAsStringSync(),
    );
    return LearningCatalogSnapshot.fromJson(
      (decoded as Map<String, dynamic>).cast<String, Object?>(),
    );
  }

  @override
  Future<LearningProgress> loadProgress() =>
      throw UnsupportedError('Progress is unused in this anonymous route test');

  @override
  Future<LearningProgress> recordEvent({
    required String eventId,
    required String eventKind,
    required LearningLesson lesson,
    required LearningComponent component,
    String? selectedAnswerId,
  }) => throw UnsupportedError('Events are unused in this route test');

  @override
  Future<LearningGameCatalogSnapshot> loadGameCatalog() async {
    final decoded = jsonDecode(
      File('assets/learning/v2/games.v1.snapshot.json').readAsStringSync(),
    );
    return LearningGameCatalogSnapshot.fromJson(
      (decoded as Map<String, dynamic>).cast<String, Object?>(),
    );
  }

  @override
  Future<LearningProgress> recordGameChallenge({
    required String eventId,
    required LearningGameDefinition game,
    required LearningGameChallenge challenge,
    required List<String> selectedOptionIds,
  }) => throw UnsupportedError('Game events are unused in this route test');

  @override
  Future<LearningProgress> completeGame({
    required String eventId,
    required LearningGameDefinition game,
  }) => throw UnsupportedError('Game events are unused in this route test');
}

SecurityAnalyzerApp _app({
  String? initialRoute,
  AccountController? accountController,
  PresentationPreferencesController? presentationPreferences,
  bool v2LearningStudio = false,
  bool includeLearningGateway = true,
  bool homePreview = false,
  bool accountSystemEnabled = true,
}) => SecurityAnalyzerApp(
  urlGateway: _FixtureUrlGateway(),
  qrGateway: _FixtureQrGateway(),
  messageGateway: _FixtureMessageGateway(),
  educationGateway: _FixtureEducationGateway(),
  learnGateway: _FixtureLearnGateway(),
  qrImagePicker: _FixtureQrPicker(),
  presentationPreferences:
      presentationPreferences ??
      PresentationPreferencesController(
        PresentationPreferenceStore(MemoryPresentationPreferenceBackend()),
      ),
  initialRoute: initialRoute,
  accountController: accountController,
  accountSystemEnabled: accountSystemEnabled,
  learningStudioGateway: v2LearningStudio && includeLearningGateway
      ? _FixtureLearningStudioGateway()
      : null,
  v2LearningStudioEnabled: v2LearningStudio,
  homeRedesignPreviewEnabled: homePreview,
);

void _setSize(WidgetTester tester, Size size) {
  tester.view.physicalSize = size;
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.resetPhysicalSize);
  addTearDown(tester.view.resetDevicePixelRatio);
}

void main() {
  for (final route in [AppRoute.analyze, AppRoute.analyzeScreenshot]) {
    testWidgets('hidden screenshot route shows available detectors: $route', (
      tester,
    ) async {
      _setSize(tester, const Size(1200, 900));
      await tester.pumpWidget(
        _app(initialRoute: route.path, accountSystemEnabled: false),
      );
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('unified-analyze-page')), findsOneWidget);
      expect(find.byKey(const Key('analyze-screenshot-card')), findsNothing);
      expect(find.text('Analyze a Screenshot'), findsNothing);
      expect(find.text('Choose image'), findsNothing);
      for (final type in ['link', 'qr', 'email', 'sms']) {
        expect(find.byKey(Key('analyze-$type-card')), findsOneWidget);
      }
      await tester.tap(find.byKey(const Key('analyze-link-card')));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('unified-analyze-page')), findsNothing);
      expect(tester.takeException(), isNull);
    });
  }
  testWidgets('homepage hides screenshots when the feature is off', (tester) async {
    _setSize(tester, const Size(1300, 900));
    await tester.pumpWidget(_app(homePreview: true, accountSystemEnabled: false));
    await tester.pumpAndSettle();
    expect(find.text('Screenshot'), findsNothing);
    expect(find.text('Link'), findsOneWidget);
    expect(find.text('QR code'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
  for (final size in [
    const Size(1200, 800),
    const Size(390, 844),
    const Size(320, 700),
  ]) {
    testWidgets('guest launch hides account links at ${size.width}px', (
      tester,
    ) async {
      _setSize(tester, size);
      await tester.pumpWidget(
        _app(initialRoute: AppRoute.analyze.path, accountSystemEnabled: false),
      );
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('progress-destination')), findsNothing);
      expect(find.byKey(const Key('history-destination')), findsNothing);
      await tester.tap(find.byKey(const Key('profile-menu')));
      await tester.pumpAndSettle();
      expect(find.text('Sign in'), findsNothing);
      expect(find.text('Create account'), findsNothing);
      expect(find.text('Presentation preferences'), findsOneWidget);
      await tester.sendKeyEvent(LogicalKeyboardKey.escape);
      await tester.pumpAndSettle();
      if (size.width == 320) {
        await tester.tap(find.byKey(const Key('open-navigation-menu')));
        await tester.pumpAndSettle();
        expect(
          find.byKey(const Key('learn-drawer-destination')),
          findsOneWidget,
        );
        expect(
          find.byKey(const Key('progress-drawer-destination')),
          findsNothing,
        );
        expect(
          find.byKey(const Key('history-drawer-destination')),
          findsNothing,
        );
      }
      expect(tester.takeException(), isNull);
    });
  }
  testWidgets('guest account deep link has no broken sign-in action', (
    tester,
  ) async {
    _setSize(tester, const Size(390, 844));
    await tester.pumpWidget(
      _app(initialRoute: AppRoute.history.path, accountSystemEnabled: false),
    );
    await tester.pumpAndSettle();
    expect(find.text('Guest edition'), findsOneWidget);
    expect(find.text('Sign in'), findsNothing);
    expect(tester.takeException(), isNull);
  });
  test('new application defaults to the human-approved homepage', () {
    final fixture = _app();
    final app = SecurityAnalyzerApp(
      urlGateway: fixture.urlGateway,
      qrGateway: fixture.qrGateway,
      messageGateway: fixture.messageGateway,
      educationGateway: fixture.educationGateway,
      learnGateway: fixture.learnGateway,
      qrImagePicker: fixture.qrImagePicker,
      presentationPreferences: fixture.presentationPreferences,
    );
    expect(app.homeRedesignPreviewEnabled, isTrue);
  });
  testWidgets(
    'isolated home preview navigates into the unchanged analyzer shell',
    (tester) async {
      _setSize(tester, const Size(1300, 900));
      await tester.pumpWidget(_app(homePreview: true));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('home-redesign-shell')), findsOneWidget);
      expect(find.byKey(const Key('v2-app-shell')), findsNothing);
      expect(find.textContaining('Research Demonstration'), findsNothing);
      await tester.ensureVisible(find.text('Link'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Link'));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('v2-app-shell')), findsOneWidget);
      expect(
        AppRoute.fromName(
          ModalRoute.of(
            tester.element(find.byKey(const Key('v2-app-shell'))),
          )!.settings.name,
        ),
        AppRoute.analyzeLink,
      );
    },
  );
  test('main theme uses the bundled symbol fallback', () {
    expect(
      AppTheme.dark.textTheme.bodyMedium!.fontFamilyFallback,
      contains('HistorySymbols'),
    );
    expect(
      AppTheme.dark.filledButtonTheme.style!.textStyle!
          .resolve({})!
          .fontFamilyFallback,
      contains('HistorySymbols'),
    );
  });
  test('dynamic Learning Studio paths resolve to the Learn destination', () {
    expect(AppRoute.fromName('/learn/path/foundations'), AppRoute.learnPath);
    expect(
      AppRoute.fromName('/learn/lesson/phishing_basics'),
      AppRoute.learnLesson,
    );
    expect(AppRoute.fromName('/learn/games'), AppRoute.learnGames);
    expect(
      AppRoute.fromName('/learn/games/url_detective'),
      AppRoute.learnGames,
    );
    expect(AppRoute.fromName('/learn/history'), AppRoute.learnHistory);
    expect(AppRoute.fromName(HistoryFilm.route), AppRoute.learnHistory);
    expect(
      AppRoute.fromName('${HistoryFilm.route}?captions=on'),
      AppRoute.learnHistory,
    );
    expect(
      AppRoute.fromName('/learn/flashcards/core_safety_habits'),
      AppRoute.learn,
    );
    expect(AppRoute.fromName('/learn/flashcards'), AppRoute.learn);
  });

  testWidgets(
    'History Lab opens without accounts or a catalog gateway and never autoplays',
    (tester) async {
      _setSize(tester, const Size(1100, 900));
      final video = NarrationPlatform();
      VideoPlayerPlatform.instance = video;
      await tester.pumpWidget(
        _app(
          initialRoute: '/learn/history',
          v2LearningStudio: true,
          includeLearningGateway: false,
        ),
      );
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('history-lab-home')), findsOneWidget);
      expect(find.text(HistoryFilm.title), findsOneWidget);
      expect(find.textContaining('Non-commercial use only'), findsOneWidget);
      await tester.ensureVisible(find.byKey(const Key('watch-iloveyou')));
      await tester.tap(find.byKey(const Key('watch-iloveyou')));
      await tester.pumpAndSettle();
      expect(find.text('Play'), findsOneWidget);
      expect(video.assets, isEmpty);
      expect(find.text('Back to History Lab'), findsOneWidget);
      await tester.pumpWidget(const SizedBox());
      await tester.pumpAndSettle();
    },
  );

  testWidgets(
    'leaving the product film pauses audio and returning never resumes it',
    (tester) async {
      _setSize(tester, const Size(1100, 1000));
      final video = NarrationPlatform();
      VideoPlayerPlatform.instance = video;
      // Do not carry an asset Future across independent fake-async test zones.
      rootBundle.evict('assets/history_lab/narrated/manifest.json');
      await tester.pumpWidget(
        _app(initialRoute: HistoryFilm.route, v2LearningStudio: true),
      );
      for (
        var frame = 0;
        frame < 50 && find.text('Play').evaluate().isEmpty;
        frame++
      ) {
        await tester.runAsync(
          () => Future<void>.delayed(const Duration(milliseconds: 20)),
        );
        await tester.pump(const Duration(milliseconds: 100));
      }
      expect(find.text('Play'), findsOneWidget);
      await tester.ensureVisible(find.text('Play'));
      await tester.tap(find.text('Play'));
      await tester.pumpAndSettle();
      expect(video.plays, 1);
      await tester.tap(find.text('Captions off'));
      await tester.pumpAndSettle();
      tester.view.physicalSize = const Size(390, 900);
      await tester.pumpAndSettle();
      expect(video.assets, hasLength(1));
      expect(video.disposed, 0);
      expect(find.text('Captions on'), findsOneWidget);
      tester.view.physicalSize = const Size(1100, 1000);
      await tester.pumpAndSettle();
      expect(video.assets, hasLength(1));
      expect(find.text('Captions on'), findsOneWidget);
      final pauses = video.pauses;
      await tester.tap(find.text('Back to History Lab'));
      await tester.pumpAndSettle();
      expect(video.pauses, greaterThan(pauses));
      expect(find.byKey(const Key('history-lab-home')), findsOneWidget);
      Navigator.of(
        tester.element(find.byKey(const Key('history-lab-home'))),
      ).pop();
      await tester.pumpAndSettle();
      expect(video.plays, 1);
      expect(find.text('Play'), findsOneWidget);
      await tester.pumpWidget(const SizedBox());
      await tester.pumpAndSettle();
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 20)),
      );
      expect(video.disposed, 1);
    },
  );

  testWidgets('history feature gate and unknown film are honest', (
    tester,
  ) async {
    await tester.pumpWidget(_app(initialRoute: HistoryFilm.route));
    await tester.pumpAndSettle();
    expect(find.text('History Lab unavailable'), findsOneWidget);
    expect(find.text('Play'), findsNothing);
    await tester.pumpWidget(const SizedBox());
    await tester.pumpWidget(
      _app(initialRoute: '/learn/history/not-a-film', v2LearningStudio: true),
    );
    await tester.pumpAndSettle();
    expect(find.text('That film is not available.'), findsOneWidget);
    expect(find.text('Play'), findsNothing);
  });

  testWidgets(
    'History Lab library stays usable at 320px and 200 percent text',
    (tester) async {
      _setSize(tester, const Size(320, 900));
      tester.platformDispatcher.textScaleFactorTestValue = 2;
      addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
      await tester.pumpWidget(
        _app(initialRoute: '/learn/history', v2LearningStudio: true),
      );
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.byKey(const Key('watch-iloveyou')));
      expect(find.text(HistoryFilm.title), findsOneWidget);
      expect(find.text('Watch story'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets('enabled Learning Studio opens the game home and a game route', (
    tester,
  ) async {
    _setSize(tester, const Size(800, 700));
    await tester.pumpWidget(
      _app(initialRoute: '/learn/games', v2LearningStudio: true),
    );
    for (
      var frame = 0;
      frame < 50 &&
          find.byKey(const Key('learning-game-home')).evaluate().isEmpty;
      frame++
    ) {
      await tester.pump(const Duration(milliseconds: 100));
    }
    expect(find.byKey(const Key('learning-game-home')), findsOneWidget);

    await tester.pumpWidget(const SizedBox.shrink());
    await tester.pumpWidget(
      _app(initialRoute: '/learn/games/url_detective', v2LearningStudio: true),
    );
    for (
      var frame = 0;
      frame < 50 &&
          find
              .byKey(const Key('learning-game-url_detective'))
              .evaluate()
              .isEmpty;
      frame++
    ) {
      await tester.pump(const Duration(milliseconds: 100));
    }
    expect(
      find.byKey(const Key('learning-game-url_detective')),
      findsOneWidget,
    );
    expect(find.text('URL Detective'), findsWidgets);
  });

  testWidgets('game review route preserves its requested first scenario', (
    tester,
  ) async {
    _setSize(tester, const Size(800, 700));
    await tester.pumpWidget(
      _app(
        initialRoute: '/learn/games/what_would_you_do?scenario=wwyd_school',
        v2LearningStudio: true,
      ),
    );
    for (
      var frame = 0;
      frame < 50 && find.byKey(const Key('game-start')).evaluate().isEmpty;
      frame++
    ) {
      await tester.pump(const Duration(milliseconds: 100));
    }
    final start = find.byKey(const Key('game-start'));
    await tester.ensureVisible(start);
    await tester.pump();
    await tester.tap(start);
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('ensemble-scene-wwyd_school')), findsOneWidget);
  });

  testWidgets('enabled Learning Studio opens a dynamic bundled lesson route', (
    tester,
  ) async {
    _setSize(tester, const Size(800, 700));
    await tester.pumpWidget(
      _app(
        initialRoute: '/learn/lesson/phishing_basics',
        v2LearningStudio: true,
      ),
    );
    // The app shell owns intentionally repeating ambient motion, so this route
    // test advances only bounded frames while waiting for the bundled asset.
    final lessonFinder = find.byKey(
      const Key('closure-lesson-phishing_basics'),
    );
    for (
      var frame = 0;
      frame < 50 && lessonFinder.evaluate().isEmpty;
      frame++
    ) {
      await tester.pump(const Duration(milliseconds: 100));
    }

    expect(lessonFinder, findsOneWidget);
    expect(find.text('What phishing is'), findsOneWidget);
  });

  testWidgets('wide shell exposes five labeled destinations', (tester) async {
    _setSize(tester, const Size(1200, 800));
    await tester.pumpWidget(_app());
    expect(find.byKey(const Key('wide-navigation')), findsOneWidget);
    for (final label in ['Home', 'Analyze', 'Learn', 'Progress', 'History']) {
      expect(find.text(label), findsOneWidget);
    }

    await tester.tap(find.byKey(const Key('analyze-destination')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('unified-analyze-page')), findsOneWidget);
  });

  testWidgets('ordinary narrow shell uses five-destination bottom navigation', (
    tester,
  ) async {
    _setSize(tester, const Size(390, 844));
    await tester.pumpWidget(_app());

    expect(find.byKey(const Key('narrow-navigation')), findsOneWidget);
    expect(find.byKey(const Key('extreme-navigation')), findsNothing);
    await tester.tap(find.byKey(const Key('analyze-destination')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('analyze-email-card')), findsOneWidget);

    await tester.pageBack();
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('home-analyze-button')), findsOneWidget);
  });

  testWidgets('reviewed Home lesson opens the matching existing topic', (
    tester,
  ) async {
    _setSize(tester, const Size(800, 700));
    await tester.pumpWidget(_app());
    await tester.pumpAndSettle();
    await tester.ensureVisible(find.text('Open lesson'));
    await tester.tap(find.text('Open lesson'));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('learn-topic-detail')), findsOneWidget);
    expect(find.text('Understanding URL structure'), findsWidgets);
  });

  testWidgets('320-pixel 200-percent layout uses a labeled drawer', (
    tester,
  ) async {
    _setSize(tester, const Size(320, 720));
    tester.platformDispatcher.textScaleFactorTestValue = 2;
    addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
    await tester.pumpWidget(_app());

    expect(find.byKey(const Key('narrow-navigation')), findsNothing);
    expect(tester.takeException(), isNull);
    await tester.tap(find.byKey(const Key('open-navigation-menu')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('extreme-navigation')), findsOneWidget);
    for (final label in ['Home', 'Analyze', 'Learn', 'Progress', 'History']) {
      expect(find.text(label), findsOneWidget);
    }
    expect(tester.takeException(), isNull);
  });

  testWidgets(
    'signed-out profile menu is labeled, closes with Escape, and restores focus',
    (tester) async {
      _setSize(tester, const Size(800, 700));
      await tester.pumpWidget(_app());

      await tester.tap(find.byKey(const Key('profile-menu')));
      await tester.pumpAndSettle();
      for (final label in [
        'Sign in',
        'Create account',
        'Introduction / Help',
        'Presentation preferences',
      ]) {
        expect(find.text(label), findsOneWidget);
      }

      await tester.sendKeyEvent(LogicalKeyboardKey.escape);
      await tester.pumpAndSettle();
      expect(find.text('Create account'), findsNothing);
      expect(
        Focus.of(
          tester.element(find.byKey(const Key('profile-menu-focus-outline'))),
        ).hasPrimaryFocus,
        isTrue,
      );
    },
  );

  testWidgets(
    'message keyboard order has one profile stop and clear focused controls',
    (tester) async {
      _setSize(tester, const Size(800, 700));
      await tester.pumpWidget(_app(initialRoute: AppRoute.analyzeSms.path));
      await tester.pumpAndSettle();

      final profileOutline = find.byKey(
        const Key('profile-menu-focus-outline'),
      );
      await tester.sendKeyEvent(LogicalKeyboardKey.tab);
      await tester.pump();
      expect(Focus.of(tester.element(profileOutline)).hasPrimaryFocus, isFalse);

      await tester.sendKeyEvent(LogicalKeyboardKey.tab);
      await tester.pump();
      expect(Focus.of(tester.element(profileOutline)).hasPrimaryFocus, isTrue);
      final profileDecoration =
          tester.widget<Container>(profileOutline).decoration! as BoxDecoration;
      expect(
        (profileDecoration.border! as Border).top,
        const BorderSide(color: AppColors.focus, width: 2),
      );

      await tester.sendKeyEvent(LogicalKeyboardKey.tab);
      await tester.pump();
      expect(Focus.of(tester.element(find.text('Email'))).hasFocus, isTrue);

      await tester.sendKeyEvent(LogicalKeyboardKey.tab);
      await tester.pump();
      expect(Focus.of(tester.element(find.text('SMS'))).hasFocus, isTrue);

      await tester.sendKeyEvent(LogicalKeyboardKey.tab);
      await tester.pump();
      expect(
        Focus.of(
          tester.element(find.byKey(const Key('message-body-field'))),
        ).hasFocus,
        isTrue,
      );
    },
  );

  testWidgets('Home introduction prompt dismisses while profile keeps replay', (
    tester,
  ) async {
    _setSize(tester, const Size(800, 700));
    final preferences = PresentationPreferencesController(
      PresentationPreferenceStore(MemoryPresentationPreferenceBackend()),
    );
    await tester.pumpWidget(_app(presentationPreferences: preferences));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('home-introduction-prompt')), findsOneWidget);
    await tester.ensureVisible(find.byKey(const Key('dismiss-introduction')));
    await tester.tap(find.byKey(const Key('dismiss-introduction')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('home-introduction-prompt')), findsNothing);
    expect(
      preferences.preferences.onboardingStatus,
      OnboardingStatus.dismissed,
    );

    await tester.tap(find.byKey(const Key('profile-menu')));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Introduction / Help'));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('introduction-page')), findsOneWidget);
  });

  testWidgets('profile preferences route exposes reduced-motion control', (
    tester,
  ) async {
    _setSize(tester, const Size(800, 700));
    await tester.pumpWidget(_app());
    await tester.tap(find.byKey(const Key('profile-menu')));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Presentation preferences'));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('preferences-page')), findsOneWidget);
    expect(find.byKey(const Key('reduce-motion-setting')), findsOneWidget);
  });

  testWidgets('profile Sign in is unambiguous beside a private-page prompt', (
    tester,
  ) async {
    _setSize(tester, const Size(800, 700));
    final account = AccountController(_UnusedAccountGateway())
      ..initialized = true
      ..sessionReady = true;
    await tester.pumpWidget(
      _app(initialRoute: AppRoute.history.path, accountController: account),
    );
    await tester.pumpAndSettle();
    expect(find.text('Sign in'), findsOneWidget);

    await tester.tap(find.byKey(const Key('profile-menu')));
    await tester.pumpAndSettle();
    expect(find.text('Sign in'), findsNWidgets(2));
    await tester.tap(find.byKey(const Key('profile-sign-in')));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('account-login')), findsOneWidget);
    expect(
      tester.getSize(find.byKey(const Key('narrow-navigation'))).height,
      80,
    );
    expect(
      tester.getRect(find.byKey(const Key('account-login'))).top,
      lessThan(700),
    );
  });

  testWidgets('signed-in profile menu is simple and omits private identity', (
    tester,
  ) async {
    _setSize(tester, const Size(800, 700));
    final account = AccountController(_UnusedAccountGateway())
      ..initialized = true
      ..sessionReady = true
      ..user = const AccountUser(
        userId: 'test-user-id',
        email: 'private@example.test',
        emailVerified: false,
      );
    await tester.pumpWidget(_app(accountController: account));

    await tester.tap(find.byKey(const Key('profile-menu')));
    await tester.pumpAndSettle();
    for (final label in [
      'Account',
      'Settings / Preferences',
      'Introduction / Help',
      'Log out',
    ]) {
      expect(find.text(label), findsOneWidget);
    }
    expect(find.text('private@example.test'), findsNothing);
    expect(find.text('Delete account'), findsNothing);
  });

  testWidgets('empty analyzer navigation does not ask for confirmation', (
    tester,
  ) async {
    _setSize(tester, const Size(390, 844));
    await tester.pumpWidget(_app(initialRoute: AppRoute.analyzeEmail.path));

    await tester.tap(find.byKey(const Key('learn-destination')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('discard-private-input-dialog')), findsNothing);
    expect(find.byKey(const Key('learn-topic-list')), findsOneWidget);
  });

  testWidgets(
    'message input can cancel or confirm discard and never transfers',
    (tester) async {
      _setSize(tester, const Size(390, 844));
      await tester.pumpWidget(_app(initialRoute: AppRoute.analyzeEmail.path));
      await tester.enterText(
        find.byKey(const Key('message-body-field')),
        'Private unfinished fixture message',
      );

      await tester.tap(find.byKey(const Key('learn-destination')));
      await tester.pumpAndSettle();
      expect(
        find.byKey(const Key('discard-private-input-dialog')),
        findsOneWidget,
      );
      await tester.tap(find.byKey(const Key('keep-editing-button')));
      await tester.pumpAndSettle();
      expect(find.text('Private unfinished fixture message'), findsOneWidget);

      await tester.tap(find.byKey(const Key('learn-destination')));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const Key('discard-input-button')));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('learn-topic-list')), findsOneWidget);

      await tester.tap(find.byKey(const Key('analyze-destination')));
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.byKey(const Key('analyze-email-card')));
      await tester.tap(find.byKey(const Key('analyze-email-card')));
      await tester.pumpAndSettle();
      final field = tester.widget<TextFormField>(
        find.byKey(const Key('message-body-field')),
      );
      expect(field.controller?.text, isEmpty);
    },
  );

  testWidgets('selected QR image requires confirmation before disposal', (
    tester,
  ) async {
    _setSize(tester, const Size(390, 844));
    await tester.pumpWidget(_app(initialRoute: AppRoute.analyzeQr.path));
    await tester.tap(find.byKey(const Key('choose-qr-button')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('qr-preview')), findsOneWidget);

    await tester.tap(find.byKey(const Key('history-destination')));
    await tester.pumpAndSettle();
    expect(
      find.byKey(const Key('discard-private-input-dialog')),
      findsOneWidget,
    );
    await tester.tap(find.byKey(const Key('discard-input-button')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('history-page')), findsOneWidget);
  });

  testWidgets('raw analyzer input is not restored after app restart', (
    tester,
  ) async {
    _setSize(tester, const Size(390, 844));
    await tester.pumpWidget(_app(initialRoute: AppRoute.analyzeSms.path));
    await tester.enterText(
      find.byKey(const Key('message-body-field')),
      'Private restart fixture',
    );

    await tester.pumpWidget(const SizedBox());
    await tester.pumpWidget(_app(initialRoute: AppRoute.analyzeSms.path));
    await tester.pumpAndSettle();
    final field = tester.widget<TextFormField>(
      find.byKey(const Key('message-body-field')),
    );
    expect(field.controller?.text, isEmpty);
  });
}
