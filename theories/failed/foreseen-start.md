# T-NEW · Whales do not start calls together because they foresee each other's next call

**When a whale's next call was due and did not come, the other whale showed no clear tendency to call at that moment. And two whales start together just as often when the first one breaks its own rhythm.** So foreseeing the beat is not what brings their calls together.

**A little foreseeing is not excluded.** If one call in ten near the due time were aimed at it, this test would mostly miss it.

A *coda* is a short pattern of clicks. On tags of 2014 to 2016, two sperm whales start codas within 0.15 s of each other 2.40 times as often as chance. That is too close together to be an answer. [T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357) left three explanations: a shared moment, another cue than the coda, or anticipation. This page tests the third and sets it aside.

23 December 2026 · @Novosylnyi with Claude Code (Opus 5.6), which chose the question, wrote both programs and tried to break the result · [Plan](../../experiments/foreseen-start/plan.md), [public before the score](https://github.com/Novosylnyi/whales2human/commit/1cec0f581b2fa31850f50a98a4e0f284c2f71b1d) · [Output](../../experiments/foreseen-start/output.txt) · [Replay](../../experiments/README.md#foreseen-starts) · **exploratory, every date was used before**

## The idea

Whale A calls at 0 and at 4 seconds. If it keeps its beat, its next call is due at 8. That is worth knowing: a whale's last interval foretells its next start within a quarter of a second in 22 to 28% of cases. Whale B has heard both calls. Does it place its own call at 8?

If A calls at 8 as well, we learn nothing, because both may follow something else. So we took the **empty rounds**, in which A was due and no other whale called within 1.5 s. A whale that foresees still calls at 8. A whale that reacts, or shares a moment with A, has nothing to go by.

## Result

*Crowding* says how much denser B's starts are within 0.25 s of the due time than in the half second around it. Chance comes from sliding the voices apart by 3 to 10 s.

| Rounds | Count | B starts at the due time / beside it | Crowding (95%, dates redrawn) | Chance | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Empty, B not due by its own beat (decides)** | **288** | **19 / 34** | **1.12 (0.59 to 2.60)** | **0.83** | **.18** |
| All empty rounds | 406 | 51 / 72 | 1.42 (0.77 to 1.96) | 1.00 | .06 |
| All rounds | 1,519 | 188 / 345 | 1.09 (0.97 to 1.23) | 1.02 | .26 |

By the rules fixed before the score:

- **"They foresee" is not shown.** It needed p below .025.
- **"Foreseeing does not bring the starts together" holds.** Crowding had to stay below 1.51. Made-up whales that aim 30% of their nearby calls at the due time show 2.31 (1.51 to 3.85), and even they start together only 1.41 times as often as chance.
- **It could never have been the whole story.** Whales that aim *every* nearby call at the due time reach 1.74 and not 2.40, because the other whale is often not on time.

## The clearest number came after the score

If foreseeing made the joint starts, they should gather where A was predictable. They do not.

| A's call came | Joint starts | By chance | Ratio |
| --- | ---: | ---: | ---: |
| On its own beat, within 0.25 s | 48 | 19.9 | **2.42** |
| Off its beat | 131 | 54.7 | **2.39** |
| With no usable beat before | 53 | 22.6 | 2.35 |

On over off is 1.01 (0.80 to 1.31, dates redrawn). Made-up whales that aim 20% of their nearby calls give 1.71 (1.13 to 2.52), and only 0.3% of those worlds are as low as the real one. Each pair counts twice here, once with each whale as A.

**Are these pairs two whales at all?** One coda listed twice, or split between two labels, would sit on and off the beat alike and could hide foreseeing. A [separate check with its own plan](../../experiments/joint-start-labels/result.md) compared the pulse intervals inside the clicks, which depend on the size of the head. Its planned verdict is *undecided*, because one of its two tests failed its own control. The other held: pairs with clearly different voices start together 2.45 times as often as chance (1.74 to 4.20). In those pairs alone the table above looks the same, 2.57 on the beat and 2.53 off it ([voices.txt](../../experiments/foreseen-start/voices.txt), 73 pairs seen from either whale). The on over off range is wide there, 0.53 to 1.73.

**This repeats [T-1336](../current/off-beat-join.md) by another route.** That page found that a wearer joins calls off the beat as often as calls on it, in the second after a call. **We missed it when planning.** New here are the starts too fast for a reaction and the rounds in which nobody called.

## Trying to break it

Planned checks are marked P. The rest came after the score ([after.txt](../../experiments/foreseen-start/after.txt)).

| Check | Found | Reading |
| --- | --- | --- |
| P. Leave out one date | 0.88 to 1.38, without 2 March 2015 1.38 | No date hides a strong effect |
| P. Listener wears the tag / does not | 0.96 / 1.71 (13 starts) | Too few to compare |
| P. Another interval of the same voice | 0.94 (0.49 to 1.54), as high in 26% | A's *last* interval adds nothing clear |
| P. Birth of July 2023, voices told apart by a program | 1.08, p .33 | No sign there either |
| Ten other limits, one at a time | 0.93 to 1.29 | Same reading |
| Due time from the mean of two intervals | 1.10 | Same reading |
| Foreseeing with a spread of 0.2 s | 30% aimed: 3.3% of worlds as low, 20%: 15% | **A loose aim is excluded less firmly** |
| **P. Time reversed** | main 0.62, all empty rounds **0.72 against 1.42 forward** | **A loose end** |

**The loose end.** In all empty rounds B's starts lean to the due time forward in time and not backward (p .017 against slid whales, chosen after the score, one of many looks). The surplus sits in rounds where B was due by its own beat too (32 starts at the due time, 38 beside it). A shared beat should look alike both ways. A whale that gives way when another calls first is an unlikely cause: then B's starts would gather *before* the due time, and 21 lie in the quarter second before it and 30 after. A little foreseeing would fit, and so would chance.

A [second program](../../experiments/foreseen-start/check.py) with no shared code gives the same 288, 406 and 1,519 rounds, the same starts and p .16, .06 and .28. The same agent wrote both, so it checks the arithmetic and not the design.

## Limits

- **Only one way to foresee is tested:** from A's last interval, or its last two. A whale may read breathing, movement or the sonar clicks of the other.
- **"Empty" means that no coda is listed.** A faint call may be missing. That would hide foreseeing only if A did call on time.
- Hearing is inferred from one recorder. All dates are from Dominica and have been searched many times. 2 March 2015 gives 26 of the 53 starts in the main set.
- [T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357) could not find the surplus of joint starts in May 2018, in 2022–23 or at the birth. It may belong to these tables, for example if annotators marked close pairs more readily. Then this page explains what it is not in these tables only.
- Timing only. It shows no meaning and no cause. No progress check moves.

## What is left, and the next test

Of the three explanations two remain: **a shared moment, or a cue that is not a coda**. They differ in the seconds before a joint start. With tags on both whales, look at the last 3 s before joint starts and before lone starts of the same whales. If a turn, a roll, a breath or the end of the sonar clicks comes first in both, there is the shared moment. Foreseeing from the beat need not be tested again on these dates.

Data: Assayag, Gero, Paradise and Diamant, [S19A](../../SOURCES.md#s19a-retagged-deployment); Sharma et al., [S01](../../SOURCES.md#s01-dominica-dialogues), dates only; Aluma et al., [S05](../../SOURCES.md#s05-birth-encounter). Field recordings by the Dominica Sperm Whale Project and Project CETI. The question and the selection of stretches follow T-2357 by @NikitaZhidkov. No rows are republished.
