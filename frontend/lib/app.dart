import 'dart:async';

import 'package:flutter/material.dart';

import 'core/config/product_identity.dart';
import 'core/navigation/app_route.dart';
import 'core/navigation/app_shell.dart';
import 'core/preferences/presentation_preferences.dart';
import 'core/theme/app_theme.dart';
import 'features/accounts/application/account_controller.dart';
import 'features/education/data/education_api.dart';
import 'features/learning_studio/application/learning_studio_controller.dart';
import 'features/learning_studio/data/learning_studio_api.dart';
import 'features/message_analysis/data/message_analysis_api.dart';
import 'features/qr_analysis/application/qr_analysis_controller.dart';
import 'features/qr_analysis/data/qr_analysis_api.dart';
import 'features/screenshot_analysis/application/screenshot_analysis_controller.dart';
import 'features/screenshot_analysis/data/screenshot_analysis_api.dart';
import 'features/url_analysis/data/url_analysis_api.dart';

class SecurityAnalyzerApp extends StatefulWidget {
  const SecurityAnalyzerApp({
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
    this.accountSystemEnabled = const bool.fromEnvironment(
      'ENABLE_ACCOUNT_SYSTEM',
      defaultValue: true,
    ),
    this.learningStudioGateway,
    this.v2LearningStudioEnabled = const bool.fromEnvironment(
      'ENABLE_V2_LEARNING_STUDIO',
      defaultValue: false,
    ),
    this.initialRoute,
    this.homeRedesignPreviewEnabled = const bool.fromEnvironment(
      'ENABLE_HOME_REDESIGN_PREVIEW',
      defaultValue: true,
    ),
    super.key,
  });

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
  final LearningStudioGateway? learningStudioGateway;
  final bool v2LearningStudioEnabled;
  final String? initialRoute;
  final bool homeRedesignPreviewEnabled;

  @override
  State<SecurityAnalyzerApp> createState() => _SecurityAnalyzerAppState();
}

class _SecurityAnalyzerAppState extends State<SecurityAnalyzerApp> {
  LearningStudioController? _learningStudioController;

  @override
  void initState() {
    super.initState();
    _configureLearningStudio();
    widget.presentationPreferences.addListener(_preferencesChanged);
    if (!widget.presentationPreferences.loaded) {
      unawaited(widget.presentationPreferences.load());
    }
  }

  @override
  void didUpdateWidget(covariant SecurityAnalyzerApp oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.presentationPreferences == widget.presentationPreferences) {
      if (oldWidget.learningStudioGateway != widget.learningStudioGateway) {
        _configureLearningStudio();
      }
      return;
    }
    oldWidget.presentationPreferences.removeListener(_preferencesChanged);
    widget.presentationPreferences.addListener(_preferencesChanged);
    if (!widget.presentationPreferences.loaded) {
      unawaited(widget.presentationPreferences.load());
    }
    if (oldWidget.learningStudioGateway != widget.learningStudioGateway) {
      _configureLearningStudio();
    }
  }

  @override
  void dispose() {
    _learningStudioController?.dispose();
    widget.presentationPreferences.removeListener(_preferencesChanged);
    super.dispose();
  }

  void _preferencesChanged() {
    if (mounted) setState(() {});
  }

  void _configureLearningStudio() {
    _learningStudioController?.dispose();
    final gateway = widget.learningStudioGateway;
    _learningStudioController = gateway == null
        ? null
        : LearningStudioController(
            gateway,
            () => widget.accountController?.signedIn ?? false,
            accountsAvailable: widget.accountSystemEnabled,
          );
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: ProductIdentity.displayName,
      debugShowCheckedModeBanner: false,
      theme: AppTheme.dark,
      initialRoute: widget.initialRoute,
      builder: (context, child) {
        final mediaQuery = MediaQuery.of(context);
        final reduceMotion =
            mediaQuery.disableAnimations ||
            widget.presentationPreferences.preferences.reduceMotionOverride;
        return MediaQuery(
          data: mediaQuery.copyWith(disableAnimations: reduceMotion),
          child: child ?? const SizedBox.shrink(),
        );
      },
      onGenerateRoute: (settings) {
        final route = AppRoute.fromName(settings.name);
        final routeName = settings.name ?? route.path;
        return MaterialPageRoute<void>(
          settings: RouteSettings(name: routeName),
          builder: (_) => AppShell(
            route: route,
            routeName: routeName,
            routeArguments: settings.arguments,
            urlGateway: widget.urlGateway,
            qrGateway: widget.qrGateway,
            messageGateway: widget.messageGateway,
            educationGateway: widget.educationGateway,
            learnGateway: widget.learnGateway,
            qrImagePicker: widget.qrImagePicker,
            screenshotGateway: widget.screenshotGateway,
            screenshotImagePicker: widget.screenshotImagePicker,
            screenshotEducationGateway: widget.screenshotEducationGateway,
            accountController: widget.accountController,
            accountSystemEnabled: widget.accountSystemEnabled,
            learningStudioController: _learningStudioController,
            v2LearningStudioEnabled: widget.v2LearningStudioEnabled,
            homeRedesignPreviewEnabled: widget.homeRedesignPreviewEnabled,
            presentationPreferences: widget.presentationPreferences,
          ),
        );
      },
    );
  }
}
