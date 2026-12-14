"""Put the DMW jobs on this machine's own scheduler, the same command on a Mac (launchd) and on Windows (Task Scheduler).
  python3 dmw/ops/schedule.py install run     the day's run at 7:15 PKT Sunday to Thursday, plus the 5-minute watchdog
  python3 dmw/ops/schedule.py install pull    second machine only: copy the finals to this Desktop at 10:15 PKT
  python3 dmw/ops/schedule.py status          what is installed, and whether its start time still equals the PKT time
  python3 dmw/ops/schedule.py remove          take every DMW job off this machine
Only ONE machine may have "run" installed: two would both push the day's decks and data (TREE A2b).
The clock is PKT on every machine (TREE A1): the start time is converted to this laptop's own clock when installed.
After a time-zone or daylight-saving change, run install again (status and preflight tell you).
Uses the folder this file is in as the repo and the Python that runs this command for the jobs.
Mac: the laptop must be awake at the start time: the installer prints one sudo line (pmset) that wakes it.
Windows: the task wakes the laptop; it runs only while you are signed in (PowerPoint and Chrome need your session)."""
import json, os, subprocess, sys, time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dmw', 'lib'))
import machine                                                    # noqa: E402

machine.utf8_console()
START = os.path.join(REPO, 'dmw', 'ops', 'start.py')
JOBS = {'run': (7, 15), 'pull': (10, 15)}                         # PKT
NAMES = {'run': 'DMW run', 'watchdog': 'DMW watchdog', 'pull': 'DMW pull finals'}
LABEL = lambda job: f'com.anbcapital.dmw-{job}'
STATE = os.path.join(os.path.expanduser('~'), 'dmw-work', 'schedule.json')
DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']


def local(job):
    """(hour, minute, weekday numbers 0=Sunday) on this laptop's clock for the job's PKT time, Sunday to Thursday."""
    h, m, shift = machine.pkt_to_local(*JOBS[job])
    return h, m, [(d + shift) % 7 for d in range(5)]


def sh(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.returncode, (r.stdout + r.stderr).strip()


def plist(job, when):
    env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': os.path.expanduser('~'), 'PYTHONUTF8': '1'}
    x = lambda s: s.replace('&', '&amp;').replace('<', '&lt;')
    cal = ''
    if job == 'watchdog':
        cal = '  <key>StartInterval</key><integer>300</integer>\n'
    else:
        h, m, days = when
        cal = '  <key>StartCalendarInterval</key>\n  <array>\n' + ''.join(
            f'    <dict><key>Weekday</key><integer>{d}</integer><key>Hour</key><integer>{h}</integer><key>Minute</key><integer>{m}</integer></dict>\n'
            for d in days) + '  </array>\n'
    log = os.path.join(os.path.expanduser('~'), 'dmw-work', f'launchd-{job}.log')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
            f'<!-- {NAMES[job]} (TREE A2b). Written by dmw/ops/schedule.py; do not edit, run the installer again. -->\n<plist version="1.0">\n<dict>\n'
            f'  <key>Label</key><string>{LABEL(job)}</string>\n  <key>ProgramArguments</key>\n  <array>\n'
            + ''.join(f'    <string>{x(s)}</string>\n' for s in (machine.PY, START, job)) + '  </array>\n'
            f'  <key>WorkingDirectory</key><string>{x(REPO)}</string>\n  <key>EnvironmentVariables</key>\n  <dict>\n'
            + ''.join(f'    <key>{k}</key><string>{x(v)}</string>\n' for k, v in env.items()) + '  </dict>\n' + cal
            + f'  <key>StandardOutPath</key><string>{x(log)}</string>\n  <key>StandardErrorPath</key><string>{x(log)}</string>\n</dict>\n</plist>\n')


def mac_path(job):
    return os.path.expanduser(f'~/Library/LaunchAgents/{LABEL(job)}.plist')


def install_mac(job, when):
    p = mac_path(job); os.makedirs(os.path.dirname(p), exist_ok=True)
    uid = str(os.getuid())
    sh('launchctl', 'bootout', f'gui/{uid}', p)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(plist(job, when))
    for _ in range(20):                                           # bootout returns before the old job is really gone
        if sh('launchctl', 'print', f'gui/{uid}/{LABEL(job)}')[0] != 0:
            break
        time.sleep(0.5)
    for _ in range(3):
        rc, out = sh('launchctl', 'bootstrap', f'gui/{uid}', p)
        if rc == 0:
            break
        time.sleep(2)
    return rc == 0, out


def install_win(job, when):
    pyw = os.path.join(os.path.dirname(machine.PY), 'pythonw.exe')
    exe = pyw if os.path.exists(pyw) else machine.PY              # pythonw: no console window every 5 minutes
    q = lambda s: "'" + str(s).replace("'", "''") + "'"
    if job == 'watchdog':
        trig = "New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 5)"
    else:
        h, m, days = when
        trig = f"New-ScheduledTaskTrigger -Weekly -DaysOfWeek {','.join(DAYS[d] for d in days)} -At {q(f'{h:02d}:{m:02d}')}"
    ps = (f"$a = New-ScheduledTaskAction -Execute {q(exe)} -Argument {q(chr(34) + START + chr(34) + ' ' + job)} -WorkingDirectory {q(REPO)}; "
          f"$t = {trig}; "
          "$s = New-ScheduledTaskSettingsSet " + ("" if job == "watchdog" else "-WakeToRun ") + "-StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries "
          "-MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 6); "
          f"Register-ScheduledTask -TaskName {q(NAMES[job])} -Action $a -Trigger $t -Settings $s -Force | Out-Null")
    rc, out = sh('powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', ps)
    return rc == 0, out


def installed(job):
    if machine.IS_MAC:
        return os.path.exists(mac_path(job))
    if machine.IS_WIN:
        return sh('schtasks', '/Query', '/TN', NAMES[job])[0] == 0
    return False


def remove(job):
    if machine.IS_MAC and os.path.exists(mac_path(job)):
        sh('launchctl', 'bootout', f'gui/{os.getuid()}', mac_path(job)); os.remove(mac_path(job)); return True
    if machine.IS_WIN and installed(job):
        return sh('schtasks', '/Delete', '/TN', NAMES[job], '/F')[0] == 0
    return False


def state():
    try:
        return json.load(open(STATE, encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def status():
    """List of (job, installed, start time still right, text). Used by preflight.py."""
    st, out = state(), []
    for job in ('run', 'watchdog', 'pull'):
        on = installed(job)
        if job == 'watchdog' or not on:
            out.append((job, on, True, 'installed' if on else 'not installed')); continue
        h, m, days = local(job)
        want = {'hour': h, 'minute': m, 'days': days}
        ok = st.get(job) == want
        out.append((job, on, ok, f'installed, starts {h:02d}:{m:02d} on this laptop\'s clock = {JOBS[job][0]}:{JOBS[job][1]:02d} PKT' if ok else
                    f'installed with a start time that is no longer {JOBS[job][0]}:{JOBS[job][1]:02d} PKT (time zone changed?): run "schedule.py install {job}" again'))
    return out


def main():
    cmd = sys.argv[1:] or ['']
    if not (machine.IS_MAC or machine.IS_WIN):
        sys.exit(f'schedule.py installs jobs on macOS or Windows only (this is {machine.OS_NAME})')
    if cmd[0] == 'install' and len(cmd) == 2 and cmd[1] in JOBS:
        st = state(); os.makedirs(os.path.dirname(STATE), exist_ok=True)
        for job in ([cmd[1], 'watchdog'] if cmd[1] == 'run' else [cmd[1]]):
            when = None if job == 'watchdog' else local(job)
            ok, out = (install_mac if machine.IS_MAC else install_win)(job, when)
            if not ok:
                sys.exit(f'FAIL {NAMES[job]} not installed: {out[-400:]}')
            if when:
                st[job] = {'hour': when[0], 'minute': when[1], 'days': when[2]}
                print(f'{NAMES[job]} installed: {when[0]:02d}:{when[1]:02d} on this laptop\'s clock ({JOBS[job][0]}:{JOBS[job][1]:02d} PKT), '
                      + ', '.join(DAYS[d] for d in when[2]))
            else:
                print(f'{NAMES[job]} installed: every 5 minutes')
        json.dump(st, open(STATE, 'w', encoding='utf-8'))
        if machine.IS_MAC and cmd[1] == 'run':
            h, m, days = local('run'); t = h * 60 + m - 15; wd = days if t >= 0 else [(d - 1) % 7 for d in days]
            print('The Mac must be awake at the start time. Run this once (asks for your Mac password):')
            print(f'  sudo pmset repeat wakeorpoweron {"".join("UMTWRFS"[d] for d in sorted(wd))} {(t % 1440) // 60:02d}:{(t % 1440) % 60:02d}:00')
        if machine.IS_WIN:
            print('The task runs only while you are signed in to Windows. Leave the laptop on, plugged in and signed in (locked is fine).')
    elif cmd[0] == 'remove':
        for job in ('run', 'watchdog', 'pull'):
            if remove(job):
                print(f'{NAMES[job]} removed')
        if os.path.exists(STATE):
            os.remove(STATE)
    elif cmd[0] == 'status':
        for job, on, ok, text in status():
            print(f'{NAMES[job]}: {text}')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
