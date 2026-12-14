# Loaded by every Python process a DMW stage starts (run_edition.py puts this folder on
# PYTHONPATH). Installs write_guard's audit hook: no write under the team work folder (G:),
# Saad's rule of 6 Dec 2026. Never fails the process if the guard module is missing; the
# runner's preflight checks that it loads.
import os, sys
_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_here))
try:
    import write_guard
    write_guard.install()
    os.environ["DMW_WRITE_GUARD"] = "on"
except Exception as e:  # pragma: no cover
    sys.stderr.write(f"write_guard not installed: {e}\n")
finally:
    sys.path.pop(0)
