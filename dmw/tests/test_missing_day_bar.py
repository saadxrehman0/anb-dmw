"""yahoo_pull.pick_close: a market date Yahoo's daily bars skip (22 Dec 2026). Figures of that day."""
import datetime as dt, os, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(REPO); sys.path.insert(0, 'dmw/readers')
from yahoo_pull import pick_close as p
D = lambda n: dt.date(2026, 12, n); f = 0
def ok(n, g, w):
    global f; f += g != w; print(('PASS ' if g == w else 'FAIL ') + n + ('' if g == w else f': {g}'))
ft = {D(18): 10707.22, D(21): 10741.63, D(22): 10800.56}; fb = {D(18): 10684.8, D(21): 10753.45}
sh = {D(18): 3616.69, D(21): 3626.76, D(22): 3602.52, D(23): 3591.56}; sb = {D(18): 3619.74, D(21): 3624.261}
ok('latest session: the close itself', p(D(22), D(21), ft, fb, 10802.32, 10684.8, D(22)), 10802.32)
ok('next session trading: the previous close', p(D(22), D(21), sh, sb, 3597.59, 3603.0574, D(23)), 3603.0574)
ok('a previous close that skips a day is refused', p(D(22), D(21), sh, sb, 3597.59, 3619.74, D(23)), None)
ok('two sessions later: refused', p(D(21), D(18), sh, sb, 3597.59, 3603.0574, D(23)), None)
ok('no session that day (holiday): nothing', p(D(22), D(21), {D(18): 1., D(21): 1., D(23): 1.}, {}, 1., 1., D(23)), None)
ok('a session we never filed in between: refused', p(D(22), D(18), sh, sb, 3597.59, 3603.0574, D(23)), None)
hs = {D(16): 21956.81, D(17): 21872.67, D(18): 22006.64, D(21): 22214.8, D(22): 22230.68, D(23): 22707.79}
ok('an index whose last bar is its close every day', p(D(22), D(21), hs, {k: v for k, v in hs.items() if k < D(22)}, 22707.79, 22006.6, D(23)), 22230.68)
print('ALL PASS' if not f else f'{f} FAILED'); sys.exit(bool(f))
