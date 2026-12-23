"""dmw/news/type_check.py: the four mistakes of the 22 Dec 2026 edition cannot come back (TREE C1.15, C1.17, C2.1, C2.2)."""
import os, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(REPO)
sys.path.insert(0, 'dmw/news'); import type_check as t
fails = 0


def ok(name, got, want):
    global fails
    fails += got != want; print(('PASS ' if got == want else 'FAIL ') + name + ('' if got == want else f'\n  got  {got}\n  want {want}'))


def it(title, text='', section='Corporate', code='', group='3', reason='', triage='in', url='u'):
    return dict(id='x', title=title, text_en=text or title, section=section, type_code=code, group=group, topic='', reason=reason, triage=triage, url=url)


def after(r, words=''):
    t.apply([r], words); return (r['triage'], r['section'])


OUT, IN = ('left out', 'Corporate'), ('in', 'Corporate')
ok('enforcement order: out', after(it('X Co. announces an update on a Letter of Demand', 'X Co. (XX AB) received an enforcement order from the Administrative Enforcement Court to pay SAR 100.8 mn.')), OUT)
ok('court ruling in its favour: out', after(it('X Co. Announces a Preliminary Court Judgment in Its Favor in a Financial Claim Lawsuit')), OUT)
ok('court news by its type alone: out', after(it('X ordered to repay', 'X Co. (XX AB) must pay SAR 5.0 mn.', code='legal_dispute')), OUT)
ok('a contract at "Business Court" stays', after(it('Contract signing', 'X Co. (XX AB) signed a SAR 268.0 mn contract for the Remal Business Court project in Al Khobar.')), IN)
ok('a contract with a courtyard stays', after(it('Terminal contract', 'X Co. (XX AB) won a contract for a terminal with a central courtyard.')), IN)
ok('court words later in an item about something else: stays', after(it('Use of rights issue proceeds', 'X Co. (XX AB) reclassified SAR 15.4 mn of its proceeds. The amount covers SAR 9.1 mn to execute court judgments.')), IN)
W = 'add the Cenomi court ruling as item 2'
ok('the team asks for it: stays', after(it('Court ruling', reason='team: ' + W), W + '\n'), IN)
ok('a made-up team request: out', after(it('Court ruling', reason='team: ' + W), 'shorten item 4'), OUT)
RULES = 'The Capital Market Authority (CMA) approved new disclosure rules requiring Main Market and Nomu-listed companies to add a section.'
ok('CMA market-wide rules: out', after(it('CMA mandates performance analysis in board reports', RULES, code='regulator_action')), OUT)
ok('the same in Economic: out', after(it('CMA rules', RULES, section='Economic'))[0], 'left out')
ok('CMA approval for one listed company stays', after(it('CMA approval', 'The Capital Market Authority (CMA) approved X Co. (XX AB) raising its capital to SAR 50.0 mn.')), IN)
ok('CMA statistics stay in Economic', after(it('AUMs', 'Assets under management rose 15.5% YoY, according to the Capital Market Authority (CMA).', section='Economic')), ('in', 'Economic'))
r = it('IA directs insurers', "Saudi Arabia's Insurance Authority (IA) directed health insurers to offer a new product.", code='regulator_action')
ok('another market-wide regulator action: Economic, topic 1', (after(r), r['topic']), (('in', 'Economic'), '1'))
ok('a regulator action on one listed company stays', after(it('IA suspends UCA', 'The Insurance Authority (IA) suspended United Cooperative Assurance Co. (UCA AB) from issuing policies.', code='regulator_action')), IN)

NET, OWN = 'TASI: Foreign institutions net sellers of SAR460.5M last week', 'Non-institutional foreign ownership ex-Aramco falls to 10.93% last week'
left = it(NET, triage='left out', reason='market wrap-up: weekly foreign flows (C1.1)')
old = [('2026-12-15', 'Corporate', 'Foreign institutions were net sellers of SAR 100.8 mn worth of shares in the week ended Dec. 10.')]
now = old + [('2026-12-21', 'Corporate', 'Foreign institutions were net sellers of SAR 460.5 mn worth of shares in the week ended Dec. 17.')]
n = lambda items, cand=(), past=old: tuple(len(x) for x in t.flows(items, list(cand), past))
ok('net sales left out, not run yet: the gate fails', n([left]), (1, 0))
ok('net sales already ran: fine', n([left], past=now), (0, 0))
ok('net sales written: fine', n([it(NET)]), (0, 0))
ok('net sales found but never triaged: the gate fails', n([], [dict(status='in', title=NET, url='z')]), (1, 0))
ok('ownership left out: the gate fails', n([it(OWN, triage='left out')]), (1, 0))
ok('ownership waits when net sales runs: fine', n([it(NET), it(OWN, triage='left out')]), (0, 0))
ok('page would not open: an alert, no endless stop', n([dict(left, reason=t.NO_SOURCE)]), (0, 1))
ok('weekly market value is still a wrap-up', n([it('TASI market cap falls SAR293 B; foreign ownership at 4.37%', triage='left out')]), (0, 0))
r = it(NET, group='6'); t.apply([r]); ok('net sales is always group 1', r['group'], '1')
ok('Tuesday without it: an alert', len(t.week_alert('2026-12-22', [], old)), 1)
ok('Tuesday, it ran on Monday: no alert', t.week_alert('2026-12-22', [], now), [])
print(f'{fails} failed'); sys.exit(bool(fails))
