#!/usr/bin/env python3
"""Preflight: every rule Saad has given must be enforced by the code that runs (6 Dec 2026).

The same mistakes kept coming back because a decision went into rules/ or project memory but not
into the prompts and scripts the run executes (6 Dec: global-tasi.md said TASI comes from
saudiexchange.sa while S1 said "from the data file"; live mode wrote into the team folder after
Saad banned it). orchestrator/rule_trace.json lists each rule with the exact lines that enforce
it; this script checks them, plus:
  - config: the model is claude-opus-5-5 (never Fable); the runs folder is not in the team folder
  - the write guard really blocks a write under G: in a child Python started the way stages are
  - no prompt tells a stage to write into {DAY}
  - every scripts/*.py a prompt names exists
Run by run_edition.py before any stage starts (a failed 'hard' rule stops the run) and by S0.

  python preflight.py [--run RUN] [--config orchestrator/config.local.json] [--json out.json]
Exit 0 clean, 1 with CONTRADICTION lines.
"""
import argparse, glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TRACE = os.path.join(REPO, "orchestrator", "rule_trace.json")
OPUS = "claude-opus-5-5"

# A prompt line that sends output into the day folder
DAY_WRITE = [re.compile(p, re.I) for p in (
    r"--(out|outdir|folder|json|md|batch|rows|email)\s+\"?\{DAY\}",
    r"(write|save|copy|move)\w*\b[^.\n]{0,60}\b(to|into|in)\s+(the\s+)?(\{DAY\}|day folder)",
    r"(finals?|outputs?)\s+(go|goes)\s+(to|into)\s+the\s+day folder",
)]
NEGATION = re.compile(r"\b(never|not|nothing|no)\b", re.I)


def _read(p):
    try:
        return open(os.path.join(REPO, p), encoding="utf-8").read()
    except FileNotFoundError:
        return None


def trace_checks(trace, stages):
    out = []
    for r in trace["rules"]:
        for c in r["checks"]:
            if "stage_tool" in c:
                sid, tool = c["stage_tool"]
                st = next((s for s in stages["stages"] if s["id"] == sid), None)
                ok = bool(st) and tool in st.get("tools", [])
                what = f"stage {sid} lacks tool {tool}"
            else:
                text = _read(c["file"])
                if text is None:
                    ok, what = False, f"{c['file']} is missing"
                elif "has" in c:
                    ok, what = bool(re.search(c["has"], text)), f"{c['file']} lacks /{c['has']}/"
                else:
                    m = re.search(c["not"], text)
                    ok = not m
                    what = f"{c['file']} still says '{m.group(0)}'" if m else ""
            out.append({"rule": r["id"], "ok": ok, "hard": r.get("hard", False),
                        "text": "" if ok else f"{r['id']} ({r['rule']}): {what}"})
    return out


def prompt_lint():
    out = []
    for p in sorted(glob.glob(os.path.join(REPO, "orchestrator", "prompts", "*.md"))):
        name = os.path.relpath(p, REPO).replace("\\", "/")
        for i, line in enumerate(open(p, encoding="utf-8").read().splitlines(), 1):
            for rx in DAY_WRITE:
                m = rx.search(line)
                if m and not NEGATION.search(line[:m.end()]):
                    out.append({"rule": "R01", "ok": False, "hard": True,
                                "text": f"R01: {name}:{i} tells a stage to write into the day folder: {line.strip()[:120]}"})
            for s in re.findall(r"\{REPO\}/scripts/([\w.]+\.py)", line):
                if not os.path.isfile(os.path.join(HERE, s)):
                    out.append({"rule": "-", "ok": False, "hard": False,
                                "text": f"{name}:{i} names scripts/{s}, which does not exist"})
    return out


def config_checks(cfg, run):
    sys.path.insert(0, HERE)
    import write_guard
    out = []
    model = str(cfg.get("model") or OPUS)
    out.append({"rule": "R03", "ok": model == OPUS and "fable" not in model.lower(), "hard": True,
                "text": f"R03: config model is {model}, not {OPUS} (Saad, 2 Dec 2026: no Fable at all)"})
    day_root = cfg.get("day_root")
    roots = [day_root] if day_root else []
    for k in ("runs_root",):
        v = cfg.get(k)
        bad = bool(v) and write_guard.is_forbidden(v, roots)
        out.append({"rule": "R01", "ok": not bad, "hard": True,
                    "text": f"R01: config {k} {v} is in the team work folder"})
    if run:
        out.append({"rule": "R01", "ok": not write_guard.is_forbidden(run, roots), "hard": True,
                    "text": f"R01: run folder {run} is in the team work folder"})
    if day_root:
        out.append({"rule": "R01", "ok": write_guard.is_forbidden(os.path.join(day_root, "x.pptx"), roots),
                    "hard": True, "text": f"R01: the write guard does not cover day_root {day_root}"})
    return out


def guard_probe(cfg):
    """Start a child Python the way the runner starts stages and try to open a file for writing
    under G:. The audit hook must refuse it before anything touches the disk."""
    env = dict(os.environ)
    env["PYTHONPATH"] = os.path.join(HERE, "guard") + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env["DMW_FORBIDDEN_ROOTS"] = cfg.get("day_root") or ""
    code = ("import sys\ntry:\n open(r'G:\\\\__dmw_guard_probe__.txt','w')\nexcept PermissionError as e:\n"
            " print('BLOCKED' if 'write_guard' in str(e) else 'OTHER'); sys.exit(0)\nexcept OSError:\n"
            " print('NOT BLOCKED'); sys.exit(0)\nprint('NOT BLOCKED')")
    try:
        r = subprocess.run([cfg.get("python") or sys.executable, "-c", code], env=env, capture_output=True,
                           text=True, timeout=60)
        ok = r.stdout.strip() == "BLOCKED"
        why = r.stdout.strip() or r.stderr.strip()[:200]
    except Exception as e:  # pragma: no cover
        ok, why = False, str(e)
    return [{"rule": "R01", "ok": ok, "hard": True,
             "text": f"R01: the write guard did not block a write under G: in a stage-like Python ({why})"}]


def run_checks(cfg=None, run=None, stages=None):
    cfg = cfg or {}
    stages = stages or json.load(open(os.path.join(REPO, "orchestrator", "stages.json"), encoding="utf-8"))
    trace = json.load(open(TRACE, encoding="utf-8"))
    checks = trace_checks(trace, stages) + prompt_lint() + config_checks(cfg, run) + guard_probe(cfg)
    bad = [c for c in checks if not c["ok"]]
    return {"rules": len(trace["rules"]), "checks": len(checks),
            "contradictions": [c["text"] for c in bad], "hard": any(c["hard"] for c in bad)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run")
    ap.add_argument("--config", default=os.path.join(REPO, "orchestrator", "config.local.json"))
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    cfg = {}
    if a.config and os.path.exists(a.config):
        cfg = json.load(open(a.config, encoding="utf-8-sig"))
    res = run_checks(cfg, a.run)
    if a.json:
        json.dump(res, open(a.json, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for c in res["contradictions"]:
        print(f"CONTRADICTION {c}")
    print(f"{'FAIL' if res['contradictions'] else 'OK'}: {res['rules']} rules, {res['checks']} checks"
          f"{', HARD rule broken' if res['hard'] else ''}")
    return 1 if res["contradictions"] else 0


if __name__ == "__main__":
    sys.exit(main())
