"""Neutral visible-text extraction and email/SMS compatibility tests."""

from security_analyzer_v1.analysis.message.evidence import (
    VisibleTextInput,
    VisibleTextSignalEngine,
)


def test_visible_text_engine_has_neutral_provenance_and_bounded_rule_output() -> None:
    signals = VisibleTextSignalEngine().analyze(
        VisibleTextInput(
            primary_text="Act now and send your password.",
            secondary_text="Official notice",
        )
    )

    assert signals.rule_ids == frozenset(
        {"urgency", "credential_request", "impersonation"}
    )
    assert signals.sensitive_rule_ids == frozenset({"credential_request"})
    assert "email" not in repr(signals).casefold()
    assert "sms" not in repr(signals).casefold()
    assert "password" not in repr(signals).casefold()


def test_visible_text_engine_preserves_warning_and_educational_guards() -> None:
    signals = VisibleTextSignalEngine().analyze(
        VisibleTextInput(
            primary_text=(
                'Never send your password. The training example says "send your '
                'verification code."'
            )
        )
    )
    assert not signals.sensitive_rule_ids
