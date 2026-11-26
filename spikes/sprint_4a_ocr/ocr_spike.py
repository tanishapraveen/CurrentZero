"""Disposable Sprint 4A-D OCR feasibility and isolation harness.

This module is deliberately not imported by the application and exposes no
HTTP route. It uses only inert, authored text and writes generated images only
to in-memory buffers.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import importlib
import json
import os
import queue
import re
import socket
import statistics
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Any, BinaryIO, Final

from PIL import Image, ImageDraw, ImageFont

MAX_ENCODED_BYTES: Final = 8 * 1024 * 1024
MAX_AXIS: Final = 8_192
MAX_PIXELS: Final = 20_000_000
MAX_CHARACTERS: Final = 20_000
MAX_LINES: Final = 500
NORMAL_DEADLINE_SECONDS: Final = 8.0
HARD_CLEANUP_SECONDS: Final = 2.0

EXPECTED_MODELS: Final = {
    "ch_ppocr_mobile_v2.0_cls_mobile.onnx": (
        585_532,
        "e47acedf663230f8863ff1ab0e64dd2d82b838fceb5957146dab185a89d6215c",
    ),
    "PP-OCRv6_det_small.onnx": (
        9_929_594,
        "090f04abcd9d9a7498bc4ebf677e4cb9bdce1fe4197ddb7e529f1ef44e1ff94f",
    ),
    "PP-OCRv6_rec_small.onnx": (
        21_234_383,
        "6f327246b50388f3c176ae304bd95767ea6dc0c9ae92153ef8cbe210b3c14884",
    ),
}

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

SAFE_ENV_KEYS: Final = {
    "COMSPEC",
    "NUMBER_OF_PROCESSORS",
    "OS",
    "PATH",
    "PATHEXT",
    "PROCESSOR_ARCHITECTURE",
    "PROCESSOR_IDENTIFIER",
    "PROCESSOR_LEVEL",
    "PROCESSOR_REVISION",
    "PROGRAMDATA",
    "SYSTEMDRIVE",
    "SYSTEMROOT",
    "TEMP",
    "TMP",
    "USERPROFILE",
    "WINDIR",
}


@dataclass(frozen=True, slots=True)
class EvaluationCase:
    name: str
    image_bytes: bytes
    expected_text: str
    contains_url: bool = False


def normalized_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.casefold()).strip()


def character_accuracy(expected: str, actual: str) -> float:
    left = normalized_text(expected)
    right = normalized_text(actual)
    if not left:
        return 1.0 if not right else 0.0
    previous = list(range(len(right) + 1))
    for left_index, left_character in enumerate(left, start=1):
        current = [left_index]
        for right_index, right_character in enumerate(right, start=1):
            substitution = previous[right_index - 1] + (
                left_character != right_character
            )
            current.append(
                min(previous[right_index] + 1, current[-1] + 1, substitution)
            )
        previous = current
    distance = previous[-1]
    return max(0.0, 1.0 - distance / max(len(left), len(right), 1))


def validate_image_bytes(image_bytes: bytes) -> tuple[int, int, str]:
    if not image_bytes or len(image_bytes) > MAX_ENCODED_BYTES:
        raise ValueError("encoded image exceeds the spike boundary")
    with Image.open(BytesIO(image_bytes)) as image:
        width, height = image.size
        if (
            width <= 0
            or height <= 0
            or width > MAX_AXIS
            or height > MAX_AXIS
            or width * height > MAX_PIXELS
        ):
            raise ValueError("decoded dimensions exceed the spike boundary")
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError("multi-frame images are not accepted")
        if image.format not in {"PNG", "JPEG"}:
            raise ValueError("only PNG and JPEG are accepted")
        return width, height, image.format


def sanitized_worker_environment(source: dict[str, str]) -> dict[str, str]:
    result = {key: value for key, value in source.items() if key in SAFE_ENV_KEYS}
    result.update(
        {
            "PYTHONIOENCODING": "utf-8",
            "PYTHONUTF8": "1",
            "RAPIDOCR_SKIP_UPDATE_CHECK": "1",
        }
    )
    return result


def _font(size: int, *, bold: bool = False) -> ImageFont.FreeTypeFont:
    filename = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(
        str(Path(os.environ["WINDIR"]) / "Fonts" / filename), size
    )


def _encode(image: Image.Image, *, jpeg_quality: int | None = None) -> bytes:
    buffer = BytesIO()
    if jpeg_quality is None:
        image.save(buffer, format="PNG", optimize=True)
    else:
        image.save(buffer, format="JPEG", quality=jpeg_quality, optimize=True)
    value = buffer.getvalue()
    validate_image_bytes(value)
    return value


def _plain_case(
    name: str,
    lines: list[str],
    *,
    size: tuple[int, int] = (1_200, 700),
    font_size: int = 38,
    foreground: str = "#111827",
    background: str = "#ffffff",
    jpeg_quality: int | None = None,
    contains_url: bool = False,
) -> EvaluationCase:
    image = Image.new("RGB", size, background)
    draw = ImageDraw.Draw(image)
    font = _font(font_size)
    heading = _font(font_size + 6, bold=True)
    y = 56
    for index, line in enumerate(lines):
        draw.text((64, y), line, fill=foreground, font=heading if index == 0 else font)
        y += font_size + 28
    expected = " ".join(lines)
    return EvaluationCase(
        name=name,
        image_bytes=_encode(image, jpeg_quality=jpeg_quality),
        expected_text=expected,
        contains_url=contains_url,
    )


def build_evaluation_cases(repository_root: Path) -> list[EvaluationCase]:
    cases = [
        _plain_case(
            "clear_message",
            ["Account notice", "Review this message using an app you already trust."],
        ),
        _plain_case(
            "email_like",
            [
                "From: Example Support",
                "Subject: Routine account update",
                "Open the saved Example app to review the update.",
            ],
        ),
        _plain_case(
            "login_style",
            ["Example Portal", "Email address", "Password", "Sign in"],
        ),
        _plain_case(
            "small_text",
            [
                "Security reminder",
                "Never share a password or one-time verification code.",
            ],
            font_size=20,
        ),
        _plain_case(
            "large_text",
            ["VERIFY INDEPENDENTLY", "Use a trusted app or saved bookmark."],
            font_size=62,
        ),
        _plain_case(
            "dark_mode",
            ["New message", "Visit example.com/help for public documentation."],
            foreground="#f9fafb",
            background="#111827",
            contains_url=True,
        ),
        _plain_case(
            "light_mode",
            ["Payment request", "Confirm the request by calling a known number."],
        ),
        _plain_case(
            "moderate_compression",
            ["Example alert", "Read more at example.org/security?id=123"],
            jpeg_quality=58,
            contains_url=True,
        ),
        _plain_case(
            "url_domain",
            [
                "Visible address",
                "https://example.com/help?case=123#details",
                "Registered domain: example.com",
            ],
            contains_url=True,
        ),
        _plain_case(
            "numbers_punctuation",
            ["Reference: AB-2048", "Time: 10:45 AM", "Amount shown: $42.75"],
        ),
    ]

    mobile_lines = [
        "Example Messages",
        "Security notice",
        "A request asks you to review an account update.",
        "Do not use an unexpected link.",
        "Open your saved app and verify independently.",
        "Public help: example.com/help",
    ]
    cases.append(
        _plain_case(
            "high_resolution_mobile",
            mobile_lines,
            size=(1_440, 3_200),
            font_size=42,
            contains_url=True,
        )
    )

    qr_source = repository_root / "shared" / "fixtures" / "qr_url_example_com.png"
    with Image.open(qr_source) as qr_image:
        qr = qr_image.convert("RGB").resize((420, 420))
    qr_canvas = Image.new("RGB", (1_400, 900), "white")
    qr_canvas.paste(qr, (64, 210))
    qr_draw = ImageDraw.Draw(qr_canvas)
    qr_draw.text(
        (540, 120), "QR beside visible text", fill="black", font=_font(46, bold=True)
    )
    qr_draw.text(
        (540, 230), "The QR uses a safe documentation", fill="black", font=_font(34)
    )
    qr_draw.text((540, 290), "domain: example.com", fill="black", font=_font(34))
    cases.append(
        EvaluationCase(
            name="qr_adjacent_text",
            image_bytes=_encode(qr_canvas),
            expected_text=(
                "QR beside visible text The QR uses a safe documentation "
                "domain: example.com"
            ),
            contains_url=True,
        )
    )

    columns = Image.new("RGB", (1_600, 1_100), "white")
    column_draw = ImageDraw.Draw(columns)
    column_draw.text((70, 60), "Message", fill="black", font=_font(46, bold=True))
    column_draw.text((70, 150), "Review the request", fill="black", font=_font(34))
    column_draw.text((70, 215), "without opening links.", fill="black", font=_font(34))
    column_draw.line((800, 40, 800, 1_020), fill="#9ca3af", width=3)
    column_draw.text((870, 60), "Safe check", fill="black", font=_font(46, bold=True))
    column_draw.text((870, 150), "Use example.com", fill="black", font=_font(34))
    column_draw.text((870, 215), "from a saved bookmark.", fill="black", font=_font(34))
    cases.append(
        EvaluationCase(
            name="multi_column",
            image_bytes=_encode(columns),
            expected_text=(
                "Message Review the request without opening links. Safe check "
                "Use example.com from a saved bookmark."
            ),
            contains_url=True,
        )
    )

    near_bound = _plain_case(
        "near_bound",
        [
            "Near-bound authored screenshot",
            "This 4096 by 4800 image remains below twenty million pixels.",
            "Verify using example.com/help",
        ],
        size=(4_096, 4_800),
        font_size=66,
        contains_url=True,
    )
    cases.append(near_bound)
    return cases


class WorkerSupervisor:
    def __init__(self, worker_script: Path) -> None:
        self._worker_script = worker_script
        self._process: subprocess.Popen[bytes] | None = None
        self._responses: queue.Queue[dict[str, Any]] = queue.Queue()
        self._reader: threading.Thread | None = None

    @property
    def process_id(self) -> int | None:
        return self._process.pid if self._process is not None else None

    def start(self, timeout: float = 20.0) -> dict[str, Any]:
        if self._process is not None:
            raise RuntimeError("worker already started")
        self._process = subprocess.Popen(
            [sys.executable, str(self._worker_script), "--worker"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=sanitized_worker_environment(dict(os.environ)),
        )
        self._reader = threading.Thread(target=self._read_responses, daemon=True)
        self._reader.start()
        return self._responses.get(timeout=timeout)

    def request(
        self,
        image_bytes: bytes,
        *,
        timeout: float = NORMAL_DEADLINE_SECONDS,
    ) -> dict[str, Any]:
        validate_image_bytes(image_bytes)
        self._write_command({"command": "ocr", "size": len(image_bytes)}, image_bytes)
        try:
            return self._responses.get(timeout=timeout)
        except queue.Empty as error:
            self.terminate()
            raise TimeoutError("OCR worker exceeded its deadline") from error

    def force_timeout(self, seconds: float, timeout: float) -> float:
        started = time.perf_counter()
        self._write_command({"command": "sleep", "seconds": seconds})
        try:
            self._responses.get(timeout=timeout)
        except queue.Empty:
            self.terminate()
        else:
            raise AssertionError("forced timeout unexpectedly completed")
        return time.perf_counter() - started

    def close(self) -> None:
        process = self._process
        if process is None:
            return
        if process.poll() is None:
            self._write_command({"command": "stop"})
            try:
                process.wait(timeout=HARD_CLEANUP_SECONDS)
            except subprocess.TimeoutExpired:
                self.terminate()
        self._process = None

    def terminate(self) -> None:
        process = self._process
        if process is None:
            return
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=HARD_CLEANUP_SECONDS)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=HARD_CLEANUP_SECONDS)
        self._process = None

    def _write_command(self, command: dict[str, Any], body: bytes = b"") -> None:
        process = self._process
        if process is None or process.stdin is None or process.poll() is not None:
            raise RuntimeError("OCR worker is not running")
        process.stdin.write(json.dumps(command).encode("utf-8") + b"\n")
        if body:
            process.stdin.write(body)
        process.stdin.flush()

    def _read_responses(self) -> None:
        process = self._process
        if process is None or process.stdout is None:
            return
        for raw_line in process.stdout:
            try:
                parsed = json.loads(raw_line)
            except json.JSONDecodeError:
                parsed = {"event": "invalid_worker_output"}
            self._responses.put(parsed)


def _working_set() -> tuple[int, int]:
    if os.name != "nt":
        return 0, 0

    class ProcessMemoryCounters(ctypes.Structure):
        _fields_ = [
            ("cb", ctypes.c_ulong),
            ("PageFaultCount", ctypes.c_ulong),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
        ]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    psapi.GetProcessMemoryInfo.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(ProcessMemoryCounters),
        ctypes.c_ulong,
    ]
    psapi.GetProcessMemoryInfo.restype = ctypes.c_int

    counters = ProcessMemoryCounters()
    counters.cb = ctypes.sizeof(counters)
    handle = kernel32.GetCurrentProcess()
    succeeded = psapi.GetProcessMemoryInfo(
        handle,
        ctypes.byref(counters),
        counters.cb,
    )
    if not succeeded:
        return 0, 0
    return int(counters.WorkingSetSize), int(counters.PeakWorkingSetSize)


def _install_network_guard() -> list[str]:
    attempts: list[str] = []

    def deny(*args: object, **kwargs: object) -> None:
        target = repr(args[:2])[:200]
        attempts.append(target)
        raise OSError("outbound networking is disabled for the OCR spike worker")

    socket.socket.connect = deny  # type: ignore[method-assign]
    socket.socket.connect_ex = deny  # type: ignore[method-assign,assignment]
    socket.create_connection = deny  # type: ignore[assignment]
    socket.getaddrinfo = deny  # type: ignore[assignment]
    return attempts


def _emit(payload: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(payload, ensure_ascii=True) + "\n")
    sys.stdout.flush()


def _worker_main() -> int:
    total_started = time.perf_counter()
    network_attempts = _install_network_guard()
    import_started = time.perf_counter()
    rapidocr_module = importlib.import_module("rapidocr")
    rapid_ocr = rapidocr_module.RapidOCR

    import_seconds = time.perf_counter() - import_started
    init_started = time.perf_counter()
    engine = rapid_ocr(
        params={
            "Global.log_level": "error",
            "EngineConfig.onnxruntime.intra_op_num_threads": 4,
            "EngineConfig.onnxruntime.inter_op_num_threads": 1,
        }
    )
    init_seconds = time.perf_counter() - init_started
    current_memory, peak_memory = _working_set()
    forbidden_keys = sorted(
        key
        for key in os.environ
        if any(pattern in key.upper() for pattern in SENSITIVE_ENV_PATTERNS)
    )
    _emit(
        {
            "event": "ready",
            "import_seconds": import_seconds,
            "engine_init_seconds": init_seconds,
            "process_start_to_ready_seconds": time.perf_counter() - total_started,
            "working_set_bytes": current_memory,
            "peak_working_set_bytes": peak_memory,
            "environment_keys": sorted(os.environ),
            "forbidden_environment_keys": forbidden_keys,
            "network_attempts": list(network_attempts),
        }
    )

    input_stream: BinaryIO = sys.stdin.buffer
    while raw_command := input_stream.readline():
        command = json.loads(raw_command)
        if command["command"] == "stop":
            return 0
        if command["command"] == "sleep":
            time.sleep(float(command["seconds"]))
            _emit({"event": "slept"})
            continue
        if command["command"] != "ocr":
            _emit({"event": "error", "code": "unknown_command"})
            continue
        size = int(command["size"])
        if size <= 0 or size > MAX_ENCODED_BYTES:
            _emit({"event": "error", "code": "invalid_size"})
            continue
        image_bytes = input_stream.read(size)
        if len(image_bytes) != size:
            _emit({"event": "error", "code": "short_body"})
            continue
        started = time.perf_counter()
        try:
            output = engine(image_bytes)
            texts = tuple(output.txts or ())[:MAX_LINES]
            scores = tuple(float(score) for score in (output.scores or ()))[:MAX_LINES]
            bounded_texts: list[str] = []
            remaining = MAX_CHARACTERS
            for text in texts:
                if remaining <= 0:
                    break
                value = str(text)[:remaining]
                bounded_texts.append(value)
                remaining -= len(value)
            current_memory, peak_memory = _working_set()
            _emit(
                {
                    "event": "ocr",
                    "seconds": time.perf_counter() - started,
                    "texts": bounded_texts,
                    "scores": list(scores[: len(bounded_texts)]),
                    "working_set_bytes": current_memory,
                    "peak_working_set_bytes": peak_memory,
                    "network_attempts": list(network_attempts),
                }
            )
        # The worker boundary must convert arbitrary third-party/native failures
        # into bounded metadata instead of leaking a traceback or hanging.
        except Exception as error:  # noqa: BLE001  # pragma: no cover
            current_memory, peak_memory = _working_set()
            _emit(
                {
                    "event": "error",
                    "code": type(error).__name__,
                    "seconds": time.perf_counter() - started,
                    "working_set_bytes": current_memory,
                    "peak_working_set_bytes": peak_memory,
                    "network_attempts": list(network_attempts),
                }
            )
    return 0


def verify_model_artifacts() -> list[dict[str, Any]]:
    rapidocr_module = importlib.import_module("rapidocr")
    module_path = rapidocr_module.__file__
    if module_path is None:
        raise RuntimeError("RapidOCR package path is unavailable")
    model_directory = Path(module_path).resolve().parent / "models"
    findings: list[dict[str, Any]] = []
    for filename, (expected_size, expected_digest) in EXPECTED_MODELS.items():
        model_path = model_directory / filename
        model_bytes = model_path.read_bytes()
        digest = hashlib.sha256(model_bytes).hexdigest()
        if len(model_bytes) != expected_size or digest != expected_digest:
            raise RuntimeError(f"governed model mismatch: {filename}")
        findings.append(
            {"filename": filename, "bytes": len(model_bytes), "sha256": digest}
        )
    discovered = sorted(path.name for path in model_directory.glob("*.onnx"))
    if discovered != sorted(EXPECTED_MODELS):
        raise RuntimeError("unexpected packaged OCR model set")
    return findings


def run_benchmark(repository_root: Path) -> dict[str, Any]:
    models = verify_model_artifacts()
    cases = build_evaluation_cases(repository_root)
    worker_script = Path(__file__).resolve()
    supervisor = WorkerSupervisor(worker_script)
    ready = supervisor.start()
    case_results: list[dict[str, Any]] = []
    try:
        for case in cases:
            width, height, image_format = validate_image_bytes(case.image_bytes)
            response = supervisor.request(case.image_bytes, timeout=45.0)
            actual_text = " ".join(response.get("texts", []))
            scores = [float(value) for value in response.get("scores", [])]
            expected_url_tokens = re.findall(
                r"(?:https?://)?(?:[a-z0-9-]+\.)+[a-z]{2,}(?:/[^\s]*)?",
                case.expected_text.casefold(),
            )
            case_results.append(
                {
                    "name": case.name,
                    "width": width,
                    "height": height,
                    "format": image_format,
                    "encoded_bytes": len(case.image_bytes),
                    "seconds": response.get("seconds"),
                    "within_normal_deadline": (
                        float(response.get("seconds", 999.0)) <= NORMAL_DEADLINE_SECONDS
                    ),
                    "character_accuracy": character_accuracy(
                        case.expected_text, actual_text
                    ),
                    "expected_url_tokens": expected_url_tokens,
                    "url_tokens_readable": all(
                        token in normalized_text(actual_text)
                        for token in expected_url_tokens
                    ),
                    "mean_confidence": statistics.fmean(scores) if scores else None,
                    "line_count": len(response.get("texts", [])),
                    "actual_text": actual_text,
                    "network_attempts": response.get("network_attempts", []),
                    "working_set_bytes": response.get("working_set_bytes"),
                    "peak_working_set_bytes": response.get("peak_working_set_bytes"),
                }
            )
    finally:
        supervisor.close()

    timeout_supervisor = WorkerSupervisor(worker_script)
    timeout_ready = timeout_supervisor.start()
    timeout_cleanup_seconds = timeout_supervisor.force_timeout(
        30.0,
        NORMAL_DEADLINE_SECONDS,
    )

    replacement = WorkerSupervisor(worker_script)
    replacement_ready = replacement.start()
    replacement_result = replacement.request(cases[0].image_bytes, timeout=45.0)
    replacement.close()

    latencies = [float(item["seconds"]) for item in case_results]
    normal = next(item for item in case_results if item["name"] == "clear_message")
    large = next(
        item for item in case_results if item["name"] == "high_resolution_mobile"
    )
    near_bound = next(item for item in case_results if item["name"] == "near_bound")
    return {
        "schema_version": "sprint-4a-d-ocr-spike-1.0.0",
        "models": models,
        "ready": ready,
        "cases": case_results,
        "summary": {
            "case_count": len(case_results),
            "successful_case_count": sum(
                item["line_count"] > 0 for item in case_results
            ),
            "mean_character_accuracy": statistics.fmean(
                float(item["character_accuracy"]) for item in case_results
            ),
            "url_case_count": sum(
                bool(item["expected_url_tokens"]) for item in case_results
            ),
            "url_readable_case_count": sum(
                bool(item["expected_url_tokens"]) and item["url_tokens_readable"]
                for item in case_results
            ),
            "latency_median_seconds": statistics.median(latencies),
            "latency_max_seconds": max(latencies),
            "normal_seconds": normal["seconds"],
            "large_seconds": large["seconds"],
            "near_bound_seconds": near_bound["seconds"],
            "all_network_attempts": sorted(
                {
                    attempt
                    for item in case_results
                    for attempt in item["network_attempts"]
                }
            ),
        },
        "timeout_proof": {
            "ready": timeout_ready,
            "deadline_seconds": NORMAL_DEADLINE_SECONDS,
            "cleanup_elapsed_seconds": timeout_cleanup_seconds,
            "terminated": timeout_supervisor.process_id is None,
        },
        "replacement_proof": {
            "ready": replacement_ready,
            "event": replacement_result.get("event"),
            "texts_returned": len(replacement_result.get("texts", [])),
            "network_attempts": replacement_result.get("network_attempts", []),
        },
        "limits": {
            "encoded_bytes": MAX_ENCODED_BYTES,
            "max_axis": MAX_AXIS,
            "max_pixels": MAX_PIXELS,
            "retained_characters": MAX_CHARACTERS,
            "retained_lines": MAX_LINES,
            "normal_deadline_seconds": NORMAL_DEADLINE_SECONDS,
            "hard_cleanup_seconds": NORMAL_DEADLINE_SECONDS + HARD_CLEANUP_SECONDS,
        },
        "case_manifest": [
            {"name": case.name, "sha256": hashlib.sha256(case.image_bytes).hexdigest()}
            for case in cases
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", action="store_true")
    parser.add_argument(
        "--repository-root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
    )
    args = parser.parse_args()
    if args.worker:
        return _worker_main()
    result = run_benchmark(args.repository_root.resolve())
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
