#!/usr/bin/env python3
"""Start Chrome for the Reuters step and check that Claude in Chrome is connected and signed in
(gap found 8 Dec 2026: Reuters opens only in Saad's own Chrome through Claude in Chrome; scripted
browsers get a 401 bot check; Claude Code does not start Chrome by itself; the extension has been
coming up logged out each morning on the office PC).

  python chrome_start.py start [--wait 60]            start Chrome (normal profile) if it is not running
  python chrome_start.py check [--timeout 150]        ask a headless Claude session (--chrome, Opus
                                                      5.5, low effort) to list its Chrome tabs
  python chrome_start.py go [--out RUN/logs/chrome.json]   start, then check; the 9:05 call

Exit 0: Chrome is up and the extension answered (EXT_OK). Exit 3: Chrome is up but the extension
did not answer or is signed out: Saad must sign in (the run alerts him; Reuters stays TK until then).
Exit 1: Chrome could not be started. The JSON log records each step with its time, for the
"test chrome" check (how long the extension takes to reconnect after a cold start).

Chrome is started with Saad's normal profile (no --user-data-dir), never closed, and no tab is
touched: the check only lists tabs. Untested on the office PC until Saad's "test chrome".
"""
import argparse, json, os, shutil, subprocess, sys, time
from datetime import datetime

OPUS = "claude-opus-5-5"
PROMPT = ("Call the Claude in Chrome tool that lists the tabs you can use (tabs_context_mcp) exactly once. "
          "Do nothing else: open no page, click nothing. If it returns tab information, reply with the single "
          "word EXT_OK. If it fails, is not available, or says to sign in, reply EXT_FAIL followed by its message.")


def now():
    return datetime.now().strftime("%H:%M:%S")


def chrome_paths():
    if sys.platform == "darwin":
        return ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    if os.name == "nt":
        roots = [os.environ.get(k) for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
        return [os.path.join(r, "Google", "Chrome", "Application", "chrome.exe") for r in roots if r]
    return [p for p in (shutil.which("google-chrome"), shutil.which("chromium")) if p]


def running():
    try:
        if os.name == "nt":
            out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq chrome.exe", "/NH"], capture_output=True, text=True,
                                 timeout=20).stdout
            return "chrome.exe" in out.lower()
        name = "Google Chrome" if sys.platform == "darwin" else "chrome"
        return subprocess.run(["pgrep", "-x" if sys.platform == "darwin" else "-f", name], capture_output=True,
                              timeout=20).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def start(wait=60, log=None):
    log = log if log is not None else []
    if running():
        log.append({"t": now(), "step": "start", "ok": True, "note": "Chrome already running; nothing started"})
        return True
    exe = next((p for p in chrome_paths() if p and os.path.exists(p)), None)
    if exe is None:
        log.append({"t": now(), "step": "start", "ok": False, "note": "chrome executable not found"})
        return False
    flags = 0
    if os.name == "nt":
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    if sys.platform == "darwin":
        subprocess.Popen(["open", "-a", "Google Chrome"])
    else:
        subprocess.Popen([exe], creationflags=flags, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0 = time.time()
    while time.time() - t0 < wait:
        if running():
            log.append({"t": now(), "step": "start", "ok": True, "note": f"Chrome started ({exe})",
                        "seconds": round(time.time() - t0, 1)})
            return True
        time.sleep(2)
    log.append({"t": now(), "step": "start", "ok": False, "note": f"Chrome not running {wait} s after start"})
    return False


def parse_reply(stdout):
    """EXT_OK / EXT_FAIL from `claude -p --output-format json` (or plain text) output."""
    text = stdout or ""
    try:
        text = json.loads(stdout).get("result", "") or text
    except (ValueError, AttributeError):
        pass
    if "EXT_OK" in text and "EXT_FAIL" not in text:
        return True, "EXT_OK"
    i = text.find("EXT_FAIL")
    return False, (text[i:i + 300] if i >= 0 else text.strip()[:300] or "no reply")


def check(claude="claude", timeout=150, log=None, tries=3, gap=20):
    """A headless session with --chrome lists tabs. The extension can take a while to connect after a
    cold start, so it tries up to `tries` times, `gap` seconds apart."""
    log = log if log is not None else []
    exe = shutil.which(claude) or claude
    argv = [exe, "-p", "--output-format", "json", "--chrome", "--model", OPUS, "--effort", "low",
            "--permission-mode", "dontAsk", "--allowedTools", "mcp__claude-in-chrome__tabs_context_mcp", PROMPT]
    why = ""
    for n in range(1, tries + 1):
        t0 = time.time()
        try:
            p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
            ok, why = parse_reply(p.stdout)
        except subprocess.TimeoutExpired:
            ok, why = False, f"no answer in {timeout} s"
        except OSError as e:
            ok, why = False, f"claude not started: {e}"
        log.append({"t": now(), "step": f"check {n}", "ok": ok, "note": why, "seconds": round(time.time() - t0, 1)})
        if ok:
            return True
        if n < tries:
            time.sleep(gap)
    return False


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["start", "check", "go"])
    ap.add_argument("--wait", type=int, default=60)
    ap.add_argument("--timeout", type=int, default=150)
    ap.add_argument("--tries", type=int, default=3)
    ap.add_argument("--claude", default="claude")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    log = []
    rc = 0
    if a.cmd in ("start", "go") and not start(a.wait, log):
        rc = 1
    if rc == 0 and a.cmd in ("check", "go") and not check(a.claude, a.timeout, log, a.tries):
        rc = 3
    res = {"ok": rc == 0, "exit": rc, "log": log,
           "next": {0: "Reuters step can use Claude in Chrome",
                    1: "Chrome did not start: alert Saad; Reuters lede TK",
                    3: "Extension not connected or signed out: alert Saad to sign in; Reuters lede TK until then"}[rc]}
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        json.dump(res, open(a.out, "w", encoding="utf-8"), indent=1)
    print(json.dumps(res))
    return rc


if __name__ == "__main__":
    sys.exit(main())
