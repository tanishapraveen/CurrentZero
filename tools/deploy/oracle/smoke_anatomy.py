"""Public synthetic URL -> private explanation checks. No target URL is opened."""

import json
from urllib.request import Request, urlopen

BASE = "https://currentzero.144-24-18-73.sslip.io"
SESSION = "X-QuishGuard-Temporary-Session"


def call(path, body, headers=None):
    request_headers = {**(headers or {}), "Content-Type": "application/json"}
    with urlopen(
        Request(BASE + path, data=json.dumps(body).encode(), headers=request_headers),
        timeout=30,
    ) as response:
        assert response.status == 200
        return json.load(response), response.headers


def main():
    for name, url, risk, available in [
        (
            "numeric_high",
            "http://203.0.113.42/secure-login/verify-account",
            "high_risk",
            True,
        ),
        ("numeric_caution", "https://192.0.2.19/login", "caution", True),
        ("shortened_task", "https://bit.ly/verify-account", "caution", True),
        ("http_task", "http://example.com/login/verify", "caution", True),
        ("deep_name_task", "https://a.b.c.example.com/login/verify", "caution", True),
        ("numeric_only", "https://192.0.2.1/help", "caution", False),
        ("official_login", "https://login.microsoft.com/verify", "low_risk", False),
        (
            "existing_lookalike",
            "https://micr0soft-login.example.com/",
            "high_risk",
            True,
        ),
    ]:
        result, headers = call("/api/v1/analyses/url", {"url": url})
        experience, _ = call(
            f"/api/v2/analyses/{result['analysis_id']}/result-experience",
            {},
            {SESSION: headers[SESSION]},
        )
        assert (
            experience["composition_policy_version"]
            == "result-composition-policy-2.2.2"
        )
        assert experience["risk"] == result["risk"]["level"] == risk
        anatomy = experience["attack_anatomy"]
        assert (anatomy["status"] == "available") == available
        ids = {item["evidence_id"] for item in result["suspicious_evidence"]}
        assert all(set(item["evidence_ids"]) <= ids for item in anatomy["items"])
        assert url not in json.dumps(anatomy)
        print(
            json.dumps(
                {
                    "check": name,
                    "risk": risk,
                    "anatomy": anatomy["status"],
                    "pass": True,
                }
            )
        )


if __name__ == "__main__":
    main()
