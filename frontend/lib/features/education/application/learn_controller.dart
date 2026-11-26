import 'package:flutter/foundation.dart';

import '../../../core/network/analysis_api_client.dart';
import '../data/education_api.dart';
import '../domain/learn_models.dart';

enum LearnListState { loading, ready, failure }

enum LearnDetailState { idle, loading, ready, failure }

final class LearnController extends ChangeNotifier {
  LearnController(this._gateway);

  final LearnGateway _gateway;

  LearnListState listState = LearnListState.loading;
  LearnDetailState detailState = LearnDetailState.idle;
  List<LearnTopicSummary> topics = const [];
  LearnTopicDetail? selectedTopic;
  String? selectedTopicId;
  String? listError;
  String? detailError;
  int _detailRequest = 0;
  bool _disposed = false;

  void _notify() {
    if (!_disposed) {
      notifyListeners();
    }
  }

  Future<void> loadTopics() async {
    listState = LearnListState.loading;
    listError = null;
    _notify();
    try {
      final response = await _gateway.loadTopics();
      topics = response.topics;
      listState = LearnListState.ready;
    } on ApiException catch (error) {
      listError = error.message;
      listState = LearnListState.failure;
    } on FormatException {
      listError = 'The learning topics were unreadable. Try again.';
      listState = LearnListState.failure;
    } on Object {
      listError = 'The learning topics could not be loaded. Try again.';
      listState = LearnListState.failure;
    }
    _notify();
  }

  Future<void> selectTopic(String topicId) async {
    final request = ++_detailRequest;
    selectedTopicId = topicId;
    selectedTopic = null;
    detailError = null;
    detailState = LearnDetailState.loading;
    _notify();
    try {
      final topic = await _gateway.loadTopic(topicId);
      if (request != _detailRequest) {
        return;
      }
      selectedTopic = topic;
      detailState = LearnDetailState.ready;
    } on ApiException catch (error) {
      if (request != _detailRequest) {
        return;
      }
      detailError = error.message;
      detailState = LearnDetailState.failure;
    } on FormatException {
      if (request != _detailRequest) {
        return;
      }
      detailError = 'This learning topic was unreadable. Try again.';
      detailState = LearnDetailState.failure;
    } on Object {
      if (request != _detailRequest) {
        return;
      }
      detailError = 'This learning topic could not be loaded. Try again.';
      detailState = LearnDetailState.failure;
    }
    _notify();
  }

  void closeTopic() {
    _detailRequest++;
    selectedTopicId = null;
    selectedTopic = null;
    detailError = null;
    detailState = LearnDetailState.idle;
    _notify();
  }

  @override
  void dispose() {
    _disposed = true;
    super.dispose();
  }
}
