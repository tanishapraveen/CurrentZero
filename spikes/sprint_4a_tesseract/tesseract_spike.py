"""Bounded, disposable Tesseract 5.x feasibility harness.

The application does not import this module. The harness accepts only a pinned
executable and tessdata directory supplied by the operator, sends authored
PNG/JPEG bytes to Tesseract over stdin, receives bounded TSV over stdout, and
uses a Windows Job Object so timeout cleanup terminates the whole child tree.
"""

from __future__ import annotations

import argparse
import csv
import ctypes
import hashlib
import json
import math
import os
import re
import statistics
import subprocess
import threading
import time
from dataclasses import dataclass
from io import BytesIO, StringIO
from pathlib import Path
from typing import BinaryIO, Final, cast

from PIL import Image, ImageOps

from spikes.sprint_4a_ocr.ocr_spike import (
    EvaluationCase,
    build_evaluation_cases,
    character_accuracy,
    normalized_text,
    validate_image_bytes,
)

DEADLINE_SECONDS: Final = 8.0
HARD_CLEANUP_SECONDS: Final = 2.0
MAX_TSV_BYTES: Final = 2 * 1024 * 1024
MAX_STDERR_BYTES: Final = 16 * 1024
MAX_WORDS: Final = 2_000
MAX_TEXT_CHARACTERS: Final = 20_000
JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE: Final = 0x00002000
JOB_OBJECT_EXTENDED_LIMIT_INFORMATION: Final = 9

SAFE_ENV_KEYS: Final = ("SYSTEMROOT", "WINDIR")
SENSITIVE_ENV_PATTERNS: Final = (
    "DATABASE",
    "PASSWORD",
    "SECRET",
    "TOKEN",
    "AUTH",
    "SESSION",
    "SMTP",
    "LLM",
    "API_KEY",
)


class BoundaryError(RuntimeError):
    """The process boundary rejected or terminated an invocation."""


class InvocationTimeout(BoundaryError):
    """The OCR process exceeded the fixed deadline."""

    def __init__(
        self,
        message: str,
        *,
        process_id: int,
        cleanup_elapsed_seconds: float,
        process_running_after_cleanup: bool,
    ) -> None:
        super().__init__(message)
        self.process_id = process_id
        self.cleanup_elapsed_seconds = cleanup_elapsed_seconds
        self.process_running_after_cleanup = process_running_after_cleanup


class OutputLimitExceeded(BoundaryError):
    """The OCR process exceeded a bounded pipe."""


@dataclass(frozen=True, slots=True)
class ProcessResult:
    command: tuple[str, ...]
    process_id: int
    return_code: int
    stdout: bytes
    stderr: bytes
    elapsed_seconds: float
    peak_job_memory_bytes: int | None
    job_object_active: bool


class _IoCounters(ctypes.Structure):
    _fields_ = [
        ("ReadOperationCount", ctypes.c_ulonglong),
        ("WriteOperationCount", ctypes.c_ulonglong),
        ("OtherOperationCount", ctypes.c_ulonglong),
        ("ReadTransferCount", ctypes.c_ulonglong),
        ("WriteTransferCount", ctypes.c_ulonglong),
        ("OtherTransferCount", ctypes.c_ulonglong),
    ]


class _BasicLimitInformation(ctypes.Structure):
    _fields_ = [
        ("PerProcessUserTimeLimit", ctypes.c_longlong),
        ("PerJobUserTimeLimit", ctypes.c_longlong),
        ("LimitFlags", ctypes.c_ulong),
        ("MinimumWorkingSetSize", ctypes.c_size_t),
        ("MaximumWorkingSetSize", ctypes.c_size_t),
        ("ActiveProcessLimit", ctypes.c_ulong),
        ("Affinity", ctypes.c_size_t),
        ("PriorityClass", ctypes.c_ulong),
        ("SchedulingClass", ctypes.c_ulong),
    ]


class _ExtendedLimitInformation(ctypes.Structure):
    _fields_ = [
        ("BasicLimitInformation", _BasicLimitInformation),
        ("IoInfo", _IoCounters),
        ("ProcessMemoryLimit", ctypes.c_size_t),
        ("JobMemoryLimit", ctypes.c_size_t),
        ("PeakProcessMemoryUsed", ctypes.c_size_t),
        ("PeakJobMemoryUsed", ctypes.c_size_t),
    ]


class WindowsJob:
    """Kill-on-close process-tree owner used by the spike on Windows."""

    def __init__(self) -> None:
        self._handle: int | None = None
        if os.name != "nt":
            return
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
        kernel32.CreateJobObjectW.restype = ctypes.c_void_p
        handle = kernel32.CreateJobObjectW(None, None)
        if not handle:
            raise BoundaryError("unable to create the OCR job object")
        information = _ExtendedLimitInformation()
        information.BasicLimitInformation.LimitFlags = (
            JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        )
        succeeded = kernel32.SetInformationJobObject(
            handle,
            JOB_OBJECT_EXTENDED_LIMIT_INFORMATION,
            ctypes.byref(information),
            ctypes.sizeof(information),
        )
        if not succeeded:
            kernel32.CloseHandle(handle)
            raise BoundaryError("unable to configure the OCR job object")
        self._handle = int(handle)

    @property
    def active(self) -> bool:
        return self._handle is not None

    def assign(self, process: subprocess.Popen[bytes]) -> None:
        if self._handle is None:
            return
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        succeeded = kernel32.AssignProcessToJobObject(
            ctypes.c_void_p(self._handle),
            ctypes.c_void_p(process._handle),  # type: ignore[attr-defined]
        )
        if not succeeded:
            raise BoundaryError(
                f"unable to assign OCR process to job ({ctypes.get_last_error()})"
            )

    def terminate(self, exit_code: int = 124) -> None:
        if self._handle is None:
            return
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.TerminateJobObject(ctypes.c_void_p(self._handle), exit_code)

    def peak_memory_bytes(self) -> int | None:
        if self._handle is None:
            return None
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        information = _ExtendedLimitInformation()
        succeeded = kernel32.QueryInformationJobObject(
            ctypes.c_void_p(self._handle),
            JOB_OBJECT_EXTENDED_LIMIT_INFORMATION,
            ctypes.byref(information),
            ctypes.sizeof(information),
            None,
        )
        if not succeeded:
            return None
        return int(information.PeakJobMemoryUsed)

    def close(self) -> None:
        if self._handle is None:
            return
        ctypes.WinDLL("kernel32", use_last_error=True).CloseHandle(
            ctypes.c_void_p(self._handle)
        )
        self._handle = None


def sanitized_environment(
    source: dict[str, str], executable: Path, tessdata_dir: Path
) -> dict[str, str]:
    result: dict[str, str] = {
        key: source[key] for key in SAFE_ENV_KEYS if key in source
    }
    system_root = result.get("SYSTEMROOT", result.get("WINDIR", r"C:\Windows"))
    result.update(
        {
            "PATH": os.pathsep.join(
                (str(executable.parent), str(Path(system_root) / "System32"))
            ),
            "TESSDATA_PREFIX": str(tessdata_dir),
        }
    )
    return result


def fixed_ocr_command(
    executable: Path, tessdata_dir: Path, *, page_segmentation_mode: int = 3
) -> tuple[str, ...]:
    if page_segmentation_mode not in {3, 6}:
        raise ValueError("only the governed page-segmentation modes are allowed")
    return (
        str(executable),
        "stdin",
        "stdout",
        "--tessdata-dir",
        str(tessdata_dir),
        "-l",
        "eng",
        "--oem",
        "1",
        "--psm",
        str(page_segmentation_mode),
        "tsv",
    )


def _bounded_read(stream: BinaryIO, limit: int, target: list[bytes]) -> None:
    value = stream.read(limit + 1)
    target.append(value)


def run_bounded_process(
    command: tuple[str, ...],
    *,
    input_bytes: bytes,
    environment: dict[str, str],
    timeout: float,
    stdout_limit: int = MAX_TSV_BYTES,
    stderr_limit: int = MAX_STDERR_BYTES,
) -> ProcessResult:
    creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    started = time.perf_counter()
    process = subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=environment,
        shell=False,
        creationflags=creation_flags,
    )
    job = WindowsJob()
    try:
        job.assign(process)
        assert process.stdin is not None
        assert process.stdout is not None
        assert process.stderr is not None
        stdout_parts: list[bytes] = []
        stderr_parts: list[bytes] = []
        stdout_reader = threading.Thread(
            target=_bounded_read,
            args=(process.stdout, stdout_limit, stdout_parts),
            daemon=True,
        )
        stderr_reader = threading.Thread(
            target=_bounded_read,
            args=(process.stderr, stderr_limit, stderr_parts),
            daemon=True,
        )
        stdout_reader.start()
        stderr_reader.start()
        process.stdin.write(input_bytes)
        process.stdin.close()
        try:
            return_code = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired as error:
            cleanup_started = time.perf_counter()
            job.terminate()
            process.wait(timeout=HARD_CLEANUP_SECONDS)
            raise InvocationTimeout(
                "OCR process exceeded its deadline",
                process_id=process.pid,
                cleanup_elapsed_seconds=time.perf_counter() - cleanup_started,
                process_running_after_cleanup=process.poll() is None,
            ) from error
        stdout_reader.join(timeout=HARD_CLEANUP_SECONDS)
        stderr_reader.join(timeout=HARD_CLEANUP_SECONDS)
        stdout = stdout_parts[0] if stdout_parts else b""
        stderr = stderr_parts[0] if stderr_parts else b""
        if len(stdout) > stdout_limit or len(stderr) > stderr_limit:
            job.terminate()
            raise OutputLimitExceeded("OCR process exceeded its output boundary")
        return ProcessResult(
            command=command,
            process_id=process.pid,
            return_code=return_code,
            stdout=stdout,
            stderr=stderr,
            elapsed_seconds=time.perf_counter() - started,
            peak_job_memory_bytes=job.peak_memory_bytes(),
            job_object_active=job.active,
        )
    finally:
        if process.poll() is None:
            job.terminate()
            process.wait(timeout=HARD_CLEANUP_SECONDS)
        job.close()


def parse_tsv(tsv_bytes: bytes) -> list[dict[str, int | float | str]]:
    if len(tsv_bytes) > MAX_TSV_BYTES:
        raise OutputLimitExceeded("TSV exceeds the retained output boundary")
    decoded = tsv_bytes.decode("utf-8", "replace")
    rows: list[dict[str, int | float | str]] = []
    retained_characters = 0
    for record in csv.DictReader(StringIO(decoded), delimiter="\t"):
        text = (record.get("text") or "").strip()
        if not text or record.get("level") != "5":
            continue
        retained_characters += len(text)
        if len(rows) >= MAX_WORDS or retained_characters > MAX_TEXT_CHARACTERS:
            raise OutputLimitExceeded("structured OCR result exceeds retention bounds")
        rows.append(
            {
                "text": text,
                "left": int(record["left"]),
                "top": int(record["top"]),
                "width": int(record["width"]),
                "height": int(record["height"]),
                "confidence": float(record["conf"]),
                "block": int(record["block_num"]),
                "paragraph": int(record["par_num"]),
                "line": int(record["line_num"]),
            }
        )
    return rows


def ocr_case(
    case: EvaluationCase,
    *,
    executable: Path,
    tessdata_dir: Path,
    timeout: float = DEADLINE_SECONDS,
) -> dict[str, object]:
    width, height, image_format = validate_image_bytes(case.image_bytes)
    command = fixed_ocr_command(executable, tessdata_dir)
    try:
        result = run_bounded_process(
            command,
            input_bytes=case.image_bytes,
            environment=sanitized_environment(
                dict(os.environ), executable, tessdata_dir
            ),
            timeout=timeout,
        )
    except InvocationTimeout:
        return {
            "name": case.name,
            "width": width,
            "height": height,
            "format": image_format,
            "encoded_bytes": len(case.image_bytes),
            "timed_out": True,
            "deadline_seconds": timeout,
        }
    if result.return_code != 0:
        return {
            "name": case.name,
            "width": width,
            "height": height,
            "format": image_format,
            "encoded_bytes": len(case.image_bytes),
            "timed_out": False,
            "error": "tesseract_nonzero_exit",
            "return_code": result.return_code,
            "stderr_bytes": len(result.stderr),
        }
    words = parse_tsv(result.stdout)
    actual_text = " ".join(str(word["text"]) for word in words)
    expected_url_tokens = re.findall(
        r"(?:https?://)?(?:[a-z0-9-]+\.)+[a-z]{2,}(?:/[^\s]*)?",
        case.expected_text.casefold(),
    )
    confidences = [float(word["confidence"]) for word in words]
    return {
        "name": case.name,
        "width": width,
        "height": height,
        "format": image_format,
        "encoded_bytes": len(case.image_bytes),
        "timed_out": False,
        "seconds": result.elapsed_seconds,
        "character_accuracy": character_accuracy(case.expected_text, actual_text),
        "url_tokens_expected": expected_url_tokens,
        "url_tokens_readable": all(
            token in normalized_text(actual_text) for token in expected_url_tokens
        ),
        "word_count": len(words),
        "line_count": len(
            {(word["block"], word["paragraph"], word["line"]) for word in words}
        ),
        "mean_confidence": statistics.fmean(confidences) if confidences else None,
        "peak_job_memory_bytes": result.peak_job_memory_bytes,
        "job_object_active": result.job_object_active,
        "stdout_bytes": len(result.stdout),
        "stderr_bytes": len(result.stderr),
        "structured_sample": words[:3],
    }


def deterministic_preprocess(image_bytes: bytes, *, downscale: bool) -> bytes:
    validate_image_bytes(image_bytes)
    with Image.open(BytesIO(image_bytes)) as image:
        working = ImageOps.exif_transpose(image).convert("L")
        working = ImageOps.autocontrast(working)
        if downscale and working.width * working.height > 4_000_000:
            scale = math.sqrt(4_000_000 / (working.width * working.height))
            target = (
                max(1, round(working.width * scale)),
                max(1, round(working.height * scale)),
            )
            working = working.resize(target, Image.Resampling.LANCZOS)
        output = BytesIO()
        working.save(output, format="PNG", optimize=True)
    value = output.getvalue()
    validate_image_bytes(value)
    return value


def _case_with_bytes(case: EvaluationCase, image_bytes: bytes) -> EvaluationCase:
    return EvaluationCase(
        name=f"{case.name}_preprocessed",
        image_bytes=image_bytes,
        expected_text=case.expected_text,
        contains_url=case.contains_url,
    )


def measure_startup(executable: Path, tessdata_dir: Path) -> dict[str, object]:
    command = (str(executable), "--version")
    result = run_bounded_process(
        command,
        input_bytes=b"",
        environment=sanitized_environment(dict(os.environ), executable, tessdata_dir),
        timeout=DEADLINE_SECONDS,
        stdout_limit=64 * 1024,
        stderr_limit=64 * 1024,
    )
    return {
        "seconds": result.elapsed_seconds,
        "return_code": result.return_code,
        "peak_job_memory_bytes": result.peak_job_memory_bytes,
        "job_object_active": result.job_object_active,
        "reported_version": (result.stdout + result.stderr)
        .decode("utf-8", "replace")
        .splitlines()[0],
    }


def prove_timeout_cleanup(
    case: EvaluationCase, executable: Path, tessdata_dir: Path
) -> dict[str, object]:
    try:
        run_bounded_process(
            fixed_ocr_command(executable, tessdata_dir),
            input_bytes=case.image_bytes,
            environment=sanitized_environment(
                dict(os.environ), executable, tessdata_dir
            ),
            timeout=0.001,
        )
    except InvocationTimeout as error:
        return {
            "forced_deadline_seconds": 0.001,
            "process_id": error.process_id,
            "cleanup_elapsed_seconds": error.cleanup_elapsed_seconds,
            "process_running_after_cleanup": error.process_running_after_cleanup,
            "job_object_kill_on_close": os.name == "nt",
        }
    raise AssertionError("forced OCR timeout unexpectedly completed")


def run_benchmark(
    repository_root: Path, executable: Path, tessdata_dir: Path
) -> dict[str, object]:
    executable = executable.resolve(strict=True)
    tessdata_dir = tessdata_dir.resolve(strict=True)
    model_path = tessdata_dir / "eng.traineddata"
    model_bytes = model_path.read_bytes()
    cases = build_evaluation_cases(repository_root)
    startup = measure_startup(executable, tessdata_dir)
    first = ocr_case(cases[0], executable=executable, tessdata_dir=tessdata_dir)
    warm = ocr_case(cases[0], executable=executable, tessdata_dir=tessdata_dir)
    results = [
        ocr_case(case, executable=executable, tessdata_dir=tessdata_dir)
        for case in cases
    ]
    selected_preprocessing = {
        case.name: ocr_case(
            _case_with_bytes(
                case,
                deterministic_preprocess(
                    case.image_bytes, downscale=case.name == "near_bound"
                ),
            ),
            executable=executable,
            tessdata_dir=tessdata_dir,
        )
        for case in cases
        if case.name
        in {"small_text", "dark_mode", "moderate_compression", "near_bound"}
    }
    completed = [item for item in results if item.get("seconds") is not None]
    url_cases = [item for item in completed if item.get("url_tokens_expected")]
    normal = next(item for item in results if item["name"] == "clear_message")
    large = next(item for item in results if item["name"] == "high_resolution_mobile")
    near_bound = next(item for item in results if item["name"] == "near_bound")
    timeout_proof = prove_timeout_cleanup(cases[-1], executable, tessdata_dir)
    forbidden_environment_keys = sorted(
        key
        for key in sanitized_environment(dict(os.environ), executable, tessdata_dir)
        if any(pattern in key.upper() for pattern in SENSITIVE_ENV_PATTERNS)
    )
    return {
        "schema_version": "sprint-4a-d2-tesseract-spike-1.0.0",
        "executable": {
            "name": executable.name,
            "bytes": executable.stat().st_size,
            "sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
        },
        "trained_data": {
            "name": model_path.name,
            "bytes": len(model_bytes),
            "sha256": hashlib.sha256(model_bytes).hexdigest(),
        },
        "startup": startup,
        "first_ocr": first,
        "warm_ocr": warm,
        "cases": results,
        "summary": {
            "case_count": len(results),
            "completed_count": len(completed),
            "timed_out_count": sum(bool(item.get("timed_out")) for item in results),
            "mean_character_accuracy": statistics.fmean(
                cast(float, item["character_accuracy"]) for item in completed
            ),
            "url_case_count": len(url_cases),
            "url_readable_case_count": sum(
                bool(item["url_tokens_readable"]) for item in url_cases
            ),
            "normal_seconds": normal.get("seconds"),
            "large_seconds": large.get("seconds"),
            "near_bound_seconds": near_bound.get("seconds"),
            "near_bound_timed_out": near_bound.get("timed_out"),
            "peak_job_memory_bytes": max(
                (
                    cast(int, item["peak_job_memory_bytes"])
                    for item in completed
                    if item.get("peak_job_memory_bytes") is not None
                ),
                default=None,
            ),
        },
        "preprocessing": selected_preprocessing,
        "timeout_proof": timeout_proof,
        "environment": {
            "keys": sorted(
                sanitized_environment(dict(os.environ), executable, tessdata_dir)
            ),
            "forbidden_keys": forbidden_environment_keys,
        },
        "limits": {
            "deadline_seconds": DEADLINE_SECONDS,
            "hard_cleanup_seconds": HARD_CLEANUP_SECONDS,
            "tsv_bytes": MAX_TSV_BYTES,
            "stderr_bytes": MAX_STDERR_BYTES,
            "words": MAX_WORDS,
            "characters": MAX_TEXT_CHARACTERS,
        },
        "case_manifest": [
            {
                "name": case.name,
                "sha256": hashlib.sha256(case.image_bytes).hexdigest(),
            }
            for case in cases
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--executable", required=True, type=Path)
    parser.add_argument("--tessdata-dir", required=True, type=Path)
    parser.add_argument(
        "--repository-root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
    )
    args = parser.parse_args()
    result = run_benchmark(
        args.repository_root.resolve(), args.executable, args.tessdata_dir
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
