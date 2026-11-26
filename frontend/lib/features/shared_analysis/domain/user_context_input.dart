enum SenderRecognition {
  recognized,
  unknown,
  unsure;

  String get wireValue => name;
}

final class UserContextInput {
  const UserContextInput({
    this.sourceDescription,
    this.expected,
    this.senderClaim,
    this.requestedAction,
    this.senderRecognition,
  });

  final String? sourceDescription;
  final bool? expected;
  final String? senderClaim;
  final String? requestedAction;
  final SenderRecognition? senderRecognition;

  Map<String, Object?> toJson() => <String, Object?>{
    if (sourceDescription != null) 'source_description': sourceDescription,
    if (expected != null) 'expected': expected,
    if (senderClaim != null) 'sender_claim': senderClaim,
    if (requestedAction != null) 'requested_action': requestedAction,
    if (senderRecognition != null)
      'sender_recognition': senderRecognition!.wireValue,
  };
}
