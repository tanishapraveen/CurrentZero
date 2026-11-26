import 'package:flutter/material.dart';

enum AppDestination {
  home('Home', Icons.home_outlined, Icons.home),
  analyze('Analyze', Icons.manage_search_outlined, Icons.manage_search),
  learn('Learn', Icons.school_outlined, Icons.school),
  progress('Progress', Icons.insights_outlined, Icons.insights),
  history('History', Icons.history_outlined, Icons.history);

  const AppDestination(this.label, this.icon, this.selectedIcon);

  final String label;
  final IconData icon;
  final IconData selectedIcon;
}

enum AppRoute {
  home('/', AppDestination.home),
  analyze('/analyze', AppDestination.analyze),
  analyzeLink('/analyze/link', AppDestination.analyze),
  analyzeQr('/analyze/qr', AppDestination.analyze),
  analyzeScreenshot('/analyze/screenshot', AppDestination.analyze),
  analyzeEmail('/analyze/email', AppDestination.analyze),
  analyzeSms('/analyze/sms', AppDestination.analyze),
  learn('/learn', AppDestination.learn),
  learnPath('/learn/path', AppDestination.learn),
  learnLesson('/learn/lesson', AppDestination.learn),
  learnGames('/learn/games', AppDestination.learn),
  learnHistory('/learn/history', AppDestination.learn),
  progress('/progress', AppDestination.progress),
  history('/history', AppDestination.history),
  account('/account', null),
  introduction('/introduction', null),
  preferences('/preferences', null);

  const AppRoute(this.path, this.destination);

  final String path;
  final AppDestination? destination;

  bool get isAnalyzerForm => switch (this) {
    analyzeLink ||
    analyzeQr ||
    analyzeScreenshot ||
    analyzeEmail ||
    analyzeSms => true,
    _ => false,
  };

  static AppRoute fromName(String? name) {
    final normalized = (name ?? '/').split('?').first;
    if (normalized.startsWith('/learn/path/')) return AppRoute.learnPath;
    if (normalized.startsWith('/learn/lesson/')) return AppRoute.learnLesson;
    if (normalized == '/learn/flashcards' ||
        normalized.startsWith('/learn/flashcards/')) {
      return AppRoute.learn;
    }
    if (normalized.startsWith('/learn/games/')) return AppRoute.learnGames;
    if (normalized.startsWith('/learn/history/')) return AppRoute.learnHistory;
    return AppRoute.values.firstWhere(
      (route) => route.path == normalized,
      orElse: () => AppRoute.home,
    );
  }
}

extension AppDestinationRoute on AppDestination {
  AppRoute get route => switch (this) {
    AppDestination.home => AppRoute.home,
    AppDestination.analyze => AppRoute.analyze,
    AppDestination.learn => AppRoute.learn,
    AppDestination.progress => AppRoute.progress,
    AppDestination.history => AppRoute.history,
  };
}
