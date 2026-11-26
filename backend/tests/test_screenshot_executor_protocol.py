"""Security tests for the narrow screenshot OCR executor protocol."""

import json

import pytest

from security_analyzer_v1.analysis.screenshot.executor_protocol import (
    MAX_EXECUTOR_HEADER_BYTES,
    OCR_EXECUTOR_PROTOCOL_VERSION,
    OcrExecutorProtocolError,
    decode_request,
    encode_request,
)


def _pgm() -> bytes:
    return b"P5\n1 1\n255\n\x7f"


def test_executor_protocol_round_trip_contains_only_approved_fields() -> None:
    encoded = encode_request(_pgm(), "a" * 32)
    decoded = decode_request(encoded)

    assert decoded.protocol_version == OCR_EXECUTOR_PROTOCOL_VERSION
    assert decoded.pgm_byte_count == len(_pgm())
    assert decoded.request_token == "a" * 32
    assert decoded.pgm_bytes == _pgm()
    assert "pgm_bytes" not in repr(decoded)


@pytest.mark.parametrize(
    "forbidden_field",
    ["image", "command", "args", "mount", "environment", "network", "path"],
)
def test_executor_protocol_rejects_runtime_control_fields(
    forbidden_field: str,
) -> None:
    header = {
        "pgm_byte_count": len(_pgm()),
        "protocol_version": OCR_EXECUTOR_PROTOCOL_VERSION,
        "request_token": "b" * 32,
        forbidden_field: "attacker-controlled",
    }
    raw_header = json.dumps(header).encode("ascii")

    with pytest.raises(
        OcrExecutorProtocolError,
        match="unsupported fields",
    ):
        decode_request(len(raw_header).to_bytes(4, "big") + raw_header + _pgm())


@pytest.mark.parametrize(
    "payload",
    [
        b"",
        b"\x00\x00\x10\x00{}",
        b"\x00\x00\x00\x02[]" + _pgm(),
        b"\x00\x00\x00\x02{}" + _pgm(),
    ],
)
def test_executor_protocol_rejects_malformed_messages(payload: bytes) -> None:
    with pytest.raises(OcrExecutorProtocolError):
        decode_request(payload)


def test_executor_protocol_rejects_length_and_token_mismatch() -> None:
    encoded = encode_request(_pgm(), "c" * 32)
    header_size = int.from_bytes(encoded[:4], "big")
    header = json.loads(encoded[4 : 4 + header_size])
    header["pgm_byte_count"] += 1
    changed = json.dumps(header, separators=(",", ":")).encode("ascii")

    with pytest.raises(OcrExecutorProtocolError, match="byte count"):
        decode_request(len(changed).to_bytes(4, "big") + changed + _pgm())
    with pytest.raises(OcrExecutorProtocolError, match="token"):
        encode_request(_pgm(), "../not-a-token")


def _encoded_with_header(header: object, pgm: bytes = _pgm()) -> bytes:
    raw_header = json.dumps(header, separators=(",", ":")).encode("ascii")
    return len(raw_header).to_bytes(4, "big") + raw_header + pgm


@pytest.mark.parametrize(
    "header",
    [
        {
            "pgm_byte_count": len(_pgm()),
            "protocol_version": 1,
            "request_token": "d" * 32,
        },
        {
            "pgm_byte_count": True,
            "protocol_version": OCR_EXECUTOR_PROTOCOL_VERSION,
            "request_token": "d" * 32,
        },
        {
            "pgm_byte_count": len(_pgm()),
            "protocol_version": OCR_EXECUTOR_PROTOCOL_VERSION,
            "request_token": 12,
        },
    ],
)
def test_executor_protocol_rejects_typed_header_confusion(header: object) -> None:
    with pytest.raises(OcrExecutorProtocolError, match="types"):
        decode_request(_encoded_with_header(header))


def test_executor_protocol_rejects_version_and_pgm_size_boundaries() -> None:
    wrong_version = {
        "pgm_byte_count": len(_pgm()),
        "protocol_version": "screenshot-ocr-executor-0.0.0",
        "request_token": "e" * 32,
    }
    with pytest.raises(OcrExecutorProtocolError, match="version"):
        decode_request(_encoded_with_header(wrong_version))
    with pytest.raises(OcrExecutorProtocolError, match="PGM length"):
        encode_request(b"P5", "e" * 32)


def test_executor_protocol_rejects_truncated_and_non_ascii_headers() -> None:
    with pytest.raises(OcrExecutorProtocolError, match="incomplete"):
        decode_request((20).to_bytes(4, "big") + b"{}")
    with pytest.raises(OcrExecutorProtocolError, match="header is invalid"):
        decode_request((2).to_bytes(4, "big") + b"\xff\xff" + _pgm())
    with pytest.raises(OcrExecutorProtocolError, match="header is invalid"):
        decode_request((MAX_EXECUTOR_HEADER_BYTES + 1).to_bytes(4, "big") + b"{}")
