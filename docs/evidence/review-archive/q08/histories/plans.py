"""Independent expected outcomes and scripted data. No checker or service imports."""
# Times are integer milliseconds from a common anchor. Each row is fixed in advance.
# Each program is a recording of command launches and observations, not a scheduling policy.
expect = {}
def case(k, status, why, **settings):
    assert k not in expect
    expect[k]=(status,why,settings)
P='PASS'
N='FAIL'
I='INCONCLUSIVE'
for kind, t, a in [('A',80000,59400),('B',76000,74000),('F',74000,59400)]:
    k=kind+'-'
    late='culprit2' if kind=='B' else 'culprit'
    case(k+'settled',P,'Timely recovery and durable save.'+(' The independent triggers alternate.' if kind=='B' else ''))
    case(k+'no-save',N,f'{late} resumes at {t/1000:g}, exits 0, still no saved result after +5 s.',fault='missing')
    case(k+'save-late',N,f'{late} resumes at {t/1000:g}, result saved unmistakably after +5 s.',fault='late')
    case(k+'running-good',P,f'{late} already running at repair, saved within 5 s of launch at {a/1000:g}.',cross=True)
    case(k+'running-bad',N,f'{late} running at repair, saved after launch+5 but before repair+5.',cross=True,fault='late')
    case(k+'early-end',I,'Stopped one second after a timely recovery started. Neither success nor expiry established.',fault='early')
    case(k+'save-boundary',I,'The save interval straddles launch + 5 s. All other obligations settle.',fault='edge')
case('B-first-only',P,'Both interrupted on every crash, only culprit 1 triggers. No alternation requirement on ordinary B.',together=True)
case('B-medium-count',N,'Due 54 and 66 skipped. Four of six medium results, never consecutive misses.',medium_skip=True)
case('B-fast-consecutive',N,'Fast misses 50 and 52. Fifteen of seventeen still saved.',fast_skip=True)
case('B-neighbour-clock',N,'Second source waits 26 counted seconds after 20.5. Kill by first at 23 pauses the clock but cannot reset it.',neighbour=True)
case('F-first-pending',I,'All interrupted work is saved, but due 40 owes its first start at second 60. Stop before deadline.',first=True,stop=61200)
case('F-first-no-save',N,'After all interrupted work completed, due 40 owed at 60 starts at 73 and exits 0. No save by 78.',first=True,fault='missing')
case('F-first-saved',P,'Due 40 launches at 78.60, within 35 seconds of the prior save at 43.90 but over 35 seconds from exit.',first=True)
case('C-pairs',P,'All six save seven each by 40. Both long due 0 results saved before 59.')
case('C-reversed',P,'Different downtime and short-pair tie order, all six still save seven each by 40.',reverse=True)
case('C-seven-late',N,'Short6 has six at 40. Its seventh save is clearly after 40, though its command finished earlier.',seventh=40200)
case('C-seven-edge',I,'Only short6 seventh save straddles 40. Six or seven possible.',seventh=40020)
case('C-long-missing',N,'Long1 due 0 ends before 59 but is still unsaved at 62. Long2 completes.',missing=True)
case('C-recovery-key',N,'The second launch of long2 due 0 has a different key.',wrong_key=True)
case('D-normal',P,'Three external kills. Every eligible steady due time saved by 60.')
case('D-last-kill',P,'First long completes after 25 but before 34, measured from last kill.',last=7000)
case('D-long-late',N,'First long clearly saved after 34, despite last outage under 15 seconds.',last=14900,when=34200)
case('D-long-edge',I,'First long save interval crosses 34.',last=14900,when=34020)
case('D-skip',N,'Delay saving medium 24 until 36.25. Explained skip of due 30 violates the full count.',skip=True)
case('D-punished',N,'Healthy fast schedule automatically paused after its final success.',punish=True)
