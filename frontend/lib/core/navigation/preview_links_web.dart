import 'dart:js_interop';

// The isolated, static review site cannot process submissions or serve films.
// Its shell may explicitly supply a handler for those destinations.
@JS('currentZeroPreviewTool')
external JSFunction? get _previewTool;

bool openHostedTool(String route) =>
    _previewTool?.callAsFunction(null, route.toJS).dartify() == true;
