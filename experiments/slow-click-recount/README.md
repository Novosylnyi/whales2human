# Recount of T-2258: what the tables alone show

**Open: the recount of 4 in 35 is not done.** It needs Figure V.2 of the thesis in [S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins), whose host was blocked where this was run. No slow click has been read or scored here. The [plan](plan.md) stands as committed in `47189323`, before any output.

**Done, from the minute table alone** ([output](tables-only.txt), [program](recount.py)):

- **Dives and climbing moments agree** with [T-2258](https://github.com/DenisSergeevitch/whales2human/pull/2258) for all six whales: 34/126, 37/154, 16/159, 15/139, 23/160 and 25/160.
- **Silence alone nearly settles the outcome.** The whales hunted again after 407 of 697 moments with regular clicks and after 2 of 201 without.
- **The rule can pass with a call that adds nothing to silence.** I dealt made-up slow clicks to moments by one rate for silent and one for clicking minutes, so they carry no other news. The rule's chance fell below .05 in **36.5% of 1,000 such worlds**, against 5.8% when the marks ignored silence too. These worlds average 4.7 seen against 6.9 expected. T-2258 reports 4 against 6.5.

So a pass, if the recount confirms it, is what silence alone would give more than a third of the time. T-2258 says the same in words and claims no more than a forecast. This bears on what the slow click adds. It does not show that the forecast is wrong.

**Limits.** The two rates (28 of 180, 8 of 694) come from T-2258's page and were published after its score. Its table there covers 874 moments and mine 898; I did not trace the difference. The made-up marks fall singly, real ones come in groups, and the worlds have 27.5 cases on average instead of 35. Same six recordings, so nothing here is a biological replication.

Repeat: `python3 -I recount.py Manuscript_mtab_etab.Rd` (numpy, rdata), about 15 s, seed fixed. Data: Isojunno and the 2005 and 3S field teams, [S148M](../../SOURCES.md#s148m-norwegian-minute-records), CC BY 4.0.

Rules and program by Claude Code (Opus 5.6) for [@Novosylnyi](https://github.com/Novosylnyi).
