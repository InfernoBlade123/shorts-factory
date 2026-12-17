"""Optional: exact word times from faster-whisper (engine/scripts/align.py), used when it is installed.

The narration is built sentence by sentence, so the estimated times are already right at every sentence start;
whisper makes the words inside each sentence exact. If whisper is missing, fails, or disagrees badly with the
estimate, the estimate is kept."""
import json
import subprocess
import sys
from pathlib import Path

from .paths import ENGINE


def available() -> bool:
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        return False
    return True


def refine(wav: Path, script: str, estimate: dict, workdir: Path) -> tuple[dict, str]:
    """returns (words data, which source was used)"""
    if not available():
        return estimate, "estimate (faster-whisper not installed)"
    txt, out = workdir / "script.txt", workdir / "words_whisper.json"
    txt.write_text(script, encoding="utf-8")
    try:
        subprocess.run([sys.executable, str(ENGINE / "scripts" / "align.py"), str(wav), str(txt), str(out)],
                       check=True, timeout=1800)
        got = json.loads(out.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - any failure keeps the estimate
        return estimate, f"estimate (whisper failed: {exc})"
    a, b = estimate["words"], got["words"]
    if len(a) != len(b) or any(x["w"] != y["w"] for x, y in zip(a, b)):
        return estimate, "estimate (whisper word list differs)"
    drift = max(abs(x["t"] - y["t"]) for x, y in zip(a, b))
    if drift > 1.5:
        return estimate, f"estimate (whisper is {drift:.1f} s away somewhere)"
    for i in range(1, len(b)):  # times must keep increasing
        if b[i]["t"] <= b[i - 1]["t"]:
            b[i]["t"] = round(b[i - 1]["t"] + 0.02, 3)
    got["speech_end"] = max(got["speech_end"], b[-1]["end"])
    return got, "whisper"


def from_recording(wav: Path, script: str, workdir: Path) -> dict:
    """word times for a narration a person recorded (no Kokoro estimate to fall back on, so whisper is required)"""
    if not available():
        raise SystemExit("a recorded narration needs faster-whisper for word times: pip install faster-whisper")
    txt, out = workdir / "script.txt", workdir / "words_whisper.json"
    txt.write_text(script, encoding="utf-8")
    subprocess.run([sys.executable, str(ENGINE / "scripts" / "align.py"), str(wav), str(txt), str(out)],
                   check=True, timeout=3600)
    got = json.loads(out.read_text(encoding="utf-8"))
    b = got["words"]
    for i in range(1, len(b)):  # times must keep increasing
        if b[i]["t"] <= b[i - 1]["t"]:
            b[i]["t"] = round(b[i - 1]["t"] + 0.02, 3)
    got["speech_end"] = max(got.get("speech_end", 0), b[-1]["end"])
    return got
