"""Current cross-client fixtures are complete and deterministic without disk writes."""

import json

from scripts.export_contract_fixtures import build_fixtures


def test_contract_fixture_export_uses_the_generated_question() -> None:
    first = build_fixtures()
    second = build_fixtures()
    assert first == second
    assert len(first) == 11
    check = json.loads(first["knowledge_check_url.json"])
    answer = json.loads(first["knowledge_check_answer_url_correct.json"])
    assert answer["check_id"] == check["check_id"]
    assert answer["correct"] is True
    assert answer["selected_answer_id"] in {
        option["answer_id"] for option in check["options"]
    }
    assert answer["selected_answer_id"] == answer["correct_answer_id"]
