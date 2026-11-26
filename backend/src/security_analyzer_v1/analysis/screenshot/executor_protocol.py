"""Narrow versioned IPC protocol for the local OCR broker."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

from security_analyzer_v1.analysis.screenshot.limits import MAX_OCR_PGM_BYTES

OCR_EXECUTOR_PROTOCOL_VERSION = "screenshot-ocr-executor-1.0.0"
MAX_EXECUTOR_HEADER_BYTES = 512
_TOKEN = re.compile(r"\A[a-f0-9]{32}\Z")


class OcrExecutorProtocolError(ValueError):
    """A privacy-safe malformed-message error."""


@dataclass(frozen=True, slots=True, repr=False)
class OcrExecutorRequest:
    protocol_version: str
    pgm_byte_count: int
    request_token: str
    pgm_bytes: bytes

    def __repr__(self) -> str:
        return (
            "OcrExecutorRequest(protocol_version="
            f"{self.protocol_version!r}, pgm_byte_count={self.pgm_byte_count})"
        )


def encode_request(pgm_bytes: bytes, request_token: str) -> bytes:
    _validate_fields(
        OCR_EXECUTOR_PROTOCOL_VERSION,
        len(pgm_bytes),
        request_token,
        pgm_bytes,
    )
    header = json.dumps(
        {
            "pgm_byte_count": len(pgm_bytes),
            "protocol_version": OCR_EXECUTOR_PROTOCOL_VERSION,
            "request_token": request_token,
        },
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("ascii")
    if len(header) > MAX_EXECUTOR_HEADER_BYTES:  # pragma: no cover - invariant
        raise OcrExecutorProtocolError("OCR executor header exceeds its boundary.")
    return len(header).to_bytes(4, "big") + header + pgm_bytes


def decode_request(payload: bytes) -> OcrExecutorRequest:
    if len(payload) < 5:
        raise OcrExecutorProtocolError("OCR executor message is incomplete.")
    header_size = int.from_bytes(payload[:4], "big")
    if header_size < 2 or header_size > MAX_EXECUTOR_HEADER_BYTES:
        raise OcrExecutorProtocolError("OCR executor header is invalid.")
    header_end = 4 + header_size
    if header_end > len(payload):
        raise OcrExecutorProtocolError("OCR executor message is incomplete.")
    try:
        decoded = json.loads(payload[4:header_end].decode("ascii"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise OcrExecutorProtocolError("OCR executor header is invalid.") from error
    if not isinstance(decoded, dict) or set(decoded) != {
        "pgm_byte_count",
        "protocol_version",
        "request_token",
    }:
        raise OcrExecutorProtocolError(
            "OCR executor header contains unsupported fields."
        )
    protocol_version = decoded["protocol_version"]
    byte_count = decoded["pgm_byte_count"]
    request_token = decoded["request_token"]
    if (
        not isinstance(protocol_version, str)
        or not isinstance(byte_count, int)
        or isinstance(byte_count, bool)
        or not isinstance(request_token, str)
    ):
        raise OcrExecutorProtocolError("OCR executor header types are invalid.")
    pgm_bytes = payload[header_end:]
    _validate_fields(protocol_version, byte_count, request_token, pgm_bytes)
    return OcrExecutorRequest(
        protocol_version=protocol_version,
        pgm_byte_count=byte_count,
        request_token=request_token,
        pgm_bytes=pgm_bytes,
    )


def _validate_fields(
    protocol_version: str,
    byte_count: int,
    request_token: str,
    pgm_bytes: bytes,
) -> None:
    if protocol_version != OCR_EXECUTOR_PROTOCOL_VERSION:
        raise OcrExecutorProtocolError("OCR executor protocol version is unsupported.")
    if not _TOKEN.fullmatch(request_token):
        raise OcrExecutorProtocolError("OCR executor request token is invalid.")
    if byte_count != len(pgm_bytes):
        raise OcrExecutorProtocolError("OCR executor byte count does not match.")
    if byte_count < 12 or byte_count > MAX_OCR_PGM_BYTES:
        raise OcrExecutorProtocolError("OCR executor PGM length is invalid.")
