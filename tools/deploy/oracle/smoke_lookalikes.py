"""Bounded public regression smoke: submit text only, never visit its URLs."""

import json
from urllib.request import Request, urlopen

BASE = "https://currentzero.144-24-18-73.sslip.io"
SESSION = "X-QuishGuard-Temporary-Session"


def call(path, body=None, headers=None):
    request_headers = dict(headers or {})
    payload = None
    if body is not None:
        payload = json.dumps(body).encode()
        request_headers["Content-Type"] = "application/json"
    with urlopen(
        Request(BASE + path, data=payload, headers=request_headers), timeout=30
    ) as response:
        assert response.status == 200
        return json.load(response), dict(response.headers)


def main():
    for url, expected in [
        ("micr0soft-secure-login.com", "high_risk"),
        ("https://paypa1-verify.example.com/", "high_risk"),
        ("https://g00gle.example.com/", "caution"),
        ("https://login.microsoft.com/", "low_risk"),
        ("https://pineapple.example.com/", "low_risk"),
    ]:
        result, headers = call("/api/v1/analyses/url", {"url": url})
        assert result["risk"]["level"] == expected
        assert result["feature_schema_version"] == "url-lexical-1.1.0"
        evidence = {item["evidence_id"] for item in result["suspicious_evidence"]}
        assert ("brand_lookalike_domain" in evidence) == (expected != "low_risk")
        print(
            json.dumps(
                {"check": "url_lookalike", "input": url, "risk": expected, "pass": True}
            )
        )
        if url == "micr0soft-secure-login.com":
            owned = {
                SESSION: next(
                    value
                    for key, value in headers.items()
                    if key.lower() == SESSION.lower()
                )
            }
            analysis_id = result["analysis_id"]
            experience, _ = call(
                f"/api/v2/analyses/{analysis_id}/result-experience", {}, owned
            )
            assert experience["safer_example"] is not None
            assert "brand_lookalike_domain" in json.dumps(experience)
            quiz, _ = call(
                f"/api/v1/analyses/{analysis_id}/knowledge-check", headers=owned
            )
            assert quiz["status"] == "available"
            assert "0" in quiz["question"]
            print(
                json.dumps(
                    {"check": "grounded_example_and_lookalike_quiz", "pass": True}
                )
            )


if __name__ == "__main__":
    main()
