import 'dart:async';

import 'package:flutter/foundation.dart';

import '../../../core/network/analysis_api_client.dart';
import '../data/investigator_v2_api.dart';
import '../domain/investigator_v2_models.dart';

enum InvestigatorV2State { idle, loading, ready, responding, failure }

enum InvestigatorAnswerPlacement { overview, depth, guided, custom }

final class InvestigatorV2Controller extends ChangeNotifier {
  InvestigatorV2Controller({
    required InvestigatorV2Gateway gateway,
    required String analysisId,
  }) : this._(gateway, analysisId);

  InvestigatorV2Controller._(this._gateway, this._analysisId);

  final InvestigatorV2Gateway _gateway;
  final String _analysisId;
  bool _disposed = false;
  bool _responseLoopActive = false;
  int _requestSequence = 0;
  _InvestigatorQuestion? _activeQuestion;
  _InvestigatorRequest? _inFlightRequest;
  _InvestigatorRequest? _queuedRequest;
  final _answers =
      <
        (InvestigatorIntentV2, InvestigatorDepthV2, String?),
        InvestigatorResponseV2
      >{};
  Timer? _cooldownTimer;
  int retryInSeconds = 0;

  String get cooldownMessage => retryInSeconds >= 60
      ? 'New questions are paused for ${(retryInSeconds / 60).ceil()} minute(s). You can still revisit answers you already opened.'
      : 'New questions are paused for $retryInSeconds seconds. You can still revisit answers you already opened.';

  InvestigatorV2State state = InvestigatorV2State.idle;
  InvestigatorSessionV2? session;
  InvestigatorResponseV2? response;
  InvestigatorDepthV2 depth = InvestigatorDepthV2.simple;
  InvestigatorAnswerPlacement answerPlacement =
      InvestigatorAnswerPlacement.overview;
  InvestigatorAnswerPlacement? pendingPlacement;
  InvestigatorAnswerPlacement? errorPlacement;
  String? errorMessage;
  String? liveAnnouncement;

  InvestigatorAnswerV2? get currentAnswer =>
      response?.answer ?? session?.overview;
  List<InvestigatorFollowUpV2> get currentFollowUps =>
      response?.suggestedFollowUps ?? session?.followUps ?? const [];
  bool get depthSelectionEnabled =>
      state == InvestigatorV2State.ready ||
      state == InvestigatorV2State.responding;
  bool get questionSelectionEnabled => state == InvestigatorV2State.ready;

  Future<void> load() async {
    if (state == InvestigatorV2State.loading) return;
    if (retryInSeconds > 0) return;
    _invalidateResponses();
    state = InvestigatorV2State.loading;
    errorMessage = null;
    errorPlacement = null;
    liveAnnouncement = null;
    _notify();
    try {
      session = await _gateway.loadInvestigatorV2Session(_analysisId);
      _answers.clear();
      _answers[(
        session!.overview.intent,
        session!.overview.depth,
        null,
      )] = InvestigatorResponseV2(
        answer: session!.overview,
        suggestedFollowUps: session!.followUps,
        fallbackUsed: false,
      );
      response = null;
      depth = session!.overview.depth;
      _activeQuestion = _InvestigatorQuestion(
        intent: session!.overview.intent,
        label: 'Analysis overview',
      );
      answerPlacement = InvestigatorAnswerPlacement.overview;
      state = InvestigatorV2State.ready;
    } on ApiException catch (error) {
      _handleRateLimit(error);
      errorMessage = retryInSeconds > 0 ? cooldownMessage : error.message;
      state = InvestigatorV2State.failure;
    } on FormatException {
      errorMessage = 'The interactive explanation could not be read.';
      state = InvestigatorV2State.failure;
    } on Object {
      errorMessage = 'The interactive explanation could not be loaded.';
      state = InvestigatorV2State.failure;
    }
    _notify();
  }

  void selectDepth(InvestigatorDepthV2 value) {
    if (!depthSelectionEnabled || value == depth) return;
    depth = value;
    final question =
        _queuedRequest?.question ??
        _inFlightRequest?.question ??
        _activeQuestion;
    if (question == null) {
      _notify();
      return;
    }
    unawaited(
      _queueResponse(
        question: question,
        depth: value,
        placement: InvestigatorAnswerPlacement.depth,
      ),
    );
  }

  Future<void> askFollowUp(InvestigatorFollowUpV2 followUp) => _queueResponse(
    question: _InvestigatorQuestion(
      intent: followUp.intent,
      label: followUp.label,
      evidenceId: followUp.evidenceId,
    ),
    depth: depth,
    placement: InvestigatorAnswerPlacement.guided,
  );

  Future<void> askCustom(String question) {
    final value = question.trim();
    if (value.isEmpty) return Future<void>.value();
    return _queueResponse(
      question: _InvestigatorQuestion(
        intent: InvestigatorIntentV2.customAnalysisQuestion,
        label: value,
        customQuestion: value,
      ),
      depth: depth,
      placement: InvestigatorAnswerPlacement.custom,
    );
  }

  Future<void> _queueResponse({
    required _InvestigatorQuestion question,
    required InvestigatorDepthV2 depth,
    required InvestigatorAnswerPlacement placement,
  }) {
    if (!questionSelectionEnabled && state != InvestigatorV2State.responding) {
      return Future<void>.value();
    }
    final completion = Completer<void>();
    final request = _InvestigatorRequest(
      sequence: ++_requestSequence,
      question: question,
      depth: depth,
      placement: placement,
      completion: completion,
    );
    _queuedRequest?.complete();
    _queuedRequest = request;
    pendingPlacement = placement;
    errorMessage = null;
    errorPlacement = null;
    liveAnnouncement = 'Preparing a ${depth.wireValue} answer.';
    state = InvestigatorV2State.responding;
    _notify();
    if (!_responseLoopActive) {
      _responseLoopActive = true;
      unawaited(_processResponses());
    }
    return completion.future;
  }

  Future<void> _processResponses() async {
    while (!_disposed && _queuedRequest != null) {
      final request = _queuedRequest!;
      _queuedRequest = null;
      _inFlightRequest = request;
      InvestigatorResponseV2? result;
      String? failure;
      try {
        final key = (
          request.question.intent,
          request.depth,
          request.question.evidenceId,
        );
        final cacheable = request.question.customQuestion == null;
        result = cacheable ? _answers[key] : null;
        if (result == null && retryInSeconds > 0) {
          failure = cooldownMessage;
        } else {
          result ??= await _gateway.respondToInvestigatorV2(
            analysisId: _analysisId,
            intent: request.question.intent,
            depth: request.depth,
            customQuestion: request.question.customQuestion,
            evidenceId: request.question.evidenceId,
          );
        }
        if (result != null && result.answer.depth != request.depth) {
          failure = 'The interactive answer did not match the selected detail.';
          result = null;
        }
        if (result != null && cacheable) {
          _answers[key] = result;
          if (_answers.length > 45) _answers.remove(_answers.keys.first);
        }
      } on ApiException catch (error) {
        _handleRateLimit(error);
        failure = retryInSeconds > 0 ? cooldownMessage : error.message;
      } on FormatException {
        failure = 'The interactive answer could not be read.';
      } on Object {
        failure = 'The interactive answer could not be prepared.';
      }

      _inFlightRequest = null;
      final isLatest = request.sequence == _requestSequence;
      if (!_disposed && isLatest) {
        pendingPlacement = null;
        if (result != null) {
          response = result;
          _activeQuestion = request.question;
          answerPlacement = request.placement;
          errorMessage = null;
          errorPlacement = null;
          liveAnnouncement =
              '${request.question.label} answered at '
              '${request.depth.wireValue} detail.';
        } else {
          errorMessage = failure;
          errorPlacement = request.placement;
          liveAnnouncement =
              'That question could not be answered. The previous answer remains.';
        }
        state = InvestigatorV2State.ready;
        _notify();
      }
      request.complete();
    }
    _responseLoopActive = false;
  }

  void _invalidateResponses() {
    _requestSequence += 1;
    _queuedRequest?.complete();
    _queuedRequest = null;
    _inFlightRequest = null;
    pendingPlacement = null;
    _responseLoopActive = false;
  }

  void _handleRateLimit(ApiException error) {
    if (error.statusCode != 429) return;
    retryInSeconds = (error.retryAfterSeconds ?? 60).clamp(1, 86400);
    _cooldownTimer?.cancel();
    _cooldownTimer = Timer.periodic(const Duration(seconds: 1), (timer) {
      retryInSeconds--;
      if (retryInSeconds <= 0) {
        timer.cancel();
        errorMessage = state == InvestigatorV2State.failure
            ? 'You can try opening the Investigator again now.'
            : null;
        errorPlacement = null;
        liveAnnouncement = 'You can ask a new question now.';
      } else if (errorMessage != null) {
        errorMessage = cooldownMessage;
      }
      _notify();
    });
  }

  void _notify() {
    if (!_disposed) notifyListeners();
  }

  @override
  void dispose() {
    _disposed = true;
    _cooldownTimer?.cancel();
    _answers.clear();
    _invalidateResponses();
    super.dispose();
  }
}

final class _InvestigatorQuestion {
  const _InvestigatorQuestion({
    required this.intent,
    required this.label,
    this.customQuestion,
    this.evidenceId,
  });

  final InvestigatorIntentV2 intent;
  final String label;
  final String? customQuestion;
  final String? evidenceId;
}

final class _InvestigatorRequest {
  const _InvestigatorRequest({
    required this.sequence,
    required this.question,
    required this.depth,
    required this.placement,
    required this.completion,
  });

  final int sequence;
  final _InvestigatorQuestion question;
  final InvestigatorDepthV2 depth;
  final InvestigatorAnswerPlacement placement;
  final Completer<void> completion;

  void complete() {
    if (!completion.isCompleted) completion.complete();
  }
}
