"""Saad, 6 Dec 2026: nothing is ever saved in the team work folder (G:), in any mode."""
import json, os, subprocess, sys
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import write_guard  # noqa: E402
import run_edition  # noqa: E402

DAY = r"G:\.shortcut-targets-by-id\TEAM_DRIVE_FOLDER_ID\2026\03. Submission\12. Dec\20261206"


@pytest.mark.parametrize("p", [DAY + r"\ANB Daily Market Watch - EN.pptx", "g:/x.pdf", "//g/x", r"\\?\G:\x",
                               r"H:\.shortcut-targets-by-id\TEAM_DRIVE_FOLDER_ID\2026\a.docx"])
def test_team_folder_paths_are_forbidden(p):
    assert write_guard.is_forbidden(p)


@pytest.mark.parametrize("p", [r"H:\My Drive\Claude Outputs\DMW Tools\runs\2026-12-06\final\a.pptx",
                               r"C:\Users\Saad Rehman\Desktop\ANB Daily Market Watch - EN.pdf"])
def test_run_folder_and_desktop_are_allowed(p):
    assert not write_guard.is_forbidden(p)


def _child(code, tmp_path):
    env = run_edition.guard_env({"day_root": str(tmp_path / "team")})
    return subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=60)


@pytest.mark.parametrize("op", [
    "open(r'G:\\x.txt', 'w')",
    "open(T + '/a.txt', 'w')",
    "import shutil; shutil.copyfile(__file__ if False else S, T + '/b.txt')",
    "import os; os.makedirs(T + '/sub')",
    "import os; os.rename(S, T + '/c.txt')",
    "import os; os.remove(T + '/keep.txt')",
])
def test_stage_python_cannot_write_under_a_forbidden_root(tmp_path, op):
    team = tmp_path / "team"; team.mkdir(); (team / "keep.txt").write_text("team file")
    src = tmp_path / "src.txt"; src.write_text("x")
    code = f"T = {str(team)!r}; S = {str(src)!r}\ntry:\n {op}\n print('WROTE')\nexcept PermissionError as e:\n print('BLOCKED' if 'write_guard' in str(e) else e)"
    r = _child(code, tmp_path)
    assert r.stdout.strip() == "BLOCKED", r.stdout + r.stderr
    assert sorted(os.listdir(team)) == ["keep.txt"] and (team / "keep.txt").read_text() == "team file"


def test_stage_python_reads_the_team_folder_and_writes_the_run_folder(tmp_path):
    team = tmp_path / "team"; team.mkdir(); (team / "data.xlsx").write_text("inputs")
    run = tmp_path / "run"; run.mkdir()
    code = f"print(open({str(team / 'data.xlsx')!r}).read()); open({str(run / 'out.txt')!r}, 'w').write('ok')"
    r = _child(code, tmp_path)
    assert r.stdout.strip() == "inputs" and (run / "out.txt").read_text() == "ok"


def test_export_and_desktop_copy_refuse_the_team_folder(tmp_path):
    import export_measure, copy_to_desktop
    assert export_measure.main(["--folder", DAY]) == 4
    assert copy_to_desktop.main(["--folder", str(tmp_path), "--edition", "2026-12-06", "--desktop", DAY]) == 4


def test_runner_refuses_a_runs_root_in_the_team_folder(tmp_path):
    cfg = tmp_path / "c.json"
    cfg.write_text(json.dumps({"runs_root": DAY, "day_root": str(tmp_path)}))
    assert run_edition.main(["--edition", "2026-12-06", "--config", str(cfg), "--stub", "--clock", "08:55",
                             "--max-minutes", "0.01"]) == 2


def test_live_mode_writes_only_inside_the_run_folder(tmp_path):
    assert run_edition.out_dir(str(tmp_path), "live") == os.path.join(str(tmp_path), "final")
    assert run_edition.out_dir(str(tmp_path), "practice") == os.path.join(str(tmp_path), "practice")
    for f in ("_common.md", "S5.md", "S6.md"):
        assert "{OUT}" in open(os.path.join(REPO, "orchestrator", "prompts", f), encoding="utf-8").read()


def test_every_stage_gets_the_deny_rules_and_the_guard():
    deny = run_edition.disallowed_tools("python")
    for d in ("WebFetch(domain:reuters.com)", "WebFetch(domain:apnews.com)", "Edit(//g/**)",
              "PowerShell(Copy-Item *G:*)"):
        assert d in deny
    env = run_edition.guard_env({"day_root": DAY}, {})
    assert env["PYTHONPATH"].startswith(run_edition.GUARD_DIR) and DAY in env[write_guard.ENV]
