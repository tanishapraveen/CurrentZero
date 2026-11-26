"""Validation-only candidate, calibration, diagnostic, and sealing tests."""

import hashlib
import json
import zipfile
from pathlib import Path

from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES

from security_analyzer_v1_ml.empirical_ingestion import ingest_phiusiil
from security_analyzer_v1_ml.empirical_splits import create_leakage_safe_splits
from security_analyzer_v1_ml.empirical_training import (
    ROW_RANDOM_DIAGNOSTIC_LABEL,
    run_pre_final_training,
)

PROJECT_CONFIG = Path(__file__).parents[1] / "configs" / "empirical_phiusiil.toml"
ARCHIVE_SETTING = (
    'archive_path = "ml/data/external/phiusiil/phiusiil+phishing+url+dataset.zip"'
)


def _prepared_repository(tmp_path: Path) -> tuple[Path, Path, Path]:
    replacements = {
        ARCHIVE_SETTING: ('archive_path = "ml/data/external/phiusiil/source.zip"'),
        "minimum_groups_per_class_per_split = 2": (
            "minimum_groups_per_class_per_split = 1"
        ),
        "logistic_c = [0.1, 1.0]": "logistic_c = [1.0]",
        "tree_max_depth = [4, 8]": "tree_max_depth = [4]",
        "tree_min_samples_leaf = [100, 500]": "tree_min_samples_leaf = [1]",
        "forest_estimators = [100]": "forest_estimators = [5]",
        "forest_max_depth = [8, 12]": "forest_max_depth = [4]",
        "forest_min_samples_leaf = [50, 200]": "forest_min_samples_leaf = [1]",
    }
    config_text = PROJECT_CONFIG.read_text(encoding="utf-8")
    for old, new in replacements.items():
        config_text = config_text.replace(old, new)
    config_path = tmp_path / "ml/configs/experiment.toml"
    config_path.parent.mkdir(parents=True)
    config_path.write_text(config_text, encoding="utf-8")
    archive_path = tmp_path / "ml/data/external/phiusiil/source.zip"
    archive_path.parent.mkdir(parents=True)
    legitimate = (
        "orchard",
        "library",
        "weather",
        "museum",
        "garden",
        "transit",
        "school",
        "calendar",
        "journal",
        "academy",
        "theater",
        "directory",
    )
    phishing = (
        "cobalt",
        "ember",
        "falcon",
        "harbor",
        "isotope",
        "jigsaw",
        "keystone",
        "lantern",
        "monsoon",
        "nebula",
        "onyx",
        "quartz",
    )
    rows = [(f"https://{word}.test/{word}/reference", "1") for word in legitimate] + [
        (f"http://{word}.test/{word}/account/signin", "0") for word in phishing
    ]
    payload = "URL,label\n" + "".join(f'"{url}",{label}\n' for url, label in rows)
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("PhiUSIIL_Phishing_URL_Dataset.csv", payload)
    ingest_phiusiil(repository_root=tmp_path, config_path=config_path)
    create_leakage_safe_splits(repository_root=tmp_path, config_path=config_path)
    work = tmp_path / "ml/data/processed/phiusiil-lexical-1.0.0"
    return tmp_path, config_path, work


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_training_compares_only_approved_candidates_and_keeps_test_sealed(
    tmp_path: Path,
) -> None:
    root, config, work = _prepared_repository(tmp_path)
    feature_vault = work / "sealed-final-test-features.sqlite3"
    label_vault = work / "sealed-final-test-labels.sqlite3"
    before = (_digest(feature_vault), _digest(label_vault))

    report = run_pre_final_training(repository_root=root, config_path=config)

    after = (_digest(feature_vault), _digest(label_vault))
    assert before == after
    assert report.final_test_sealed is True
    assert report.final_test_metrics_present is False
    assert report.calibrated_probability_is_product_confidence is False
    assert report.row_random_diagnostic_label == ROW_RANDOM_DIAGNOSTIC_LABEL
    assert report.row_random_diagnostic["label"] == ROW_RANDOM_DIAGNOSTIC_LABEL
    assert report.row_random_diagnostic["uses_final_test"] is False
    assert {item.family for item in report.candidate_reports} == {
        "standardized_logistic",
        "constrained_tree",
        "bounded_random_forest",
    }
    assert {item.class_weight for item in report.candidate_reports} == {
        "ordinary",
        "balanced",
    }
    assert report.development_policy_report.probabilistic is False
    assert report.calibration.method == "platt-logit-1.0.0"
    assert report.calibration.isotonic_used is False
    assert report.proposed_frozen_gates["status"] == (
        "PROPOSED_NOT_FROZEN_REQUIRES_HUMAN_APPROVAL"
    )
    assert report.recommendation_status == (
        "CONDITIONAL_RESEARCH_COMPARISON_ONLY_SOURCE_SHORTCUT_BLOCK"
    )
    assert report.source_shortcut_diagnostics["material_source_shortcut_risk"] is True
    assert (
        report.proposed_frozen_gates[
            "source_shortcut_must_be_resolved_before_artifact_approval"
        ]
        is True
    )
    assert len(report.ablations) == 6


def test_research_candidate_is_safe_json_with_exact_feature_contract(
    tmp_path: Path,
) -> None:
    root, config, _work = _prepared_repository(tmp_path)
    report = run_pre_final_training(repository_root=root, config_path=config)
    artifact_path = root / (
        "ml/runs/v2-sprint-3b-url-phiusiil-1/recommended-research-candidate.json"
    )
    artifact = json.loads(artifact_path.read_text(encoding="ascii"))

    assert artifact["approval_state"] == "research_only_pre_final_test"
    assert artifact["production_approved"] is False
    assert artifact["final_test_consumed"] is False
    assert artifact["product_confidence"] is False
    assert artifact["feature_schema_version"] == "url-lexical-1.0.0"
    assert artifact["model"]["feature_names"] == list(URL_FEATURE_NAMES)
    assert artifact["model"]["family"] in {
        "standardized_logistic",
        "constrained_tree",
        "bounded_random_forest",
    }
    assert report.recommended_candidate_id.startswith(artifact["model"]["family"])


def test_reports_contain_aggregate_diagnostics_without_raw_urls(tmp_path: Path) -> None:
    root, config, _work = _prepared_repository(tmp_path)
    run_pre_final_training(repository_root=root, config_path=config)
    report_path = root / ("ml/runs/v2-sprint-3b-url-phiusiil-1/pre-final-report.json")
    payload = report_path.read_text(encoding="ascii")

    assert "https://" not in payload
    assert "http://" not in payload
    assert "used_assumed_scheme_explicitly_tested" in payload
    assert "Temporal generalization was not empirically established" in payload
    assert 'final_test_metrics_present":false' in payload


def test_scientific_digests_are_reproducible_while_runtime_is_operational(
    tmp_path: Path,
) -> None:
    root, config, _work = _prepared_repository(tmp_path)
    run_pre_final_training(repository_root=root, config_path=config)
    digest_path = root / (
        "ml/runs/v2-sprint-3b-url-phiusiil-1/reproducibility-digests.json"
    )
    first = json.loads(digest_path.read_text(encoding="ascii"))
    run_pre_final_training(repository_root=root, config_path=config)
    second = json.loads(digest_path.read_text(encoding="ascii"))

    assert first["scientific_report_sha256"] == second["scientific_report_sha256"]
    assert first["research_candidate_sha256"] == second["research_candidate_sha256"]
    assert "operational_report_sha256" in first
    assert (
        "total_training_seconds"
        in first["operational_fields_excluded_from_scientific_digest"]
    )
