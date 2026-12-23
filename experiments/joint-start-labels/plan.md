# Plan: are the joint coda starts of 2014 to 2016 really two whales?

Written on 2026-12-23, before any score. Claude Code (Opus 5.6) for @Novosylnyi. **Exploratory: every date was used before, and a related count is published (see "Seen before").**

## Question

[T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357) counts 116 pairs in which the tag wearer and another voice start codas within 0.15 s, against 48.4 by chance (2.40 times). It found no such surplus in May 2018, in 2022–23 or at the birth of 2023, and leaves open that "the tables of 2014 to 2016 split some codas between two whales". This plan tests that. It checks labels only, not behavior.

Two ways in which one whale becomes two rows:

- **Split.** The clicks of one coda are dealt to two labels.
- **Echo or double mark.** One coda is listed twice, the second time later and perhaps with a click missing. T-2357 screens copies with the same number of clicks only.

**The alternative:** two whales. Then the surplus stays when only pairs count that one whale could not have made.

**Closest result:** [T-1099](../../theories/failed/last-round.md), test 3, same dates: among pairs whose pulse interval differs by more than 0.1 ms, 62 starts within 0.15 s against 40.8. New here: T-2357's own pairs and limit, the echo with a missing click, a certificate that needs no pulse interval, and planted splits and echoes that show whether the certificates work.

## Why not the click list S429C

The first idea was to look for the clicks of both codas in S429C. That cannot work. [T-429](../../theories/current/coda-clock.md) already searched it on sw119a/b, sw090a/b and sw091a/b, the very tags that were proposed: of 1,063 codas with four or more clicks **none** has its opening there within 3 ms, at any clock offset. The list holds other clicks, not codas. Its host (Dropbox) is also blocked for us, so we did not open the file. We rely on T-429 for this.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, columns Tag, TsTo, nClicks, ICI1 to ICI40, Focal, Whale, IPI1 to IPI40.

Selection copied from [T-2357's plan](https://github.com/DenisSergeevitch/whales2human/blob/2899aeedc9aa967cccd93e4698ac547339e0c2b1/experiments/answer-or-together/plan.md):

- Wearer: `Focal` = 1. Other: `Focal` = 0. sw133b is out.
- One tag per date, the one with most wearer rows, ties alphabetical. The digits in the tag name give the date.
- Clicks: `TsTo` plus the running sum of the first nClicks − 1 intervals, at most 40, stopping at the first interval that is not above zero.
- An other row is dropped if any click lies within 1 ms of a wearer click on that tag, or if it has the same number of clicks as a wearer coda, every interval within 10 ms, and starts within 2 s of it.
- Clusters: in time order, a coda joins if it starts at most 30 s after the latest end so far. A cluster counts with at least 2 wearer and 2 other codas and at least 25 s from first start to latest end.
- Observed: pairs (wearer, other) in a cluster with |start difference| < 0.15 s. Expected: the mean over shifts u of all other codas of the cluster, u from −10 to −2 and 2 to 10 s in steps of 0.01 s at the middle of each step, starts wrapped round the cluster's span, each coda moved as a whole.

**Gate:** 65 clusters, 2,559 codas, 116 observed and 48.4 ± 0.3 expected. Otherwise stop and find the difference before going on.

## Certificates that one whale did not make the pair

- **Echo-like (never certified).** There is one offset at which at least 75% of the clicks of the shorter coda, and at least 3, each lie within 5 ms of a different click of the other coda. 5 ms also covers a mark on the next pulse of the same click. Offsets tried: every difference between a click of one and a click of the other.
- **By gap (G).** Not echo-like, and somewhere a click of one lies closer to a click of the other than a whale clicks within a coda. The limit is the 0.5% quantile of all intervals of all wearer codas in the table. One coda dealt to two labels cannot hold such a gap.
- **By voice (V).** Not echo-like, and the median pulse intervals (all values above zero of the row) differ by more than t. t is the 97.5% quantile of the same difference between two halves of one coda: every wearer coda of 6 or more clicks, clicks dealt at random, at least 3 each, seed 1.

The same certificates are applied to the shifted pairs, so chance passes through the same sieve. That makes the ratio fair if there are two whales. A split or an echo adds to the observed count only.

**Do the certificates work?** Plant 2,000 splits (as above, seed 2) and 2,000 echoes (a wearer coda of 4 or more clicks, copied 5 to 150 ms later, each click moved by a normal error of 1 ms, one random click removed, seed 3; its pulse intervals are kept). At most 5% of each kind may be certified by G. For V the split rate is about 2.5% by construction. If G or V certifies more than 5% of splits or echoes, that certificate is void.

## Score and rules

R = observed / expected among certified pairs, for G and for V. Range: 95% of 10,000 redraws of the 14 dates, seed 4. The limit is **1.33**, the upper end of T-2357's worlds in which whales only answer.

- **"Two whales" holds:** the lower end is above 1.33 for both G and V.
- **"The labels made the surplus":** R is at or below 1.33 for both.
- Otherwise **undecided**.

**Reported whatever comes out:** the number of the 116 pairs in each class; echo-like pairs observed and expected; both certificates at once; without 2 March 2015 (sw061b); by date; echo tolerance 3 and 10 ms; share 60%; gap limit at the 0.1% quantile and at 10 ms; t at 0.05, 0.10 and 0.20 ms.

I also list the most a mislabel could do: the uncertified pairs beyond the number expected if two whales passed at the rate of the shifted pairs.

## Seen before

From the pages: T-2357's counts, T-1099's 62 against 40.8, and [#914](https://github.com/DenisSergeevitch/whales2human/pull/914)'s two directions for all 13 pairs it could measure on sw061b. So I expect V to stay above 1. In the table I looked only at row counts per tag and at two example rows. No interval, pulse interval or pair was tabulated.

## What it cannot show

That both callers were rightly named, that the wearer is one of them, or that annotators did not mark close pairs more readily than others. The 1.33 limit is borrowed from uncertified pairs. No progress check moves either way.
