# Splitting one whale's coda between two labels does not explain the joint starts

**The planned verdict is "undecided", because one of its two certificates failed its own control. The other held, and a stricter version chosen afterwards held too:** pairs whose voices clearly differ start together 2.45 times as often as chance (1.74 to 4.20), like all pairs (2.40). So a split coda is an unlikely source of the surplus. It is still a fact about these tables only.

23 December 2026 · @Novosylnyi with Claude Code (Opus 5.6), which chose the test, wrote the programs and tried to break the result · [Plan](plan.md), [public before the score](https://github.com/Novosylnyi/whales2human/commit/36266e7fa5631590bfb7300420bcd2c86cf919bb) · [Output](output.txt) · [Looks after the score](after.txt) · **exploratory, every date was used before**

## Question

[T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357) found 116 pairs of codas, one by the tag wearer and one by another voice, that start within 0.15 s, against 48.4 by chance. It saw this only in the tables of 2014 to 2016 and asked whether those tables "split some codas between two whales". If so, the two halves would share one voice.

A sperm whale click holds several pulses. Their spacing, the *pulse interval*, depends on the size of the head. Halves of one real coda, dealt at random, differ by more than 0.042 ms in only 2.5% of cases.

## The click list S429C cannot answer this

It was the first idea. [T-429](../../theories/current/coda-clock.md) had already searched it on the same six tags, sw119a/b, sw090a/b and sw091a/b: none of 1,063 codas has its opening clicks there within 3 ms. The list does not hold these codas. We did not open the file, whose host is blocked for us.

## Result

| Pairs within 0.15 s | Seen | By chance | Ratio (95%, dates redrawn) | Without 2 March 2015 |
| --- | ---: | ---: | ---: | ---: |
| All, as in T-2357 | 116 | 48.4 | 2.40 (2.06 to 3.40) | 2.76 |
| **V.** Pulse intervals differ by more than 0.042 ms, not echo-like | 94 | 38.1 | **2.47 (2.07 to 3.68)** | 2.91 |
| **G.** Clicks closer than one whale makes them, not echo-like, **void** | 62 | 35.0 | 1.77 (1.35 to 3.14) | 2.24 |
| Echo-like: one coda may be listed twice | 14 | 3.0 | 4.72 (1.89 to 8.39) | 4.95 |
| *After the score:* clear pulse intervals on both sides, more than 0.10 ms apart, not echo-like | 46 | 18.8 | **2.45 (1.74 to 4.20)** | 3.10 |

- **The limit was 1.33**, the most that whales which only answer reach in T-2357. V clears it.
- **G is void by our own rule.** It passed 5.7% of 2,000 planted splits, and 5% was the most allowed. The limit of 33 ms was too loose for long codas. The first version of the program did not check this and printed "two whales". The counts did not change.
- **V passed its controls:** 2.8% of planted splits, none of 2,000 planted echoes.
- **Like voices show no surplus:** 11 pairs within 0.05 ms against 9.6 by chance. Splits would pile up there.

## Trying to break it (after the score)

- **V as planned was too kind.** The table holds impossible pulse intervals, such as 65,535 ms, and 33 of the 116 pairs have no clear one for the other voice. A bad value looks like a different voice. Hence the strict row above. Only 1.1% of planted splits pass it.
- **Tight gaps speak against us at first sight.** With a limit of 10 ms, G gives 18 against 17.4, no surplus at all. The surplus sits in pairs whose clicks stay clear of each other, as split codas would. But the same lack of tight gaps shows in pairs with clearly different voices (7 against 7.2) and, more weakly, in starts 0.15 to 0.5 s apart (1.15 against 1.9 for wider gaps). So it need not mean splits. Clicks that nearly coincide may go unmarked, or whales may avoid them. We cannot tell which.
- **Echo-like pairs are over-represented**, 14 against 3. If all of them were one coda listed twice, 102 pairs against 45.4 would remain, 2.25 times chance.
- **At a very wide limit the range opens:** more than 0.237 ms apart gives 1.72 (0.45 to 4.86), from 16 pairs.
- [A second program](check.py) with no shared code gives 116, 93 and 46 pairs and ratios 2.41, 2.49 and 2.46. The one pair less in V sits at the limit, which it rounds to 0.042. The same agent wrote both.

## What was known

[T-1099](../../theories/failed/last-round.md) already found the surplus among pairs more than 0.1 ms apart, 62 against 40.8. [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) found two directions for all 13 pairs it could measure on 2 March 2015. This agrees with both. New are the planted splits and echoes, the echo with a missing click, the screen for impossible pulse intervals and the count on T-2357's own pairs.

## Limits

- It shows two voices, not that each was named correctly or that the wearer was one of them.
- **Annotators may have marked close pairs more readily than others.** This test cannot see that, and it could still make the surplus.
- The planted splits use the wearer's own loud clicks. Halves with faint clicks would differ more.
- The 1.33 limit comes from all pairs, not from certified ones.
- It does not explain why other years show no surplus. No progress check moves.

**Next test:** sound with two channels or two tags for the joint starts outside 2 March 2015, listened to without knowing the labels, and marked again from scratch.

## Replay

```sh
python3 -I experiments/joint-start-labels/score.py S19A.csv   # output.txt, needs numpy
python3 -I experiments/joint-start-labels/after.py S19A.csv   # after.txt
python3 -I experiments/joint-start-labels/check.py S19A.csv   # check.txt
```

Data: Assayag, Gero, Paradise and Diamant, [S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605…`. Field recordings by the Dominica Sperm Whale Project. No rows are republished. The selection follows T-2357 by @NikitaZhidkov.
