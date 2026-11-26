"""Run privacy-safe repository and Git-history release scans."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess  # nosec B404
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
GIT_EXECUTABLE = shutil.which("git")
GRADLE_JAR = (
    REPOSITORY_ROOT
    / "frontend"
    / "android"
    / "gradle"
    / "wrapper"
    / "gradle-wrapper.jar"
)
GRADLE_PROPERTIES = GRADLE_JAR.with_name("gradle-wrapper.properties")
EXPECTED_GRADLE_JAR_SHA256 = (
    "76805e32c009c0cf0dd5d206bddc9fb22ea42e84db904b764f3047de095493f3"
)
EXPECTED_GRADLE_DISTRIBUTION_SHA256 = (
    "b84e04fa845fecba48551f425957641074fcc00a88a84d2aae5808743b35fc85"
)
SECRET_PATTERNS = {
    "private_key": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "aws_access_key": re.compile(rb"AKIA[0-9A-Z]{16}"),
    "openai_key": re.compile(rb"sk-[A-Za-z0-9_-]{40,}"),
    "github_token": re.compile(rb"gh[pousr]_[A-Za-z0-9]{30,}"),
    "slack_token": re.compile(rb"xox[baprs]-[A-Za-z0-9-]{20,}"),
}
FORBIDDEN_MODEL_SUFFIXES = {
    ".bin",
    ".h5",
    ".joblib",
    ".onnx",
    ".pickle",
    ".pkl",
    ".pt",
    ".pth",
}
IGNORED_PROBES = (
    ".env",
    ".env.compose",
    "ml/runs/release-audit-probe/result.json",
    "ml/artifacts/generated/release-audit-probe/manifest.json",
    "frontend/build/release-audit-probe.txt",
)


def _git(*arguments: str, input_bytes: bytes | None = None) -> bytes:
    if GIT_EXECUTABLE is None:
        raise RuntimeError("Git executable is unavailable")
    completed = subprocess.run(  # nosec B603
        [GIT_EXECUTABLE, *arguments],
        cwd=REPOSITORY_ROOT,
        input=input_bytes,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(f"Git audit command failed: {arguments[0]}")
    return completed.stdout


def main() -> int:
    tracked = tuple(
        item.decode("utf-8") for item in _git("ls-files", "-z").split(b"\0") if item
    )
    history = _git("log", "--all", "-p", "--no-ext-diff", "--no-textconv")
    secret_counts = {
        name: len(pattern.findall(history)) for name, pattern in SECRET_PATTERNS.items()
    }
    sensitive_tracked = sorted(
        path for path in tracked if Path(path).name in {".env", ".env.compose"}
    )
    executable_models = sorted(
        path
        for path in tracked
        if Path(path).suffix.casefold() in FORBIDDEN_MODEL_SUFFIXES
    )
    backend_source = b"\n".join(
        (REPOSITORY_ROOT / path).read_bytes()
        for path in tracked
        if path.startswith("backend/src/") and path.endswith(".py")
    ).lower()
    backend_executable_model_imports = sum(
        backend_source.count(value)
        for value in (b"import pickle", b"import joblib", b"torch.load", b"onnxruntime")
    )
    ignored_input = ("\n".join(IGNORED_PROBES) + "\n").encode("utf-8")
    ignored = {
        item.decode("utf-8")
        for item in _git(
            "check-ignore", "--stdin", input_bytes=ignored_input
        ).splitlines()
    }
    missing_ignored_probes = sorted(set(IGNORED_PROBES) - ignored)
    wrapper_digest = hashlib.sha256(GRADLE_JAR.read_bytes()).hexdigest()
    properties = GRADLE_PROPERTIES.read_text(encoding="utf-8")
    checks = {
        "history_secret_matches_zero": not any(secret_counts.values()),
        "sensitive_environment_files_untracked": not sensitive_tracked,
        "executable_model_artifacts_untracked": not executable_models,
        "backend_has_no_executable_model_loader": (
            backend_executable_model_imports == 0
        ),
        "generated_and_private_paths_ignored": not missing_ignored_probes,
        "gradle_wrapper_jar_matches": (wrapper_digest == EXPECTED_GRADLE_JAR_SHA256),
        "gradle_distribution_checksum_pinned": (
            EXPECTED_GRADLE_DISTRIBUTION_SHA256 in properties
        ),
    }
    report = {
        "audit_schema_version": "repository-release-audit-1.0.0",
        "tracked_file_count": len(tracked),
        "git_commit_count": int(_git("rev-list", "--count", "--all").strip()),
        "history_secret_match_counts": secret_counts,
        "sensitive_tracked_file_count": len(sensitive_tracked),
        "executable_model_artifact_count": len(executable_models),
        "backend_executable_model_loader_count": backend_executable_model_imports,
        "missing_ignored_probe_count": len(missing_ignored_probes),
        "gradle_wrapper_jar_sha256": wrapper_digest,
        "checks": checks,
        "all_passed": all(checks.values()),
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
