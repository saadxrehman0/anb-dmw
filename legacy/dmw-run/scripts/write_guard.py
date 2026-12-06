#!/usr/bin/env python3
"""Hard guard: nothing the run makes is ever written under the team's work folder (Saad, 6 Dec 2026:
"nothing is ever saved in the team work folder (G: day folders) in any mode", until he says
otherwise). Reading the day folder's inputs is fine.

Three layers use this module:
1. run_edition.py refuses to start if any output root (runs_root, the Desktop) is forbidden, and
   gives every stage session deny rules for Write/Edit on the forbidden roots.
2. Every Python process a stage starts imports scripts/guard/sitecustomize.py (the runner puts
   scripts/guard on PYTHONPATH), which installs an audit hook: an open() for writing, a copy,
   move, rename, mkdir or delete under a forbidden root raises PermissionError.
3. Scripts whose writes happen outside Python (PowerPoint COM PDF export) call assert_writable()
   on their output folder first.

Forbidden roots: every path on drive G: (the work drive; Saad's file rule keeps Claude's files
off it) plus the configured day_root, plus anything in env DMW_FORBIDDEN_ROOTS (os.pathsep or
"|" separated).

  python write_guard.py --check PATH [PATH ...]   exit 1 if any path is forbidden
"""
import os, re, sys

ENV = "DMW_FORBIDDEN_ROOTS"
ALWAYS = ["G:\\"]          # the work drive, any folder on it
_installed = False


def _norm(p):
    """Compare Windows paths on any OS: backslashes, case-folded, no trailing slash, and the
    shortcut-target form of the team share treated the same as the plain one."""
    p = str(p).strip().strip('"').replace("/", "\\")
    if re.match(r"^\\\\\?\\", p):          # \\?\G:\...
        p = p[4:]
    m = re.match(r"^\\{1,2}([a-zA-Z])(\\|$)", p)   # /g/... or //g/... (POSIX-style forms)
    if m:
        p = m.group(1) + ":" + p[m.end(1):]
    p = re.sub(r"\\+", r"\\", p)
    return p.rstrip("\\").casefold()


def roots(extra=None):
    out = list(ALWAYS)
    env = os.environ.get(ENV, "")
    out += [r for r in re.split(r"[|" + re.escape(os.pathsep) + r"]", env) if r.strip()] if env else []
    out += [r for r in (extra or []) if r]
    seen, res = set(), []
    for r in out:
        n = _norm(r)
        if n and n not in seen:
            seen.add(n)
            res.append(n)
    return res


TEAM_SHARE_ID = ".shortcut-targets-by-id\\18rkhxdxgfrnp_kbzgyfhbwcjvh4-xopc"   # the team folder, on any drive letter


def is_forbidden(path, extra=None):
    if path is None or isinstance(path, int):
        return False
    try:
        path = os.fsdecode(path)
    except TypeError:
        return False
    if os.name == "nt" and path and not re.match(r"^([a-zA-Z]:|\\\\)", path):
        path = os.path.abspath(path)        # a relative path written from a cwd on G:
    n = _norm(path)
    if not n:
        return False
    if TEAM_SHARE_ID in n:
        return True
    for r in roots(extra):
        if n == r or n.startswith(r + "\\"):
            return True
        if re.fullmatch(r"[a-z]:", r) and n.startswith(r):   # drive-relative "G:foo"
            return True
    return False


class ForbiddenWrite(PermissionError):
    pass


def assert_writable(path, extra=None):
    if is_forbidden(path, extra):
        raise ForbiddenWrite(
            f"BLOCKED by write_guard: {path} is under the team work folder (G:). Saad's rule "
            f"(6 Dec 2026): nothing is saved there in any mode. Write to the run folder instead.")
    return path


_WRITE_EVENTS = {"shutil.copyfile": (1,), "shutil.copytree": (1,), "shutil.move": (1,),
                 "shutil.rmtree": (0,), "os.rename": (0, 1), "os.replace": (0, 1),
                 "os.remove": (0,), "os.unlink": (0,), "os.rmdir": (0,), "os.mkdir": (0,),
                 "os.truncate": (0,), "os.symlink": (1,), "os.link": (1,), "os.utime": (0,),
                 "os.chmod": (0,)}


def _hook(event, args):
    if event == "open":
        path, mode = args[0], args[1]
        flags = args[2] if len(args) > 2 else 0
        writing = (isinstance(mode, str) and any(c in mode for c in "wax+")) or \
            (mode is None and isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
        if writing:
            assert_writable(path)
    elif event in _WRITE_EVENTS:
        for i in _WRITE_EVENTS[event]:
            if i < len(args):
                assert_writable(args[i])


def install():
    """Install the audit hook once per process (it cannot be removed)."""
    global _installed
    if not _installed:
        sys.addaudithook(_hook)
        _installed = True


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", nargs="+", required=True)
    ap.add_argument("--root", action="append", default=[], help="extra forbidden root (e.g. day_root)")
    a = ap.parse_args(argv)
    bad = [p for p in a.check if is_forbidden(p, a.root)]
    for p in bad:
        print(f"FORBIDDEN {p}")
    if not bad:
        print("OK no path under a forbidden root")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
