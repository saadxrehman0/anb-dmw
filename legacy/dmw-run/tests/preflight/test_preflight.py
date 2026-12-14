"""The preflight fails loudly when a rule Saad gave is not in the code that runs (6 Dec 2026)."""
import json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import preflight  # noqa: E402


def test_the_repo_passes():
    res = preflight.run_checks({"day_root": r"G:\team"})
    assert res["contradictions"] == [], res["contradictions"]


def test_every_rule_has_a_check():
    trace = json.load(open(preflight.TRACE, encoding="utf-8"))
    assert len(trace["rules"]) >= 30
    for r in trace["rules"]:
        assert r["checks"] and r["said"] and r["before"] and r["enforced_by"], r["id"]


def _copy_repo(tmp_path):
    dst = tmp_path / "repo"
    for d in ("orchestrator", "scripts", "rules"):
        shutil.copytree(os.path.join(REPO, d), dst / d)
    return dst


def _with(monkeypatch, root):
    monkeypatch.setattr(preflight, "REPO", str(root))
    monkeypatch.setattr(preflight, "HERE", str(root / "scripts"))
    monkeypatch.setattr(preflight, "TRACE", str(root / "orchestrator" / "rule_trace.json"))


def test_the_6_dec_contradictions_are_caught(tmp_path, monkeypatch):
    root = _copy_repo(tmp_path)
    s1 = root / "orchestrator" / "prompts" / "S1.md"
    s1.write_text(s1.read_text(encoding="utf-8").replace("tasi_fetch.py", "data_file.py") +
                  "\n   TASI figures from the data file through the repo scripts.\n", encoding="utf-8")
    s5 = root / "orchestrator" / "prompts" / "S5.md"
    s5.write_text(s5.read_text(encoding="utf-8") + "\n7. Live: write finals to the day folder with the guard.\n",
                  encoding="utf-8")
    _with(monkeypatch, root)
    res = preflight.run_checks({"day_root": r"G:\team"})
    text = "\n".join(res["contradictions"])
    assert "R04" in text and "TASI figures from the data file" in text
    assert "S5.md" in text and "write into the day folder" in text
    assert res["hard"]


def test_a_fable_model_is_a_hard_failure():
    res = preflight.run_checks({"model": "claude-fable-5-2"})
    assert res["hard"] and any("R03" in c for c in res["contradictions"])


def test_a_runs_root_in_the_team_folder_is_a_hard_failure():
    res = preflight.run_checks({"runs_root": r"G:\.shortcut-targets-by-id\x\runs", "day_root": r"G:\team"})
    assert res["hard"]


def test_a_missing_gmail_tool_is_caught(tmp_path, monkeypatch):
    root = _copy_repo(tmp_path)
    p = root / "orchestrator" / "stages.json"
    p.write_text(p.read_text(encoding="utf-8").replace(', "mcp__claude_ai_Gmail"', ""), encoding="utf-8")
    _with(monkeypatch, root)
    stages = json.load(open(p, encoding="utf-8"))
    res = preflight.run_checks({}, stages=stages)
    assert any("mcp__claude_ai_Gmail" in c for c in res["contradictions"])
