# Plan: recount of T-2258, slow click on the climb and the end of the hunt

23 December 2026, [@Novosylnyi](https://github.com/Novosylnyi). Rules and programs by Claude Code (Opus 5.6). Committed before the drawing was opened and before any program here was run on an outcome.

**Result to verify.** [T-2258](https://github.com/DenisSergeevitch/whales2human/pull/2258) at `62ab8ed4`: after a slow click on the climb, six males hunted again in 4 of 35 dives against 6.5 expected, chance .040. It is offered for the check "held" of the CALLER stage.

**What kind of work this is.** A reproduction and a sensitivity analysis on the **same six recordings** (sw05_196a, 199a, 199b, 199c, sw10_147a, 149a). It cannot replicate the finding biologically.

**Already seen.** The whole page of T-2258 with every score and check, its plan and its outputs `test.txt` and `blind.txt`. Its programs `rule.py`, `thesis.py`, `second.py`, `after.py` and `test.py` were not opened, except the few changed lines shown in the diff of commit `4b1b29ca` (axis scale in `thesis.py`, clicking limit in `rule.py`). The drawing has not been seen.

**Earlier recounts.** None found in main or in the pages, plans and programs of 2,411 PR heads (slow click, clang, with hunt, forage, buzz, creak, ascent, climb, surface; `#2258`). Ledger files and README files of the PR heads were not searched.

## Inputs

- Minute table `mtab` of [S148M](../../SOURCES.md#s148m-norwegian-minute-records), SHA-256 `966fe648…0860bb`.
- Figure V.2, PDF page 106 of the thesis in [S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins), SHA-256 `867a0e4d…013b4`. Not yet obtained: its host is blocked in the working environment.

## A. Literal recount

Rules 1 to 7 of the [T-2258 plan](https://github.com/DenisSergeevitch/whales2human/blob/62ab8ed4/experiments/slow-click-hunt-over/plan.md#rules) and its section "Reading the drawing", in a new program. For convenience:

- **Dive**: run of at least 2 rows deeper than 10 m, bounded by rows at 10 m or less, rows 60 s apart (under 5 s off).
- **Moment**: a dive row, not the first, at 30 m or deeper, at least 18 m shallower than the row before; every minute from it to the last dive row has a buzz count, ends before the drawn curve ends, and for 199c does not touch 7,246 to 8,976 s.
- **Marked**: a slow click falls in [row, row + 60 s).
- **Hunts again**: a later row of the dive is more than 10 m deeper than the moment, or has a buzz.
- **Alike**: depth within max(10 m, 20% of the first), climb within 18 m. From each other dive the nearest by the sum of the two scaled differences, earliest if equal. **Expected** = mean outcome over those dives.
- **Case**: first marked moment of a dive, if it has an expectation. **Score** = expected − seen.
- **Chance**: marks turned along each whale's own list of moments, whales independent. I add up the score of **every** turn of every whale and combine whales exactly (convolution, scores rounded to 0.0001). No random numbers, so no Monte Carlo error.

**Reproduced** if cases are 34 to 36, seen is 3 to 5 and the chance is below .05. Otherwise **not reproduced**, and I look for the reason.

## B. Is the margin firm?

1. **Where a circle stands.** One step of the drawing is 41 to 64 s, about one minute of the table, so many circles could belong to the minute before or after. In 2,000 draws each circle gets a second at random within half a step of its middle, among seconds where the table depth is within 15 m of the circle (its nearest second by depth if there is none within half a step, but one within a whole step). Report the share of draws with chance below .05, and the median chance.
2. **Fixed readings.** The middle by the clock alone; the T-2258 depth rule with limits of 10 and 20 m; clock shifts of −30 and +30 s.
3. **Minute of the call.** Rule 4 ignores a buzz in the minute of the moment. Count it as hunting again, for marked and unmarked moments alike.
4. **Thresholds**, one at a time: climb 12 and 24 m; deeper by 5 and 20 m; depth 15% and 30%.
5. **By whale.** Leave one out, and the exact sign chance.

**Firm** if at least 90% of the draws in 1 are below .05. **Fragile** if fewer. Items 2 to 5 are reported and do not decide.

## C. Does it say more than silence?

The strongest rival is that the hunt was over and the whale had already stopped its regular clicks.

1. **Alike also in clicking** (more than 6 s of regular clicks in the minute, or not), as in T-2258.
2. **A world where the call says nothing more than silence.** Needs no drawing. Marks are dealt at random to moments, with one rate for silent and one for clicking minutes: 28 of 180 and 8 of 694, the counts T-2258 published after its score. So a mark carries no news beyond silence. Rule A is scored on 1,000 such worlds. Report how often the chance is below .05. As a control the same with one single rate (36 of 874) for all moments; about 5% or fewer should pass.

If worlds of C2 pass clearly more often than the control, then passing rule A cannot by itself separate the call from silence. T-2258 says so in words; this measures it.

## What the main thread gets

One of: reproduced and firm; reproduced but fragile; not reproduced. With it the result of C, whichever way each comes out. No separate PR and no comment on #2258.

If the drawing cannot be obtained, A, B and C1 stay **open**, and only the counts that need the tables alone are handed over (dives, moments, baseline, C2). No slow click will be guessed or taken from T-2258's output.

## Note before any score

23 December 2026. No output had been printed yet. The exact chance took too long for the 1,000 worlds of C2 and the 2,000 draws of B1. There, and only there, scores are rounded to 0.001 instead of 0.0001. The literal recount and all fixed variants keep 0.0001.
