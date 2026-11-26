import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'app.dart';
import 'core/network/analysis_api_client.dart';
import 'core/network/platform_http_client.dart';
import 'core/preferences/presentation_preferences.dart';
import 'core/security/native_session_vault.dart';
import 'core/security/secure_store_factory.dart';
import 'features/accounts/application/account_controller.dart';
import 'features/accounts/data/account_api.dart';
import 'features/education/data/education_api.dart';
import 'features/learning_studio/data/learning_studio_api.dart';
import 'features/message_analysis/data/message_analysis_api.dart';
import 'features/qr_analysis/data/qr_analysis_api.dart';
import 'features/qr_analysis/data/system_qr_image_picker.dart';
import 'features/screenshot_analysis/data/screenshot_analysis_api.dart';
import 'features/screenshot_analysis/data/system_screenshot_image_picker.dart';
import 'features/url_analysis/data/url_analysis_api.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  const accountSystemEnabled = bool.fromEnvironment(
    'ENABLE_ACCOUNT_SYSTEM',
    defaultValue: true,
  );
  final httpClient = createPlatformHttpClient();
  final transport = accountSystemEnabled
      ? (kIsWeb ? ApiTransport.web : ApiTransport.native)
      : ApiTransport.legacy;
  final apiClient = AnalysisApiClient(
    client: httpClient,
    transport: transport,
    baseUri: Uri.parse(
      const String.fromEnvironment(
        'API_BASE_URL',
        defaultValue: 'http://127.0.0.1:8000',
      ),
    ),
  );
  AccountController? accountController;
  if (accountSystemEnabled) {
    final gateway = HttpAccountGateway(
      apiClient,
      kIsWeb ? null : NativeSessionVault(createSecureStore()),
      transport: transport,
    );
    accountController = AccountController(gateway);
  }
  runApp(
    SecurityAnalyzerApp(
      urlGateway: HttpUrlAnalysisGateway.withClient(apiClient),
      qrGateway: HttpQrAnalysisGateway(apiClient),
      messageGateway: HttpMessageAnalysisGateway(apiClient),
      educationGateway: HttpEducationGateway(apiClient),
      learnGateway: HttpLearnGateway(apiClient),
      qrImagePicker: SystemQrImagePicker(),
      screenshotGateway: HttpScreenshotAnalysisGateway(apiClient),
      screenshotImagePicker: SystemScreenshotImagePicker(),
      screenshotEducationGateway: HttpEducationGateway(
        apiClient,
        analysisApiPrefix: '/api/v2',
      ),
      accountController: accountController,
      learningStudioGateway: ResilientLearningStudioGateway(
        remote: HttpLearningStudioGateway(apiClient),
        bundled: BundledLearningStudioGateway(rootBundle),
      ),
      presentationPreferences: PresentationPreferencesController(
        const PresentationPreferenceStore(
          SecurePresentationPreferenceBackend(),
        ),
      ),
    ),
  );
}
