"""The few things that differ between a Mac and a Windows laptop, in one place, so every other script is the same
on both (Saad, 14 Dec 2026: the run must work on any team MacBook or Windows laptop).
  PY                 the Python that is running now; every child script is started with it (never `python3` by name)
  env()              environment for child processes: UTF-8 text on Windows too
  utf8_console()     make print() safe for Arabic on a Windows console
  notify(text)       a desktop notification; never raises
  keep_awake()       stop the laptop sleeping while this process runs
  pid_alive(pid)     is that process still running
  detached()         Popen arguments for a child that must outlive its parent
  kill_tree(proc)    stop a process and everything it started
  desktop()          the user's real Desktop folder (OneDrive can move it on Windows)
  claude_cmd()       how to start Claude Code, and whether the prompt must go on stdin
  browser_label()    the name Claude in Chrome shows for this machine's browser
  slash(path)        a path with forward slashes, safe to paste into a prompt or a bash command
  pkt_to_local(h, m) a PKT clock time as this laptop's clock shows it (for the schedule installers)"""
import datetime as dt, json, os, platform, shutil, subprocess, sys

PY = sys.executable
IS_WIN = platform.system() == 'Windows'
IS_MAC = platform.system() == 'Darwin'
OS_NAME = 'Windows' if IS_WIN else 'macOS' if IS_MAC else platform.system()
PKT = dt.timezone(dt.timedelta(hours=5))


def env(**extra):
    # git must never stop to ask for a password: nobody is at the keyboard
    return dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8', GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='never', **extra)


def utf8_console():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding='utf-8', errors='replace')
        except Exception:  # noqa: BLE001  (not a text stream, or already closed)
            pass


def notify(text, title='DMW run'):
    text = str(text)[:180]
    if os.environ.get('DMW_NO_NOTIFY'):                            # tests
        return
    try:
        if IS_MAC and shutil.which('osascript'):
            subprocess.run(['osascript', '-e', 'on run argv', '-e', 'display notification (item 1 of argv) with title (item 2 of argv)',
                            '-e', 'end run', text, title], check=False, capture_output=True, timeout=20)   # text passed as data
        elif IS_WIN and shutil.which('powershell'):
            ps = ("Add-Type -AssemblyName System.Windows.Forms; $n = New-Object System.Windows.Forms.NotifyIcon; "
                  "$n.Icon = [System.Drawing.SystemIcons]::Information; $n.Visible = $true; "
                  "$n.ShowBalloonTip(10000, $env:DMW_NOTE_TITLE, $env:DMW_NOTE_TEXT, 'Info'); Start-Sleep -Seconds 6; $n.Dispose()")
            subprocess.Popen(['powershell', '-NoProfile', '-WindowStyle', 'Hidden', '-Command', ps],     # text passed in the environment
                             env=dict(os.environ, DMW_NOTE_TITLE=title, DMW_NOTE_TEXT=text),
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **detached())
    except Exception:  # noqa: BLE001  (a notification must never stop the run)
        pass


def keep_awake():
    try:
        if IS_MAC and shutil.which('caffeinate'):
            subprocess.Popen(['caffeinate', '-dimsu', '-w', str(os.getpid())], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif IS_WIN:
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
    except Exception:  # noqa: BLE001
        pass


def pid_alive(pid):
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return False
    if pid <= 0:
        return False
    if IS_WIN:
        import ctypes
        from ctypes import wintypes
        k = ctypes.windll.kernel32
        k.OpenProcess.restype = wintypes.HANDLE
        k.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        k.GetExitCodeProcess.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
        k.CloseHandle.argtypes = (wintypes.HANDLE,)
        h = k.OpenProcess(0x1000, False, pid)                      # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = wintypes.DWORD()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code)); k.CloseHandle(h)
        return bool(ok) and code.value == 259                      # STILL_ACTIVE
    try:
        os.kill(pid, 0)
        return True
    except PermissionError:
        return True
    except OSError:
        return False


def detached():
    if IS_WIN:
        return {'creationflags': 0x08000000 | 0x00000200}          # CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP
    return {'start_new_session': True}


def kill_tree(proc):
    try:
        if IS_WIN:
            subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'], capture_output=True, check=False, timeout=30)
        else:
            proc.kill()
    except Exception:  # noqa: BLE001
        try:
            proc.kill()
        except Exception:  # noqa: BLE001
            pass


def desktop():
    """The Desktop folder. DMW_HOME (tests) puts it under that folder on every OS."""
    if os.environ.get('DMW_HOME'):
        return os.path.join(os.environ['DMW_HOME'], 'Desktop')
    if IS_WIN:
        try:
            import ctypes, uuid
            fid = uuid.UUID('{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}').bytes_le      # FOLDERID_Desktop
            p = ctypes.c_wchar_p()
            if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.c_char_p(fid), 0, None, ctypes.byref(p)) == 0 and p.value:
                path = p.value
                ctypes.windll.ole32.CoTaskMemFree.argtypes = (ctypes.c_void_p,); ctypes.windll.ole32.CoTaskMemFree(p)
                if os.path.isdir(path):
                    return path
        except Exception:  # noqa: BLE001
            pass
        for d in (os.environ.get('OneDriveCommercial'), os.environ.get('OneDrive')):
            if d and os.path.isdir(os.path.join(d, 'Desktop')):
                return os.path.join(d, 'Desktop')
    return os.path.join(os.path.expanduser('~'), 'Desktop')


def claude_cmd():
    """(command list, prompt on stdin?). DMW_CLAUDE (a JSON list) replaces the command (tests). A .cmd or .bat launcher on Windows
    goes through cmd.exe, which cannot carry a long prompt with quotes and new lines, so the prompt goes on stdin."""
    o = os.environ.get('DMW_CLAUDE')
    if o:
        return json.loads(o), bool(os.environ.get('DMW_CLAUDE_STDIN'))          # a JSON list, e.g. ["python", "fake_claude.py"]
    exe = shutil.which('claude')
    if not exe:
        return None, False
    return [exe], IS_WIN and not exe.lower().endswith('.exe')


def host():
    """A name for this machine that does not change with the network (a Mac's node name does)."""
    name = ''
    if IS_MAC:
        try:
            name = subprocess.run(['scutil', '--get', 'LocalHostName'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=10).stdout.strip()
        except Exception:  # noqa: BLE001
            pass
    return name or platform.node() or 'unknown'


def browser_label():
    return f'Browser 1 ({OS_NAME})'


def slash(path):
    return str(path).replace('\\', '/')


def pkt_to_local(hour, minute, day=None):
    """A PKT clock time on this laptop's clock: (hour, minute, days shifted). The run's clock is PKT on every machine."""
    d = day or dt.datetime.now(PKT).date()
    t = dt.datetime(d.year, d.month, d.day, hour, minute, tzinfo=PKT).astimezone()
    return t.hour, t.minute, (t.date() - d).days   # days: -1 when PKT's morning is the evening before here


if __name__ == '__main__':                                          # python dmw/lib/machine.py local 7 15  -> "07:15 0"
    if len(sys.argv) == 4 and sys.argv[1] == 'local':
        h, m, sh = pkt_to_local(int(sys.argv[2]), int(sys.argv[3])); print(f'{h:02d}:{m:02d} {sh}')
    else:
        print(f'{OS_NAME}; python {PY}; desktop {desktop()}; claude {claude_cmd()}')
