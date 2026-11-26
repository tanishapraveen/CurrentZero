import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/navigation/app_route.dart';
import 'package:security_analyzer_v1/core/theme/app_theme.dart';
import 'package:security_analyzer_v1/features/home/presentation/home_preview_page.dart';
import 'package:security_analyzer_v1/features/home/presentation/home_preview_scene.dart';

Widget _home({
  ValueChanged<AppRoute>? onNavigate,
  ValueChanged<String>? onOpenPath,
  bool reduceMotion = true,
  double scale = 1,
  bool signedIn = false,
  bool accountsEnabled = true,
  bool learningEnabled = true,
  String? resumeId,
}) => MaterialApp(
  theme: AppTheme.dark,
  home: Builder(
    builder: (context) => MediaQuery(
      data: MediaQuery.of(context).copyWith(
        disableAnimations: reduceMotion,
        textScaler: TextScaler.linear(scale),
      ),
      child: Scaffold(
        body: HomePreviewPage(
          onNavigate: onNavigate ?? (_) {},
          onOpenPath: onOpenPath ?? (_) {},
          signedIn: signedIn,
          accountsEnabled: accountsEnabled,
          learningEnabled: learningEnabled,
          resumeLessonId: resumeId,
          resumeLessonTitle: resumeId == null
              ? null
              : 'Social engineering basics',
        ),
      ),
    ),
  ),
);

void _size(WidgetTester tester, Size size) {
  tester.view.physicalSize = size;
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.resetPhysicalSize);
  addTearDown(tester.view.resetDevicePixelRatio);
}

Future<void> _tap(WidgetTester tester, Finder finder) async {
  await tester.ensureVisible(finder.first);
  await tester.pumpAndSettle();
  await tester.tap(finder.first);
  await tester.pumpAndSettle();
}

void main() {
  testWidgets('top navigation has no invisible keyboard stops', (tester) async {
    _size(tester, const Size(1300, 900));
    await tester.pumpWidget(_home());
    await tester.pumpAndSettle();
    for (final label in ['Check', 'Learn', 'Play', 'Sign in']) {
      await tester.sendKeyEvent(LogicalKeyboardKey.tab);
      await tester.pump();
      expect(
        Focus.of(tester.element(find.text(label))).hasFocus,
        isTrue,
        reason: '$label should receive the next Tab',
      );
    }
  });
  for (final (width, scale) in [
    (320.0, 1.0),
    (390.0, 2.0),
    (768.0, 1.0),
    (1440.0, 1.0),
  ]) {
    testWidgets(
      'homepage lays out at $width px and ${scale}x text without overflow',
      (tester) async {
        _size(tester, Size(width, 900));
        await tester.pumpWidget(_home(scale: scale));
        await tester.pumpAndSettle();
        expect(tester.takeException(), isNull);
        expect(find.text('CurrentZero'), findsOneWidget);
        expect(find.text('Detect something'), findsNWidgets(2));
        expect(find.text('Check something'), findsNothing);
        expect(find.text('A LITTLE CURIOSITY. A SMARTER CLICK.'), findsNothing);
        expect(find.byType(HomePreviewScene), findsOneWidget);
        await tester.ensureVisible(find.text('Curiosity is a good defense.'));
        await tester.pumpAndSettle();
        expect(tester.takeException(), isNull);
        expect(find.textContaining('Research Demonstration'), findsNothing);
        expect(find.textContaining('V2'), findsNothing);
        expect(find.textContaining('General reviewed content'), findsNothing);
        expect(
          find.textContaining('not a personalized recommendation'),
          findsNothing,
        );
      },
    );
  }

  testWidgets(
    'analyzer shortcuts and navigation retain their real destinations',
    (tester) async {
      _size(tester, const Size(1300, 900));
      final routes = <AppRoute>[];
      final paths = <String>[];
      await tester.pumpWidget(
        _home(onNavigate: routes.add, onOpenPath: paths.add),
      );
      await tester.pumpAndSettle();
      for (final (label, route) in [
        ('Detect something', AppRoute.analyze),
        ('Link', AppRoute.analyzeLink),
        ('QR code', AppRoute.analyzeQr),
        ('Email', AppRoute.analyzeEmail),
        ('Text message', AppRoute.analyzeSms),
        ('Sign in', AppRoute.account),
        ('Explore & play', AppRoute.learn),
        ('Display & motion settings', AppRoute.preferences),
      ]) {
        await _tap(tester, find.text(label));
        expect(routes.last, route);
      }
      for (final (label, path) in [
        (
          'Why a scam feels convincing',
          '/learn/lesson/social_engineering_basics',
        ),
        ('Look past a familiar name', '/learn/lesson/suspicious_urls'),
        ('Choose a game', '/learn/games'),
        ('Spot the Red Flags →', '/learn/games/spot_the_red_flags'),
      ]) {
        await _tap(tester, find.text(label));
        expect(paths.last, path);
      }
      expect(find.text('Screenshot'), findsNothing);
    },
  );

  testWidgets(
    'challenge explains related clues and lets the learner try again',
    (tester) async {
      await tester.pumpWidget(_home());
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('home-challenge-feedback')), findsNothing);
      await _tap(tester, find.byKey(const Key('home-challenge-2')));
      expect(find.textContaining('That is a warning sign too'), findsOneWidget);
      await _tap(tester, find.byKey(const Key('home-challenge-0')));
      expect(
        find.textContaining('Look for the words that create a deadline'),
        findsOneWidget,
      );
      await _tap(tester, find.byKey(const Key('home-challenge-1')));
      expect(find.textContaining('Exactly!'), findsOneWidget);
      final button = tester.widget<OutlinedButton>(
        find.byKey(const Key('home-challenge-1')),
      );
      expect(
        button.style!.backgroundColor!.resolve({}),
        const Color(0xffd5f2e2),
      );
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets(
    'reduced motion reveals the complete explanation without a ticker',
    (tester) async {
      await tester.pumpWidget(_home());
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('home-motion-control')), findsNothing);
      final explanation = find.byKey(const Key('home-clue-explanation'));
      final opacity = tester.widget<Opacity>(
        find.ancestor(of: explanation, matching: find.byType(Opacity)).first,
      );
      expect(opacity.opacity, 1);
      expect(tester.binding.transientCallbackCount, 0);
    },
  );

  testWidgets('animation can pause, resume, finish, and replay', (
    tester,
  ) async {
    _size(tester, const Size(1300, 900));
    await tester.pumpWidget(_home(reduceMotion: false));
    await tester.pump(const Duration(seconds: 1));
    await tester.tap(find.byTooltip('Pause message animation'));
    await tester.pump();
    expect(find.byTooltip('Play message animation'), findsOneWidget);
    await tester.pump(const Duration(seconds: 10));
    expect(find.byTooltip('Play message animation'), findsOneWidget);
    await tester.tap(find.byTooltip('Play message animation'));
    await tester.pumpAndSettle();
    expect(find.byTooltip('Replay message animation'), findsOneWidget);
    await tester.tap(find.byTooltip('Replay message animation'));
    await tester.pump();
    expect(find.byTooltip('Pause message animation'), findsOneWidget);
    await tester.pumpWidget(const SizedBox());
    expect(tester.takeException(), isNull);
  });

  testWidgets(
    'account and continuation labels depend on actual provided state',
    (tester) async {
      await tester.pumpWidget(_home());
      expect(find.text('Continue learning'), findsNothing);
      expect(find.text('Progress'), findsNothing);
      final paths = <String>[];
      await tester.pumpWidget(
        _home(
          signedIn: true,
          resumeId: 'social_engineering_basics',
          onOpenPath: paths.add,
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('Sign in'), findsNothing);
      expect(find.text('Your account'), findsOneWidget);
      expect(find.text('Progress'), findsOneWidget);
      await _tap(tester, find.text('Continue learning'));
      expect(paths.single, '/learn/lesson/social_engineering_basics');
    },
  );

  testWidgets(
    'disabled account and studio features are not advertised as available',
    (tester) async {
      final routes = <AppRoute>[];
      await tester.pumpWidget(
        _home(
          accountsEnabled: false,
          learningEnabled: false,
          onNavigate: routes.add,
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('Sign in'), findsNothing);
      expect(find.text('Play'), findsNothing);
      expect(find.text('Choose a game'), findsNothing);
      await _tap(tester, find.text('Look past a familiar name'));
      expect(routes.single, AppRoute.learn);
    },
  );
}
