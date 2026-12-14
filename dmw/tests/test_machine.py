"""dmw/lib/machine.py: the Mac/Windows differences. Runs on any OS; the checks use only what that OS has."""
import json, os, subprocess, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import machine                                                    # noqa: E402

assert machine.pid_alive(os.getpid()), 'own process must read as alive'
p = subprocess.Popen([machine.PY, '-c', 'pass']); p.wait()
assert not machine.pid_alive(p.pid), 'a finished process must read as gone'
assert not machine.pid_alive(None) and not machine.pid_alive(0) and not machine.pid_alive('x')

p = subprocess.Popen([machine.PY, '-c', 'import time; time.sleep(60)'], **machine.detached())
assert machine.pid_alive(p.pid); machine.kill_tree(p); p.wait(timeout=30)
assert not machine.pid_alive(p.pid), 'kill_tree must stop the process'

os.environ['DMW_HOME'] = os.path.join('x', 'home')
assert machine.desktop() == os.path.join('x', 'home', 'Desktop'), machine.desktop()
del os.environ['DMW_HOME']
assert os.path.basename(machine.desktop()) == 'Desktop' or machine.IS_WIN, machine.desktop()

os.environ['DMW_CLAUDE'] = json.dumps([machine.PY, 'C:\\a b\\fake.py'])
assert machine.claude_cmd() == ([machine.PY, 'C:\\a b\\fake.py'], False)
os.environ['DMW_CLAUDE_STDIN'] = '1'
assert machine.claude_cmd()[1] is True
del os.environ['DMW_CLAUDE'], os.environ['DMW_CLAUDE_STDIN']

assert machine.slash('C:\\Users\\a b\\x') == 'C:/Users/a b/x'
assert machine.env()['PYTHONUTF8'] == '1'
h, m, shift = machine.pkt_to_local(7, 15)
assert 0 <= h < 24 and 0 <= m < 60 and shift in (-1, 0, 1)
os.environ['DMW_NO_NOTIFY'] = '1'; machine.notify('test "quotes" and عربي')       # must never raise
r = subprocess.run([machine.PY, '-c', 'print("عربي")'], capture_output=True, text=True, encoding='utf-8', env=machine.env())
assert r.stdout.strip() == 'عربي', 'a child must print Arabic as UTF-8'
print('machine: all checks passed on', machine.OS_NAME)
