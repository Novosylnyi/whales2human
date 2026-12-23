# Plan: does a tagged whale move differently just before it starts a call together with another?

23 December 2026, for @Novosylnyi. The rules and programs are by Claude Code (Opus 5.6). **Committed before any movement file was opened by us.** Exploratory: every date here was used before for other questions.

## Question

On tags of 2014 to 2016 two sperm whales start codas (short patterns of clicks) within 0.15 s of each other 2.40 times as often as chance ([T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357)). That is too close together for an answer. [Foreseeing the beat](https://github.com/Novosylnyi/whales2human/blob/foreseen-start/theories/failed/foreseen-start.md) did not explain it. Left are a **shared moment**, such as both whales turning, and a **cue that nobody listed**.

**In the last 3 s before a joint start, does the wearer move differently than before its lone starts?** A shared moment in the body predicts a difference. A cue that is only heard predicts none before the start.

- Caller and recipient: the wearer and any other voice on its tag. No direction between them is claimed.
- Rival if a difference is found: the wearer's state. It may move more during lively exchanges. So each start is compared with itself 6 s earlier, and only with lone starts within 10 minutes and after a similar pause of its own.
- A movement that both whales do not share would look the same here. The other whale mostly wears no tag.

## Closest results, all on shared encounters

- [Own start](../../theories/failed/own-start.md) (T02, #1341): movement in the latest second improves the forecast of a start at once, not one second ahead.
- [T-807](../../theories/failed/coda-807.md): movement rises before the wearer's marks as much as before marks of others.
- [Click edge](../../theories/failed/click-edge.md) (#1820): acceleration rose more before an own start in 96 of 192 pairs with another voice's start.
- [T-1335](../../theories/failed/swim-rhythm.md): calls are not shown to follow the wearer's tail stroke.

None separates joint from lone starts. That contrast is the new observation. We searched main and all pull request refs for joint, simultaneous, together, co-onset and "shared moment" next to movement.

## Seen before this plan

The pages above, and counts of joint and lone starts by tag. No movement.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment) table, SHA-256 `17b37605…`. [S06](../../SOURCES.md#s06-depth-and-posture) v2 files, twelve names and SHA-256 in [score.py](score.py). Sample 0 is second 0 of `TsTo`, no shift.
- Wearer: `Focal` = 1. Others: `Focal` = 0. Rows without `Focal` are out. A date is the tag name without its last letter. One tag a date, the one with most wearer rows, ties by alphabet.
- Click times are `TsTo` plus the running sum of the nonzero `ICI` values.
- A row of another voice is dropped as a copy if any click lies within 1 ms of a click of a wearer coda that starts less than 4 s away, or if it has as many gaps as a wearer coda less than 2 s away and every gap within 10 ms.

## Who qualifies

- **Joint start:** a wearer start with a start of another voice less than 0.15 s away.
- **Lone start:** no start of another voice from 0 to 3 s after it.
- **Both:** no listed click of another voice in the 3 s before, except from the joint partner.
- **Pause bin:** time since the last click of the wearer: under 1.5, 1.5 to 3, 3 to 10, 10 s or more.
- **Set:** one joint start with all lone starts of that tag in the same bin and within 600 s. A joint start without a match is left out and counted.

This gives 78 joint starts, of which **69 are matched, on 12 dates** ([count.txt](count.txt)). 26 are from 2 March 2015.

## Score

Window: 3.0 to 0.2 s before the first click. The last 0.2 s stay out because the click itself may shake the tag. Baseline: the same length, 9.0 to 6.2 s before. Each number is window minus baseline.

1. **Turn:** angle between the magnetic vectors at both ends of the window, degrees.
2. **Roll:** size of the roll change between the ends, degrees.
3. **Depth:** size of the change in `p`, metres.
4. **Effort:** natural log of the root mean square step between samples of acceleration `A` (`Aw` if there is no `A`).

Each is divided by its standard deviation over the lone starts of that tag. **COMBINED** is the mean of the four. The score is the mean over sets of joint minus the mean of the lone starts in the set. A start with a missing sample is left out.

Chance: within each set any member may be the joint one, 9,999 draws, two-sided. Range: dates redrawn 4,000 times.

## Rule

Made-up movement on the real starts, with heavy tails and half of the variance shared within 30 s ([power.txt](power.txt)):

| Every measure shifted by | p < .02 | COMBINED, 95% of worlds |
| --- | ---: | ---: |
| 0 | 4.8% | −0.15 to +0.16 |
| 0.2 SD | 71% | +0.06 to +0.36 |
| 0.3 SD | 97% | +0.14 to +0.46 |

Starts in one bout resemble each other, so p < .05 would be false in 10% of worlds. We therefore ask for p < .02.

- **The wearer moves differently** if p < .02 for COMBINED, the date range excludes 0, and the sign holds without 2 March 2015.
- **No shared movement of 0.3 SD or more** if COMBINED lies between −0.137 and +0.137.
- Otherwise **undecided**.
- A single measure counts only as a lead for new data, at p < .005 (.02 over four). A movement in one measure alone is diluted in COMBINED, and this will be said.

## Checks, no vote

- The same score 6 s earlier. A difference there too speaks for a state and not for a moment.
- By date, and without 2 March 2015.
- A second program from this text alone.
- **End of the sonar clicks**, if the click list [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) can be had: a separate dated note before it is counted.
- [selftest.py](selftest.py) runs the whole score on made-up files. A planted roll of 40 degrees is found (p .0001), quiet swimming is not (p .69).

## Status

**Not scored.** The hosts of S06 and S429C are blocked in the network of this project. Nothing here says yet how whales move.

```sh
python3 -I experiments/joint-start-movement/score.py count retag.csv
python3 -I experiments/joint-start-movement/score.py power retag.csv
python3 -I experiments/joint-start-movement/selftest.py retag.csv
python3 -I experiments/joint-start-movement/score.py score retag.csv S06_FOLDER
```

## Limits known now

Only the wearer's movement is seen. An unlisted breath or sound cannot be excluded. The caller labels are those of the source. A null here speaks about movement of the wearer, not about every kind of shared moment.
