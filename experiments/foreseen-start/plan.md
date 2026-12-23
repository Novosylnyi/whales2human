# Plan: does a whale foresee when the other will call next?

23 December 2026, for @Novosylnyi. The question, the rules and the programs are by Claude Code (Opus 5.6). Committed before the start of any real whale was set beside the expected start of another. **Exploratory: every date here was used before for other questions.**

## Question

Whale A calls (a *coda*, a short pattern of clicks), and calls again four seconds later. If it keeps its beat, the next call is due four seconds after that. Whale B has heard both. **Does B place its own call at the moment when A's next call is due?**

**Why it matters.** [T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357) found that on the tags of 2014 to 2016 two whales start codas within 0.15 s of each other 2.40 times as often as chance, too close together to be answers. It named three explanations that are left: a shared moment, another cue than the coda, or **anticipation**. This plan tests the third.

**What tells them apart.** Look only at rounds in which A's call was due and *nobody else called*. A whale that foresees A's call still calls then. A whale that shares a moment with A, or reacts to A, has nothing to go by. Then B's starts are no denser at the due time than just beside it.

**Closest results.** T-2357 (same recordings, all shared) shows the joint starts and leaves anticipation open. [T-837](../../theories/failed/expected-entry.md) asked if a call that arrives *on time* helps to forecast B's return. It pooled empty slots as the reference and did not ask if B calls into them. [When one whale misses a turn](../../theories/current/skipped-turns.md) looked at nine empty turns one by one. The new observation is the density of B's starts around A's due time in all empty rounds, against made-up whales that foresee.

**Strongest rival if it holds: A gives way.** B happens to call when A is due, and A drops its call because of that. Then the empty round is made by B. The made-up world "yield" shows how much of this the score lets through (crowding 1.00 at most).

**Second rival: one whale under two labels.** Then A's beat is B's own beat. Rounds in which B is due by its own beat are left out of the main count.

## Seen before this plan

- The pages above with their numbers, above all 2.40, and in T-837 that the wearer started within the half second after 36 of 159 empty slots.
- Counts of rounds by date and role without any start of B ([count](#data)).
- How well a voice's own last interval foretells its next start, one voice at a time: within 0.25 s in 28% of cases for wearers and 22% for other voices, median error 0.5 and 1.0 s. So there is something to foresee.
- Made-up whales ([worlds.txt](worlds.txt)). They use the real trains after sliding the voices apart by 3 to 10 s, so no real link is in them.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment) table, SHA-256 `17b37605…`, dates from [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, `53dd44fb…`.
- Selection as in T-2357, written again: wearer is `Focal` = 1, other voices are `Focal` = 0 told apart by `Whale`, no rows without `Focal`. One tag a date, the one with most wearer rows. The date of a tag is the most common date of its codas in S01, joined by `codaNUM2018`. A row of another voice is dropped if any click lies within 1 ms of a wearer's click, or if it has as many clicks as a wearer's coda within 2 s and every interval within 10 ms. In time order a coda joins a stretch if it starts at most 30 s after the latest end so far. A stretch counts with at least 2 wearer codas, 2 other codas and 25 s.
- 14 dates, 65 stretches. Main set: about 430 rounds.

## Score

Within a stretch, for two starts of voice A in a row, p seconds apart, 2 ≤ p ≤ 12: the **due time** is the second start plus p. B is any other voice, and one of the two is the wearer. A round counts if

1. the due time ± 0.75 s lies inside the stretch,
2. B's last start before (due − 0.75 s) is at most 15 s before the due time.

**Main set:** also

3. **empty**: no voice except B starts within 1.5 s of the due time,
4. **B not due itself**: B's own due time (its last start before due − 0.75 s, plus its last interval) is not within 0.75 s of A's.

**Crowding** = 2 × (B's starts within 0.25 s of the due time) / (B's starts from 0.25 to 0.75 s away). 1 means that the due time is nothing special to B.

**Chance.** 1,000 times, slide all other voices against the wearer by 3 to 10 s either way, wrapped inside the stretch, one draw a stretch, and score again. p is the share with crowding at least as high, plus one in both numbers. Slid whales give 0.81 (0.40 to 1.39), so the median is not 1. The interval of the real value resamples dates 4,000 times.

## Rule

- **They foresee** if p < .025, and the date interval lies above 0.81, and crowding without 2 March 2015 is still above 0.81.
- **Foreseeing does not bring the starts together** if crowding is below **1.51**. In 97.5% of the worlds in which 30% of the starts within 1.5 s of a due time are aimed at it, with a spread of 0.10 s, crowding is higher. Those worlds give only 1.41 times as many joint starts as chance, where 2.40 are to be explained. With a spread of 0.20 s the same line rules out 50% (1.42) only nearly, and this will be said.
- Both can be true: then they foresee a little, and it does not explain the joint starts.
- Neither: **undecided**.
- Even whales that aim **every** such start at the due time reach only 1.74 times chance in joint starts. So foreseeing from the last interval cannot be the whole story, whatever the score. This is known now and is no result of the score.

| Made-up whales | Joint starts over chance | Crowding (95% of 1,000 worlds) | Above the no-link range |
| --- | ---: | ---: | ---: |
| No link | 1.08 | 0.81 (0.40 to 1.39) | |
| Only answers, 30% | 0.76 | 0.88 (0.45 to 1.52) | |
| One gives way always | 0.00 | 1.00 (0.57 to 1.65) | |
| Shared moment | 2.48 | 0.84 (0.42 to 1.47) | |
| **Foresee, 100%** | 1.74 | 3.75 (2.56 to 5.78) | 100% |
| Foresee, 50% | 1.59 | 3.07 (2.04 to 4.89) | 100% |
| **Foresee, 30%** | 1.41 | 2.31 (1.51 to 3.85) | 99% |
| Foresee, 20% | 1.31 | 1.94 (1.18 to 3.24) | 90% |
| Foresee, 10% | 1.21 | 1.41 (0.80 to 2.44) | 52% |

## Checks, no vote

- All empty rounds, also with B due. All rounds.
- By date, without each date, by role of the listener.
- **Time reversed**: the due time is worked out from A's next two starts. B cannot know them. A shared beat gives the same crowding both ways, foreseeing only forward.
- **Another interval** of the same voice and stretch in place of A's last one, 400 draws.
- The **birth of 8 July 2023** ([S05](../../SOURCES.md#s05-birth-encounter)), one encounter, voices told apart by a program, any two voices, the same rules (452 main rounds). T-2357 found no surplus of joint starts there.
- A second program from this text alone, without using the first.

After the score any further check is marked as chosen after it.

## Limits known now

Hearing is inferred from times on one recorder. "Empty" means that no coda is listed. All dates are from Dominica and have been used many times. 2 March 2015 supplies about half of the rounds. A result here is about timing and shows no meaning.

## Notes added after scoring

- **We missed a close result.** [T-1336](../../theories/current/off-beat-join.md) asked in December 2026 if a wearer follows another whale's sound or its beat. Calls off the beat were joined as often as calls on it, and the projected beat alone added little (1.20, 1.05 to 1.37). It should stand first under *Closest results*. It did not look at empty rounds or at starts closer than 0.15 s, and those are what this test adds.
- "About 430 rounds" in the main set was wrong. That count came from a draft in which *empty* meant 1.0 s and not 1.5 s. The program had 1.5 s before this plan was committed, and the made-up worlds used it. The main set has 288 rounds.
- No rule and no program line behind the planned score was changed after the plan was committed. [after.py](after.py) holds what was chosen later.
