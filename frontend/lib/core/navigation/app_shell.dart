import 'dart:async';

import 'package:flutter/material.dart';

import '../../features/accounts/application/account_controller.dart';
import '../../features/accounts/presentation/account_page.dart';
import '../../features/accounts/presentation/private_summary_pages.dart';
import '../../features/analysis_workspace/presentation/unified_analyze_page.dart';
import '../../features/education/data/education_api.dart';
import '../../features/education/presentation/learn_page.dart';
import '../../features/history_lab/presentation/history_lab_page.dart';
import '../../features/home/presentation/byte_home.dart';
import '../../features/home/presentation/home_page.dart';
import '../../features/home/presentation/home_preview_page.dart';
import '../../features/learning_studio/application/learning_studio_controller.dart';
import '../../features/learning_studio/presentation/case_plans.dart';
import '../../features/learning_studio/presentation/learning_studio_page.dart';
import '../../features/message_analysis/data/message_analysis_api.dart';
import '../../features/message_analysis/domain/message_models.dart';
import '../../features/message_analysis/presentation/message_analysis_page.dart';
import '../../features/onboarding/presentation/introduction_page.dart';
import '../../features/preferences/presentation/preferences_page.dart';
import '../../features/qr_analysis/application/qr_analysis_controller.dart';
import '../../features/qr_analysis/data/qr_analysis_api.dart';
import '../../features/qr_analysis/presentation/qr_analysis_page.dart';
import '../../features/results_experience/data/result_experience_api.dart';
import '../../features/results_experience/presentation/result_discovery_widgets.dart';
import '../../features/results_experience/presentation/result_input_comparison.dart';
import '../../features/screenshot_analysis/application/screenshot_analysis_controller.dart';
import '../../features/screenshot_analysis/data/screenshot_analysis_api.dart';
import '../../features/screenshot_analysis/presentation/screenshot_analysis_page.dart';
import '../../features/url_analysis/data/url_analysis_api.dart';
import '../../features/url_analysis/presentation/url_analysis_page.dart';
import '../config/product_identity.dart';
import '../design_system/app_components.dart';
import '../design_system/app_mark.dart';
import '../design_system/design_tokens.dart';
import '../preferences/presentation_preferences.dart';
import 'app_route.dart';
import 'preview_links.dart'
    if (dart.library.js_interop) 'preview_links_web.dart';

class AppShell extends StatefulWidget {
  const AppShell({
    required this.route,
    required this.routeName,
    this.routeArguments,
    required this.urlGateway,
    required this.qrGateway,
    required this.messageGateway,
    required this.educationGateway,
    required this.learnGateway,
    required this.qrImagePicker,
    this.screenshotGateway,
    this.screenshotImagePicker,
    this.screenshotEducationGateway,
    required this.presentationPreferences,
    this.accountController,
    this.accountSystemEnabled = true,
    this.learningStudioController,
    required this.v2LearningStudioEnabled,
    this.homeRedesignPreviewEnabled = false,
    super.key,
  });

  final AppRoute route;
  final String routeName;
  final Object? routeArguments;
  final UrlAnalysisGateway urlGateway;
  final QrAnalysisGateway qrGateway;
  final MessageAnalysisGateway messageGateway;
  final EducationGateway educationGateway;
  final LearnGateway learnGateway;
  final QrImagePicker qrImagePicker;
  final ScreenshotAnalysisGateway? screenshotGateway;
  final ScreenshotImagePicker? screenshotImagePicker;
  final HttpEducationGateway? screenshotEducationGateway;
  final PresentationPreferencesController presentationPreferences;
  final AccountController? accountController;
  final bool accountSystemEnabled;
  final LearningStudioController? learningStudioController;
  final bool v2LearningStudioEnabled;
  final bool homeRedesignPreviewEnabled;

  @override
  State<AppShell> createState() => _AppShellState();
}

class _AppShellState extends State<AppShell> {
  List<AppDestination> get _destinations => widget.accountSystemEnabled
      ? AppDestination.values
      : const [
          AppDestination.home,
          AppDestination.analyze,
          AppDestination.learn,
        ];
  bool _hasMeaningfulUnsentInput = false;
  final _historyBodyKey = GlobalKey();

  @override
  void initState() {
    super.initState();
    widget.presentationPreferences.addListener(_onPreferencesChanged);
    final account = widget.accountController;
    if (account != null) {
      account.addListener(_onAccountChanged);
      if (!account.initialized) unawaited(account.initialize());
    }
  }

  @override
  void didUpdateWidget(covariant AppShell oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.presentationPreferences != widget.presentationPreferences) {
      oldWidget.presentationPreferences.removeListener(_onPreferencesChanged);
      widget.presentationPreferences.addListener(_onPreferencesChanged);
    }
    if (oldWidget.accountController == widget.accountController) return;
    oldWidget.accountController?.removeListener(_onAccountChanged);
    final account = widget.accountController;
    account?.addListener(_onAccountChanged);
    if (account != null && !account.initialized) {
      unawaited(account.initialize());
    }
  }

  @override
  void dispose() {
    widget.accountController?.removeListener(_onAccountChanged);
    widget.presentationPreferences.removeListener(_onPreferencesChanged);
    super.dispose();
  }

  void _onAccountChanged() {
    widget.learningStudioController?.accountStateChanged();
    if (mounted) setState(() {});
  }

  void _onPreferencesChanged() {
    if (mounted) setState(() {});
  }

  void _onUnsentInputChanged(bool value) {
    if (_hasMeaningfulUnsentInput == value || !mounted) return;
    setState(() => _hasMeaningfulUnsentInput = value);
  }

  Future<bool> _confirmDiscard() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        key: const Key('discard-private-input-dialog'),
        title: const Text('Discard unfinished input?'),
        content: const Text(
          'This private text or image will be cleared before you leave this analyzer.',
        ),
        actions: [
          TextButton(
            key: const Key('keep-editing-button'),
            onPressed: () => Navigator.pop(dialogContext, false),
            child: const Text('Keep editing'),
          ),
          FilledButton(
            key: const Key('discard-input-button'),
            onPressed: () => Navigator.pop(dialogContext, true),
            child: const Text('Discard and leave'),
          ),
        ],
      ),
    );
    return confirmed ?? false;
  }

  Future<void> _navigate(AppRoute route, {Object? arguments}) async {
    if (route == widget.route) return;
    if (!widget.route.isAnalyzerForm &&
        route.isAnalyzerForm &&
        openHostedTool(route.path)) {
      return;
    }
    if (widget.route.isAnalyzerForm && _hasMeaningfulUnsentInput) {
      if (!await _confirmDiscard()) return;
      if (!mounted) return;
      setState(() => _hasMeaningfulUnsentInput = false);
    }
    if (!mounted) return;
    if (widget.route.isAnalyzerForm) {
      await Navigator.of(
        context,
      ).pushReplacementNamed(route.path, arguments: arguments);
    } else {
      await Navigator.of(context).pushNamed(route.path, arguments: arguments);
    }
  }

  Future<void> _navigateNamed(String routeName) async {
    if (widget.route.isAnalyzerForm && _hasMeaningfulUnsentInput) {
      if (!await _confirmDiscard() || !mounted) return;
      setState(() => _hasMeaningfulUnsentInput = false);
    }
    if (!mounted || routeName == widget.routeName) return;
    if (routeName == '/learn/history' && openHostedTool(routeName)) return;
    if (widget.route.isAnalyzerForm) {
      await Navigator.of(context).pushReplacementNamed(routeName);
    } else {
      await Navigator.of(context).pushNamed(routeName);
    }
  }

  Future<void> _handleBlockedBack() async {
    if (!await _confirmDiscard() || !mounted) return;
    setState(() => _hasMeaningfulUnsentInput = false);
    Navigator.of(context).pop();
  }

  @override
  Widget build(BuildContext context) {
    const useByte = bool.fromEnvironment(
      'ENABLE_BYTE_HOME',
      defaultValue: bool.fromEnvironment('ENABLE_BYTE_LESSONS'),
    );
    final learning = widget.learningStudioController;
    if (widget.route == AppRoute.home &&
        useByte &&
        widget.v2LearningStudioEnabled &&
        learning != null) {
      return ByteHome(
        studio: learning,
        jumpToDaily: Uri.tryParse(widget.routeName)?.queryParameters['daily'] == '1',
        onNavigate: (path) => unawaited(_navigateNamed(path)),
        accountEnabled: widget.accountSystemEnabled,
        profile: _ProfileMenu(
          accountsEnabled: widget.accountSystemEnabled,
          controller: widget.accountController,
          compact: true,
          onOpenAccount: () => _navigate(AppRoute.account),
          onOpenIntroduction: () => _navigate(AppRoute.introduction),
          onOpenPreferences: () => _navigate(AppRoute.preferences),
        ),
      );
    }
    if (widget.route == AppRoute.learnLesson && widget.v2LearningStudioEnabled &&
        learning != null && const bool.fromEnvironment('ENABLE_BYTE_LESSONS')) {
      final uri = Uri.tryParse(widget.routeName);
      if (uri != null && uri.queryParameters['mode'] != 'classic' &&
          casePlans.containsKey(uri.pathSegments.lastOrNull)) {
        return Scaffold(
          backgroundColor: const Color(0xff080e1b),
          body: SafeArea(child: _bodyForRoute()),
        );
      }
    }
    if ((widget.route == AppRoute.learn || widget.route == AppRoute.learnPath) &&
        const bool.fromEnvironment('ENABLE_BYTE_LESSONS') &&
        widget.v2LearningStudioEnabled && learning != null &&
        Uri.tryParse(widget.routeName)?.queryParameters['mode'] != 'classic') {
      final width = MediaQuery.sizeOf(context).width;
      final edge = width < 600 ? 18.0 : width < 900 ? 32.0 : 52.0;
      final room = (width - edge * 2).clamp(0.0, 1152.0);
      return Scaffold(
        backgroundColor: const Color(0xff080e1b),
        body: SafeArea(
          child: Column(children: [
            ListenableBuilder(
              listenable: learning.daily,
              builder: (context, _) => ByteHeader(
                side: (width - room) / 2,
                selected: '/learn',
                compact: room < 895 * MediaQuery.textScalerOf(context).scale(16).clamp(16.0, 48.0) / 16,
                dailyDone: learning.daily.dailyDone,
                accounts: widget.accountSystemEnabled,
                profile: _ProfileMenu(
                  accountsEnabled: widget.accountSystemEnabled,
                  controller: widget.accountController,
                  compact: true,
                  onOpenAccount: () => _navigate(AppRoute.account),
                  onOpenIntroduction: () => _navigate(AppRoute.introduction),
                  onOpenPreferences: () => _navigate(AppRoute.preferences),
                ),
                onGo: (path) => unawaited(_navigateNamed(path == 'daily' ? '/?daily=1' : path)),
              ),
            ),
            Expanded(child: _bodyForRoute()),
          ]),
        ),
      );
    }
    if (widget.route == AppRoute.home && widget.homeRedesignPreviewEnabled) {
      return Scaffold(
        key: const Key('home-redesign-shell'),
        body: SafeArea(
          child: FocusTraversalGroup(
            child: ListenableBuilder(
              listenable:
                  widget.learningStudioController ??
                  const AlwaysStoppedAnimation<bool>(false),
              builder: (context, _) {
                final studio = widget.learningStudioController;
                final unfinished = studio?.visitedLessonIds.where(
                  (id) => !studio.completedLessonIds.contains(id),
                );
                final resume = unfinished != null && unfinished.isNotEmpty
                    ? studio?.catalog?.lesson(unfinished.last)
                    : null;
                return HomePreviewPage(
                  onNavigate: (route) => unawaited(_navigate(route)),
                  onOpenPath: (path) => unawaited(_navigateNamed(path)),
                  signedIn: widget.accountController?.signedIn ?? false,
                  accountsEnabled: widget.accountController != null,
                  learningEnabled: widget.v2LearningStudioEnabled,
                  screenshotEnabled: const bool.fromEnvironment(
                    'ENABLE_SCREENSHOT_ANALYSIS',
                  ),
                  resumeLessonId: resume?.lessonId,
                  resumeLessonTitle: resume?.title,
                );
              },
            ),
          ),
        ),
      );
    }
    final width = MediaQuery.sizeOf(context).width;
    final wide = width >= AppLayout.railBreakpoint;
    final topNavigation =
        wide && MediaQuery.textScalerOf(context).scale(16) < 24;
    final extreme = width <= AppLayout.extremeNavigationBreakpoint;
    // Keep the film decoder and its captions/position intact when responsive
    // navigation or the page frame changes.
    final body = widget.route == AppRoute.learnHistory
        ? KeyedSubtree(key: _historyBodyKey, child: _bodyForRoute())
        : ResultLearningLink(
            enabled: widget.v2LearningStudioEnabled,
            openLesson: (id) => unawaited(_navigateNamed('/learn/lesson/$id')),
            child: ResultComparisonScope(
              urlGateway: widget.urlGateway,
              messageGateway: widget.messageGateway,
              child: _bodyForRoute(),
            ),
          );

    return PopScope<void>(
      canPop: !_hasMeaningfulUnsentInput,
      onPopInvokedWithResult: (didPop, _) {
        if (!didPop && _hasMeaningfulUnsentInput) {
          unawaited(_handleBlockedBack());
        }
      },
      child: Scaffold(
        key: const Key('v2-app-shell'),
        backgroundColor:
            widget.route.isAnalyzerForm || widget.route == AppRoute.analyze
            ? ResultPalette.ink
            : null,
        appBar: AppBar(
          backgroundColor:
              widget.route.isAnalyzerForm || widget.route == AppRoute.analyze
              ? ResultPalette.ink
              : null,
          toolbarHeight: 72,
          bottom: topNavigation
              ? PreferredSize(
                  preferredSize: const Size.fromHeight(64),
                  child: _WideNavigation(
                    destinations: _destinations,
                    selected: widget.route.destination,
                    onSelected: (destination) =>
                        unawaited(_navigate(destination.route)),
                  ),
                )
              : null,
          leading: extreme
              ? Builder(
                  builder: (context) => IconButton(
                    key: const Key('open-navigation-menu'),
                    tooltip: 'Open navigation menu',
                    onPressed: Scaffold.of(context).openDrawer,
                    icon: const Icon(Icons.menu),
                  ),
                )
              : null,
          title: const _AppTitle(),
          actions: [
            _ProfileMenu(
              accountsEnabled: widget.accountSystemEnabled,
              controller: widget.accountController,
              compact: width < 520,
              onOpenAccount: () => _navigate(AppRoute.account),
              onOpenIntroduction: () => _navigate(AppRoute.introduction),
              onOpenPreferences: () => _navigate(AppRoute.preferences),
            ),
            const SizedBox(width: AppSpacing.xs),
          ],
        ),
        drawer: extreme
            ? _ExtremeNavigation(
                destinations: _destinations,
                selected: widget.route.destination,
                onSelected: (destination) {
                  Navigator.of(context).pop();
                  unawaited(_navigate(destination.route));
                },
              )
            : null,
        body: SafeArea(
          child: Semantics(
            container: true,
            scopesRoute: true,
            namesRoute: true,
            explicitChildNodes: true,
            label: _routeLabel(widget.route),
            child: FocusTraversalGroup(child: body),
          ),
        ),
        bottomNavigationBar: !topNavigation && !extreme
            ? _NarrowNavigation(
                destinations: _destinations,
                selected: widget.route.destination,
                onSelected: (destination) =>
                    unawaited(_navigate(destination.route)),
              )
            : null,
      ),
    );
  }

  Widget _bodyForRoute() {
    // Old bookmarks return to the available detectors while screenshots are hidden.
    if (widget.route == AppRoute.analyzeScreenshot &&
        !const bool.fromEnvironment('ENABLE_SCREENSHOT_ANALYSIS')) {
      return UnifiedAnalyzePage(onOpen: _navigate);
    }
    if (!widget.accountSystemEnabled &&
        const {
          AppRoute.account,
          AppRoute.history,
          AppRoute.progress,
        }.contains(widget.route)) {
      return const _UnavailablePage(
        title: 'Guest edition',
        message:
            'Explore the detectors, lessons, and games without an account.',
      );
    }
    if (widget.route.isAnalyzerForm && !_analysisSessionReady) {
      return _SessionGate(
        controller: widget.accountController!,
        onRetry: widget.accountController!.initialize,
      );
    }
    return switch (widget.route) {
      AppRoute.home => HomePage(
        learnGateway: widget.learnGateway,
        accountController: widget.accountController,
        onAnalyze: () => _navigate(AppRoute.analyze),
        onOpenAnalyzer: _navigate,
        onOpenLearn: () => _navigate(AppRoute.learn),
        onOpenLesson: (topicId) =>
            _navigate(AppRoute.learn, arguments: topicId),
        onOpenProgress: () => _navigate(AppRoute.progress),
        onOpenHistory: () => _navigate(AppRoute.history),
        onOpenAccount: () => _navigate(AppRoute.account),
        showIntroductionPrompt:
            widget.presentationPreferences.loaded &&
            widget.presentationPreferences.preferences.shouldOfferOnboarding(
              PresentationPreferenceStore.currentOnboardingVersion,
            ),
        onOpenIntroduction: () => _navigate(AppRoute.introduction),
        onDismissIntroduction: widget.presentationPreferences.dismissOnboarding,
      ),
      AppRoute.analyze => UnifiedAnalyzePage(onOpen: _navigate),
      AppRoute.analyzeLink => UrlAnalysisPage(
        gateway: widget.urlGateway,
        educationGateway: widget.educationGateway,
        accountController: widget.accountController,
        onUnsentInputChanged: _onUnsentInputChanged,
      ),
      AppRoute.analyzeQr => QrAnalysisPage(
        gateway: widget.qrGateway,
        imagePicker: widget.qrImagePicker,
        educationGateway: widget.educationGateway,
        accountController: widget.accountController,
        onUnsentInputChanged: _onUnsentInputChanged,
      ),
      AppRoute.analyzeScreenshot =>
        const bool.fromEnvironment(
              'ENABLE_SCREENSHOT_ANALYSIS',
              defaultValue: false,
            )
            ? ScreenshotAnalysisPage(
                gateway: widget.screenshotGateway!,
                imagePicker: widget.screenshotImagePicker!,
                resultGateway:
                    widget.screenshotEducationGateway
                        as ResultExperienceGateway,
                educationGateway: widget.screenshotEducationGateway!,
                accountController: widget.accountController,
                onUnsentInputChanged: _onUnsentInputChanged,
              )
            : UnifiedAnalyzePage(onOpen: _navigate),
      AppRoute.analyzeEmail || AppRoute.analyzeSms => MessageAnalysisPage(
        gateway: widget.messageGateway,
        educationGateway: widget.educationGateway,
        accountController: widget.accountController,
        initialMessageType: widget.route == AppRoute.analyzeSms
            ? MessageType.sms
            : MessageType.email,
        onUnsentInputChanged: _onUnsentInputChanged,
      ),
      AppRoute.learnHistory =>
        widget.v2LearningStudioEnabled
            ? HistoryLabPage(
                location: widget.routeName,
                onNavigate: (name) => unawaited(_navigateNamed(name)),
              )
            : const _UnavailablePage(
                title: 'History Lab unavailable',
                message: 'This feature is disabled in this build.',
              ),
      AppRoute.learn ||
      AppRoute.learnPath ||
      AppRoute.learnLesson ||
      AppRoute.learnGames =>
        widget.v2LearningStudioEnabled &&
                widget.learningStudioController != null
            ? LearningStudioPage(
                controller: widget.learningStudioController!,
                initialLocation: widget.routeName,
                onNavigate: (name) => unawaited(_navigateNamed(name)),
              )
            : widget.route == AppRoute.learn
            ? LearnPage(
                gateway: widget.learnGateway,
                initialTopicId: widget.routeArguments is String
                    ? widget.routeArguments! as String
                    : null,
              )
            : const _UnavailablePage(
                title: 'Learning Studio unavailable',
                message: 'This feature is disabled in this build.',
              ),
      AppRoute.progress => ProgressPage(
        controller: widget.accountController,
        onOpenAccount: () => _navigate(AppRoute.account),
        onOpenLearn: () => _navigate(AppRoute.learn),
      ),
      AppRoute.history => HistoryPage(
        controller: widget.accountController,
        onOpenAccount: () => _navigate(AppRoute.account),
      ),
      AppRoute.account =>
        widget.accountController == null
            ? const _UnavailablePage(
                title: 'Account system unavailable',
                message: 'Accounts are disabled in this build configuration.',
              )
            : AccountPage(controller: widget.accountController!),
      AppRoute.introduction => IntroductionPage(
        preferences: widget.presentationPreferences,
        onFinished: () =>
            Navigator.of(context).pushReplacementNamed(AppRoute.home.path),
      ),
      AppRoute.preferences => PreferencesPage(
        controller: widget.presentationPreferences,
      ),
    };
  }

  bool get _analysisSessionReady {
    final account = widget.accountController;
    return account == null || account.sessionReady;
  }
}

String _routeLabel(AppRoute route) => switch (route) {
  AppRoute.home => 'Home',
  AppRoute.analyze => 'Choose an analyzer',
  AppRoute.analyzeLink => 'Link analyzer',
  AppRoute.analyzeQr => 'QR analyzer',
  AppRoute.analyzeScreenshot => 'Screenshot analyzer',
  AppRoute.analyzeEmail => 'Email analyzer',
  AppRoute.analyzeSms => 'SMS analyzer',
  AppRoute.learn => 'Learn',
  AppRoute.learnPath => 'Learning path',
  AppRoute.learnLesson => 'Learning lesson',
  AppRoute.learnGames => 'Learning games',
  AppRoute.learnHistory => 'History Lab',
  AppRoute.progress => 'Progress',
  AppRoute.history => 'History',
  AppRoute.account => 'Account',
  AppRoute.introduction => 'Introduction',
  AppRoute.preferences => 'Presentation preferences',
};

class _AppTitle extends StatelessWidget {
  const _AppTitle();

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        const AppMark(size: 44),
        const SizedBox(width: AppSpacing.sm),
        Expanded(
          child: Tooltip(
            message: ProductIdentity.displayName,
            child: Semantics(
              label: ProductIdentity.displayName,
              excludeSemantics: true,
              child: const Text(
                ProductIdentity.displayName,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(fontSize: 17, fontWeight: FontWeight.w800),
              ),
            ),
          ),
        ),
      ],
    );
  }
}

class _WideNavigation extends StatelessWidget {
  const _WideNavigation({
    required this.destinations,
    required this.selected,
    required this.onSelected,
  });

  final List<AppDestination> destinations;
  final AppDestination? selected;
  final ValueChanged<AppDestination> onSelected;

  @override
  Widget build(BuildContext context) {
    return Container(
      key: const Key('wide-navigation'),
      padding: const EdgeInsets.fromLTRB(24, 0, 24, 12),
      decoration: const BoxDecoration(
        border: Border(bottom: BorderSide(color: AppColors.subtleBorder)),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          for (final destination in destinations)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 8),
              child: Semantics(
                selected: destination == selected,
                child: TextButton.icon(
                  key: Key('${destination.name}-destination'),
                  style: TextButton.styleFrom(
                    foregroundColor: destination == selected
                        ? AppColors.canvas
                        : AppColors.text,
                    backgroundColor: destination == selected
                        ? AppColors.action
                        : Colors.transparent,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 20,
                      vertical: 16,
                    ),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(28),
                    ),
                  ),
                  onPressed: () => onSelected(destination),
                  icon: Icon(destination.icon, size: 20),
                  label: Text(destination.label),
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class _NarrowNavigation extends StatelessWidget {
  const _NarrowNavigation({
    required this.destinations,
    required this.selected,
    required this.onSelected,
  });

  final List<AppDestination> destinations;
  final AppDestination? selected;
  final ValueChanged<AppDestination> onSelected;

  @override
  Widget build(BuildContext context) {
    if (selected == null || !destinations.contains(selected)) {
      return _UnselectedNarrowNavigation(
        destinations: destinations,
        onSelected: onSelected,
      );
    }
    return NavigationBar(
      key: const Key('narrow-navigation'),
      selectedIndex: destinations.indexOf(selected!),
      onDestinationSelected: (index) => onSelected(destinations[index]),
      destinations: [
        for (final destination in destinations)
          NavigationDestination(
            key: Key('${destination.name}-destination'),
            icon: Icon(destination.icon),
            selectedIcon: Icon(destination.selectedIcon),
            label: destination.label,
          ),
      ],
    );
  }
}

class _UnselectedNarrowNavigation extends StatelessWidget {
  const _UnselectedNarrowNavigation({
    required this.destinations,
    required this.onSelected,
  });

  final List<AppDestination> destinations;
  final ValueChanged<AppDestination> onSelected;

  @override
  Widget build(BuildContext context) {
    return Material(
      key: const Key('narrow-navigation'),
      color: AppColors.surface,
      child: SafeArea(
        top: false,
        child: SizedBox(
          height: 80,
          child: Row(
            children: [
              for (final destination in destinations)
                Expanded(
                  child: InkWell(
                    key: Key('${destination.name}-destination'),
                    onTap: () => onSelected(destination),
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(destination.icon, size: 22),
                        const SizedBox(height: AppSpacing.xxs),
                        Text(
                          destination.label,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(fontSize: 11),
                        ),
                      ],
                    ),
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }
}

class _ExtremeNavigation extends StatelessWidget {
  const _ExtremeNavigation({
    required this.destinations,
    required this.selected,
    required this.onSelected,
  });

  final List<AppDestination> destinations;
  final AppDestination? selected;
  final ValueChanged<AppDestination> onSelected;

  @override
  Widget build(BuildContext context) {
    return Drawer(
      key: const Key('extreme-navigation'),
      child: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.sm),
          children: [
            const Padding(
              padding: EdgeInsets.all(AppSpacing.md),
              child: Text(
                'Navigation',
                style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800),
              ),
            ),
            for (final destination in destinations)
              ListTile(
                key: Key('${destination.name}-drawer-destination'),
                selected: destination == selected,
                leading: Icon(
                  destination == selected
                      ? destination.selectedIcon
                      : destination.icon,
                ),
                title: Text(destination.label),
                onTap: () => onSelected(destination),
              ),
          ],
        ),
      ),
    );
  }
}

enum _ProfileAction {
  signIn,
  createAccount,
  account,
  preferences,
  introduction,
  logout,
}

class _ProfileMenu extends StatefulWidget {
  const _ProfileMenu({
    required this.accountsEnabled,
    required this.controller,
    required this.compact,
    required this.onOpenAccount,
    required this.onOpenIntroduction,
    required this.onOpenPreferences,
  });

  final AccountController? controller;
  final bool accountsEnabled;
  final bool compact;
  final VoidCallback onOpenAccount;
  final VoidCallback onOpenIntroduction;
  final VoidCallback onOpenPreferences;

  @override
  State<_ProfileMenu> createState() => _ProfileMenuState();
}

class _ProfileMenuState extends State<_ProfileMenu> {
  final _triggerKey = GlobalKey(debugLabel: 'Profile menu trigger');

  void _restoreFocus() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final triggerContext = _triggerKey.currentContext;
      if (mounted && triggerContext != null) {
        Focus.of(triggerContext).requestFocus();
      }
    });
  }

  void _selected(_ProfileAction action) {
    switch (action) {
      case _ProfileAction.signIn ||
          _ProfileAction.createAccount ||
          _ProfileAction.account:
        widget.onOpenAccount();
      case _ProfileAction.preferences:
        widget.onOpenPreferences();
      case _ProfileAction.introduction:
        widget.onOpenIntroduction();
      case _ProfileAction.logout:
        final controller = widget.controller;
        if (controller != null) unawaited(controller.logout());
    }
    _restoreFocus();
  }

  @override
  Widget build(BuildContext context) {
    final signedIn = widget.controller?.signedIn ?? false;
    return PopupMenuButton<_ProfileAction>(
      key: const Key('profile-menu'),
      tooltip: 'Open profile menu',
      borderRadius: BorderRadius.circular(AppRadii.control),
      onCanceled: _restoreFocus,
      onSelected: _selected,
      itemBuilder: (_) => signedIn
          ? const [
              PopupMenuItem(
                key: Key('profile-account'),
                value: _ProfileAction.account,
                child: Text('Account'),
              ),
              PopupMenuItem(
                key: Key('profile-preferences'),
                value: _ProfileAction.preferences,
                child: Text('Settings / Preferences'),
              ),
              PopupMenuItem(
                key: Key('profile-introduction'),
                value: _ProfileAction.introduction,
                child: Text('Introduction / Help'),
              ),
              PopupMenuDivider(),
              PopupMenuItem(
                key: Key('profile-logout'),
                value: _ProfileAction.logout,
                child: Text('Log out'),
              ),
            ]
          : [
              if (widget.accountsEnabled)
                const PopupMenuItem(
                  key: Key('profile-sign-in'),
                  value: _ProfileAction.signIn,
                  child: Text('Sign in'),
                ),
              if (widget.accountsEnabled)
                const PopupMenuItem(
                  key: Key('profile-create-account'),
                  value: _ProfileAction.createAccount,
                  child: Text('Create account'),
                ),
              const PopupMenuItem(
                key: Key('profile-introduction'),
                value: _ProfileAction.introduction,
                child: Text('Introduction / Help'),
              ),
              const PopupMenuItem(
                key: Key('profile-preferences'),
                value: _ProfileAction.preferences,
                child: Text('Presentation preferences'),
              ),
            ],
      child: Builder(
        key: _triggerKey,
        builder: (triggerContext) {
          final focused = Focus.of(triggerContext).hasPrimaryFocus;
          return Container(
            key: const Key('profile-menu-focus-outline'),
            decoration: BoxDecoration(
              border: Border.all(
                color: focused ? AppColors.focus : Colors.transparent,
                width: 2,
              ),
              borderRadius: BorderRadius.circular(AppRadii.control),
            ),
            child: Semantics(
              button: true,
              label: 'Open profile menu',
              child: ConstrainedBox(
                constraints: const BoxConstraints(
                  minWidth: AppLayout.minimumTapTarget,
                  minHeight: AppLayout.minimumTapTarget,
                ),
                child: Padding(
                  padding: const EdgeInsets.symmetric(
                    horizontal: AppSpacing.xs,
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Icon(Icons.account_circle_outlined),
                      if (!widget.compact) ...[
                        const SizedBox(width: AppSpacing.xs),
                        const Text('Profile'),
                      ],
                    ],
                  ),
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}

class _SessionGate extends StatelessWidget {
  const _SessionGate({required this.controller, required this.onRetry});

  final AccountController controller;
  final Future<void> Function() onRetry;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 560),
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.md),
          child: controller.initialized
              ? AppStateCard(
                  key: const Key('session-start-error'),
                  title: 'Something went wrong',
                  message:
                      'The analyzer could not start a private session. No input was submitted.',
                  tone: AppStateTone.error,
                  action: FilledButton(
                    onPressed: controller.busy ? null : onRetry,
                    child: const Text('Retry'),
                  ),
                )
              : const AppStateCard(
                  key: Key('session-start-loading'),
                  title: 'Preparing the analyzer',
                  message: 'Starting a private local session…',
                  tone: AppStateTone.information,
                  liveRegion: true,
                ),
        ),
      ),
    );
  }
}

class _UnavailablePage extends StatelessWidget {
  const _UnavailablePage({required this.title, required this.message});

  final String title;
  final String message;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 560),
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.md),
          child: AppStateCard(title: title, message: message),
        ),
      ),
    );
  }
}
