"""Local waveform alignment check. This does not replace human listening."""

import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy.signal import correlate

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out/narration-r1"
FFMPEG = ROOT / "node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe"
timing = json.loads((ROOT / "src/cinematic/narration-timing.json").read_text())


def samples(source: Path, name: str) -> np.ndarray:
    destination = OUT / "audio" / f"verify-{name}.wav"
    subprocess.run(
        [
            str(FFMPEG),
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(source),
            "-map",
            "0:a:0",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-c:a",
            "pcm_s16le",
            str(destination),
        ],
        check=True,
        timeout=90,
        capture_output=True,
    )
    with wave.open(str(destination)) as audio:
        assert audio.getframerate() == 16000 and audio.getnchannels() == 1
        return np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2").astype(
            np.float64
        )


reference = samples(OUT / "audio/mastered.wav", "reference")
reports = []
for variant in ["master", "web", "reduced"]:
    actual = samples(OUT / f"iloveyou-narrated-{variant}.mp4", variant)
    checks = []
    for index, phrase in enumerate(timing["phrases"]):
        # Measure within speech, away from clip boundaries and added quiet gaps.
        start = round((phrase["start"] + 0.08) * 16000)
        length = min(8000, round((phrase["end"] - phrase["start"] - 0.1) * 16000))
        assert length > 1000
        template = reference[start : start + length]
        offset = max(0, start - 3200)
        signal = actual[offset : start + length + 3200]
        correlation = correlate(signal, template, mode="valid", method="fft")
        peak = int(np.argmax(correlation))
        delay = offset + peak - start
        aligned = signal[peak : peak + length]
        normalized = float(
            np.dot(aligned, template)
            / (np.linalg.norm(aligned) * np.linalg.norm(template))
        )
        assert abs(delay) <= 800, (variant, index, delay)
        assert normalized > 0.97, (variant, normalized)
        checks.append(
            {"phrase": index, "offset_ms": delay / 16, "correlation": normalized}
        )
    loudness_process = subprocess.run(
        [
            str(FFMPEG),
            "-hide_banner",
            "-nostats",
            "-i",
            str(OUT / f"iloveyou-narrated-{variant}.mp4"),
            "-map",
            "0:a:0",
            "-af",
            "loudnorm=I=-16:TP=-1:LRA=11:print_format=json",
            "-f",
            "null",
            "NUL",
        ],
        check=True,
        timeout=90,
        capture_output=True,
        text=True,
    )
    loudness = json.loads(
        re.findall(r'\{[^{}]+"input_i"[^{}]+\}', loudness_process.stderr)[-1]
    )
    assert -17 <= float(loudness["input_i"]) <= -15, (variant, loudness)
    assert float(loudness["input_tp"]) <= -1, (variant, loudness)
    reports.append(
        {
            "variant": variant,
            "samples": len(actual),
            "checks": checks,
            "maximum_absolute_offset_ms": max(abs(c["offset_ms"]) for c in checks),
            "minimum_correlation": min(c["correlation"] for c in checks),
            "encoded_loudness_lufs": float(loudness["input_i"]),
            "encoded_true_peak_dbtp": float(loudness["input_tp"]),
        }
    )
(OUT / "audio-sync-results.json").write_text(
    json.dumps(
        {"status": "PASS", "human_listening": False, "results": reports}, indent=2
    )
)
print(
    json.dumps(
        {
            "status": "PASS",
            "variants": [
                {k: v for k, v in report.items() if k != "checks"} for report in reports
            ],
        }
    )
)
