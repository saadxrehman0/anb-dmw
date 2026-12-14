"""Chrome start for the Reuters step, and the R2 model/effort pins (8 Dec 2026)."""
import json, sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import chrome_start as CS  # noqa: E402
import run_edition as RE  # noqa: E402


def test_parse_reply():
    assert CS.parse_reply(json.dumps({"result": "EXT_OK"})) == (True, "EXT_OK")
    ok, why = CS.parse_reply(json.dumps({"result": "EXT_FAIL please sign in to Claude"}))
    assert not ok and "sign in" in why
    assert CS.parse_reply("")[0] is False


def test_start_does_nothing_when_running(monkeypatch):
    monkeypatch.setattr(CS, "running", lambda: True)
    monkeypatch.setattr(CS.subprocess, "Popen", lambda *a, **k: pytest.fail("must not start a second Chrome"))
    log = []
    assert CS.start(1, log) and "already running" in log[0]["note"]


def test_start_reports_missing_chrome(monkeypatch):
    monkeypatch.setattr(CS, "running", lambda: False)
    monkeypatch.setattr(CS, "chrome_paths", lambda: ["/nope/chrome"])
    log = []
    assert not CS.start(1, log) and "not found" in log[0]["note"]


def test_check_retries_then_exit_3(monkeypatch, tmp_path):
    calls = []

    class P:
        stdout = json.dumps({"result": "EXT_FAIL not connected"})
    monkeypatch.setattr(CS.subprocess, "run", lambda argv, **k: (calls.append(argv), P())[1])
    monkeypatch.setattr(CS.time, "sleep", lambda s: None)
    monkeypatch.setattr(CS, "running", lambda: True)
    rc = CS.main(["go", "--tries", "2", "--out", str(tmp_path / "c.json")])
    assert rc == 3 and len(calls) == 2
    argv = calls[0]
    assert "--chrome" in argv and argv[argv.index("--model") + 1] == "claude-opus-5-5"
    assert argv[argv.index("--effort") + 1] == "low"
    assert json.load(open(tmp_path / "c.json"))["next"].startswith("Extension not connected")


def _ctx(tmp_path):
    return {"RUN": str(tmp_path), "DAY": str(tmp_path / "nope"), "REPO": str(REPO), "STAGE": "S1"}


def test_every_stage_gets_opus_low_and_s1_gets_chrome(tmp_path):
    spec = json.load(open(REPO / "orchestrator" / "stages.json", encoding="utf-8"))
    cfg = dict(RE.DEFAULTS, claude="claude")
    for st in spec["stages"]:
        ctx = dict(RE.DEFAULTS, **_ctx(tmp_path), EDITION="2026-12-08", EDITION_COMPACT="20261208", MODE="practice",
                   OUT=str(tmp_path), ROUND=0, PY="python", RESULT="r.json", REPLAY="no", SRC_DAY="", PREV_EDITION="2026-12-07",
                   NEXT_EDITION="2026-12-09", STORE=str(tmp_path / "_store"), BLOOMBERG="")
        argv, _ = RE.command(st, ctx, cfg, False)
        assert argv[argv.index("--model") + 1] == "claude-opus-5-5"
        assert argv[argv.index("--effort") + 1] == "low"
        assert ("--chrome" in argv) == (st["id"] == "S1")


def test_effort_medium_only_with_approval():
    assert RE.effort_for({"id": "S3"}, {"effort": "low"}) == "low"
    assert RE.effort_for({"id": "S3"}, {"effort": "low", "effort_approved": {"S3": "medium"}}) == "medium"
    with pytest.raises(SystemExit):
        RE.effort_for({"id": "S3"}, {"effort": "high"})


def test_no_stage_prompt_opens_team_files():
    pdir = REPO / "orchestrator" / "prompts"
    for f in ("S2.md", "S6.md"):
        t = (pdir / f).read_text(encoding="utf-8")
        assert "--prev-cal" not in t and "find_inputs.py" not in t
    s2 = (pdir / "S2.md").read_text(encoding="utf-8")
    assert "--rundata" in s2 and "--cal-store" in s2
    stages = json.load(open(REPO / "orchestrator" / "stages.json", encoding="utf-8"))["stages"]
    s2s = next(s for s in stages if s["id"] == "S2")
    assert "ready" not in s2s
