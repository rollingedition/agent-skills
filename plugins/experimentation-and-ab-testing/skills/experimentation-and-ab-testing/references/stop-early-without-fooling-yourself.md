---
title: "Experimentation and A/B Testing"
chapter: "Stop early without fooling yourself"
chapter_id: stop-early-without-fooling-yourself
book: experimentation-and-ab-testing
edition: 2027.01.3
verified: 2027-01-01
edition_code: V4T2-Q9YD
canonical: https://rollingedition.com/experimentation-and-ab-testing/stop-early-without-fooling-yourself
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Stop early without fooling yourself,” chapter 7 of Experimentation and A/B Testing, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/experimentation-and-ab-testing/stop-early-without-fooling-yourself. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Stop early without fooling yourself

The product lead has asked for a dashboard that shows every running test's p-value each morning, so that a winner can ship the day it appears. Each morning's read is a look at the test, and each look is a chance to stop it. This chapter measures what that does to a test with no change in it, and sets out ways to look that keep the false wins at the level the team chose. Each way is a rule written before the data arrive, and each has a cost that the chapter prints. The last part reads a Bayesian posterior as a probability, and shows that a stopping rule built on it still needs the same care.

## Peeking at an A/A test {#peeking-at-an-a-a-test}

If a team reads a running test every day and stops at the first significant result, how often does it stop on a difference that isn't there? An A/A test answers that question. Both of its arms get the same app, so every significant result in it is a false win.

A test read once, at its planned end, is significant by chance about as often as the level allows, as [chapter 2](#a-a-tests-and-the-level) showed. [Chapter 1](#what-is-still-rough) named the gap that this chapter fills: its own test was read once, after its last day, and nothing yet said what an earlier look would cost. Peeking is checking an experiment's results while it is still running and stopping as soon as they look significant, with a test planned for a single look. Each extra look is another chance to be fooled by noise, so false positives become more common. A test read every day for two weeks gets fourteen such chances, and the question is how far they add up. Peeking is one form of optional stopping, in which the decision to stop depends on what the looks showed. The [Primer on Search Relevance](https://rollingedition.com/primer-on-search-relevance/s/aa-tests-with-peeking) has a section on A/A tests with peeking. This section counts the looks and the share of tests that stop on them, in a run of simulated tests.

Before you read the run, predict two shares. Out of many A/A tests, what share is significant at the end of a fourteen-day test? And what share is significant at any of its fourteen daily looks? Are the two the same, and if they differ, which one is larger?

Simulation starts from the covariance of users' running totals in one run of `aa-split`, the A/A test with no planted change, at 20,000 users per arm. Each simulated test then draws its fourteen daily differences together, from that covariance, as Normal draws. They are drawn together because a user who orders on one day is more likely to order on another, so the days are not independent: a user's fourteen-day orders have a variance of 1.327, against 0.641 for the days' variances added up. The Normal draw is an approximation, close here because with 20,000 users per arm the arms' running means are close to jointly Normal. Simulating every user's orders for every test would take far longer than the example's time budget, so this section uses the shortcut and checks it. The check resamples the run's users 200 times, runs each resample as a full test with both arms drawn from the same pool, and compares those shares with the shortcut's.

Example `peeking-aa` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""Looking at an A/A test every day and stopping at the first "win": the false-win share, against the share at the end.

The two arms have the same app, so every significant result is a false win. The test is Normal paths from the
covariance of the users' running totals in an aa-split run; the shortcut is checked against full-user resamples.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import plans, power, sequential as sq, world

RUNS, N = 2_000, 20_000  # tests, and users per arm
Z = 1.959964             # two-sided 5% critical value of a fixed test

run = world.run_experiment("aa-split")
test = run.days >= 0
orders = run.observed.orders[:, test].astype(float)
cov, means = sq.cumulative_model(orders[run.labels == "control"], orders[run.labels == "treatment"])

truth = plans.load_truth("aa-split")["truth"]["orders_per_user"]["relative"]
print(f"true effect (simulator), relative: {truth:+.1%}")  # no change was planted
print(f"variance of a user's 14-day orders: {orders.sum(axis=1).var():.3f}")
print(f"sum of the 14 daily variances: {orders.var(axis=0).sum():.3f}")

z = sq.peek_aa(cov, N, RUNS, world.stream("example/peeking-aa"))  # tests x 14 daily looks
end = np.abs(z[:, -1]) >= Z
any_day = (np.abs(z) >= Z).any(axis=1)
print(f"false wins at the end, day 14: {sq.share_text(int(end.sum()), RUNS)}")
print(f"false wins at any of 14 daily looks: {sq.share_text(int(any_day.sum()), RUNS)}")

# The shortcut against full-user tests: 200 resamples of this run's users, with each look's sample variances.
check = sq.resample_z(orders, N, 200, world.stream("example/peeking-aa/check"))
check_end = int((np.abs(check[:, -1]) >= Z).sum())
check_any = int((np.abs(check) >= Z).any(axis=1).sum())
print(f"full-user check, false wins at the end, day 14: {sq.share_text(check_end, 200)}")
print(f"full-user check, false wins at any daily look: {sq.share_text(check_any, 200)}")
low, high = power.wilson_interval(check_end, 200)
assert low <= end.mean() <= high  # the shortcut's end share lies within the full-user check's interval
low_any, high_any = power.wilson_interval(check_any, 200)
assert low_any <= any_day.mean() <= high_any  # and so does its any-look share
```

Output:

```text
true effect (simulator), relative: +0.0%
variance of a user's 14-day orders: 1.327
sum of the 14 daily variances: 0.641
false wins at the end, day 14: 93 of 2,000 (4.7%, [3.8%, 5.7%])
false wins at any of 14 daily looks: 382 of 2,000 (19.1%, [17.4%, 20.9%])
full-user check, false wins at the end, day 14: 8 of 200 (4.0%, [2.0%, 7.7%])
full-user check, false wins at any daily look: 43 of 200 (21.5%, [16.4%, 27.7%])
```

Reading every day multiplies the false wins. Read at its planned end, the test flagged 93 of 2,000 (4.7%, [3.8%, 5.7%]) of its A/A tests, close to the level, and read at any of the fourteen daily looks the same tests flagged 382 of 2,000 (19.1%, [17.4%, 20.9%]); the two intervals do not overlap. The simulator planted no change, +0.0%, so every flag is false.

The full-user check gives 8 of 200 (4.0%, [2.0%, 7.7%]) at the end and 43 of 200 (21.5%, [16.4%, 27.7%]) at any daily look. The example asserts that each of the shortcut's two shares lies inside the check's interval. The check has only 200 tests, so its intervals are wide, and the shortcut agrees with full-user tests only to within those intervals.

## Planned looks and alpha spending {#planned-looks-and-alpha-spending}

A team that has to look during a test, but not every day, can fix its looks before the data arrive. Each look is a chance to stop, and the chances add up, so the test has to share its level across the looks. The level, written α (alpha), is the share of false wins the team accepts when nothing has changed. A group-sequential test is a statistical test whose results are read at a few planned times, and that stops early if a reading passes the limit set for it. The limits keep the chance of a false positive, over all the readings together, at the chosen level. Each limit is called a boundary: a critical value that the test statistic has to pass at that look for the test to stop there.

Alpha spending is a rule for experiments whose results are checked more than once: it divides the allowed false positive rate among the checks. Each look uses up a share, so looking early doesn't raise the overall chance of a false positive. The share of the level that a look uses is its spend.

Two spending shapes appear in the simulation, and they differ in how much they leave for the end. O'Brien-Fleming-type spending is a rule for sharing out a test's false positive rate when results are checked several times. It makes early stopping hard and keeps most of the rate for the final look, which stays close to an ordinary test.

Pocock-type spending is a rule for dividing a test's false positive rate among several checks of its results. It sets a similar bar at every look, so stopping early is easier, but the final look is stricter than an ordinary test.

The spend at each look comes from the Lan–DeMets spending function of each type, written in the book's `sequential` module as `spent`. Simulation then finds the boundaries: Normal statistics are drawn with the correlation that the planned looks have in the A/A run, and each look's boundary is the value at which the share of draws that have crossed by then equals the spend allowed by then.

Three planned looks are read. Their information, the share of the test's final precision that each look carries, is 0.381, 0.650, 1.000. These shares are larger than the days' own shares of the test, 0.214, 0.429, 1.000, because a user's orders are correlated across days, as [the first section](#peeking-at-an-a-a-test) printed, so the later days add less precision than the early ones. The O'Brien-Fleming-type boundaries are 3.193, 2.451, 2.021, in the order of the looks. The Pocock-type boundaries are 2.243, 2.331, 2.302. The O'Brien-Fleming-type boundary at the first look is high, so an early look has to show a very large statistic to stop, and the last one is close to the 1.96 that a fixed test uses. The Pocock-type boundaries stay near one another, and each one is lower than the O'Brien-Fleming-type boundary at the first look.

Example `group-sequential` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""A test read at three planned looks, with alpha spent across them: boundaries, false wins, power and stopping days.

The looks are days 3, 6 and 14, chosen from the test's information so that they sit near one third, two thirds and
the end. Each look's spend comes from a spending function (`sequential.spent`), and simulation finds the boundary that
spends it (`sequential.boundaries`). Paths are Normal, as in peeking-aa.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import sequential as sq, world

RUNS, N, EFFECT = 2_000, 25_000, 0.05   # tests, users per arm, and the planted relative effect (chapter 4's MDE)
LOOK_DAYS = (3, 6, 14)                  # planned looks, 1-based days
looks = [day - 1 for day in LOOK_DAYS]

run = world.run_experiment("aa-split")  # the covariance of users' running totals comes from a simulated arm
test = run.days >= 0
orders = run.observed.orders[:, test].astype(float)
cov, means = sq.cumulative_model(orders[run.labels == "control"], orders[run.labels == "treatment"])
info, corr = sq.information_fractions(cov, means, looks), sq.look_corr(cov, looks)

print(f"users per arm: {N:,}")
print("information at each look, share of the last: " + ", ".join(f"{t:.3f}" for t in info))
print("information at each look if every day added the same, share of the last: " + ", ".join(f"{d / 14:.3f}" for d in LOOK_DAYS))
obf = sq.boundaries(corr, info, "obrien-fleming")
pocock = sq.boundaries(corr, info, "pocock")
print("boundary, O'Brien-Fleming-type spending: " + ", ".join(f"{c:.3f}" for c in obf))
print("boundary, Pocock-type spending: " + ", ".join(f"{c:.3f}" for c in pocock))
print(f"boundary at the last look, O'Brien-Fleming-type: {obf[-1]:.3f}")

rng = world.stream("example/group-sequential")
aa = sq.peek_aa(cov, N, RUNS, rng)[:, looks]
first_aa = sq.first_look(np.abs(aa) >= obf)
print("true effect (simulator), relative, A/A: +0.0%")
print(f"false wins, any of 3 looks, spending: {sq.share_text(int((first_aa >= 0).sum()), RUNS)}")

alt = sq.peek_aa(cov, N, RUNS, rng, effect=EFFECT, means=means)  # days 1 to 14 for the fixed test
first = sq.first_look(np.abs(alt[:, looks]) >= obf)
print(f"true effect (simulator), relative, power runs: +{EFFECT:.1%}")
print(f"power, any of 3 looks: {sq.share_text(int((first >= 0).sum()), RUNS)}")
print(f"power, fixed test at day 14: {sq.share_text(int((np.abs(alt[:, -1]) >= 1.96).sum()), RUNS)}")
print(f"stopping day, runs that stop early or at day 14: {sq.mean_text(sq.stopping_day(first, looks, 14))}")

se_rel = np.sqrt(2 * cov[-1, -1] / N) / means[-1]   # the end-of-test standard error, relative to control's mean
print(f"half-width at day 14, relative, last planned look's boundary: +/-{obf[-1] * se_rel:.3f} (n = {N:,} per arm)")
print(f"half-width at day 14, relative, fixed test: +/-{1.96 * se_rel:.3f} (n = {N:,} per arm)")
```

Output:

```text
users per arm: 25,000
information at each look, share of the last: 0.381, 0.650, 1.000
information at each look if every day added the same, share of the last: 0.214, 0.429, 1.000
boundary, O'Brien-Fleming-type spending: 3.193, 2.451, 2.021
boundary, Pocock-type spending: 2.243, 2.331, 2.302
boundary at the last look, O'Brien-Fleming-type: 2.021
true effect (simulator), relative, A/A: +0.0%
false wins, any of 3 looks, spending: 88 of 2,000 (4.4%, [3.6%, 5.4%])
true effect (simulator), relative, power runs: +5.0%
power, any of 3 looks: 1,639 of 2,000 (82.0%, [80.2%, 83.6%])
power, fixed test at day 14: 1,648 of 2,000 (82.4%, [80.7%, 84.0%])
stopping day, runs that stop early or at day 14: 10.0 (n = 2,000, 95% interval [9.8, 10.2])
half-width at day 14, relative, last planned look's boundary: +/-0.035 (n = 25,000 per arm)
half-width at day 14, relative, fixed test: +/-0.034 (n = 25,000 per arm)
```

The spending keeps the level. On A/A tests, with no change planted, the three looks flagged 88 of 2,000 (4.4%, [3.6%, 5.4%]), and the level lies inside its interval. The power runs, which plant a 5% effect, are reported in [what each rule costs](#what-each-rule-costs), next to the mixture test.

## Always-valid tests {#always-valid-tests}

Planned looks fix the looks in advance. A team that wants to read on any day, including days that it did not plan, needs a guarantee that holds whatever days it picks. Johari and colleagues' work on always-valid inference (2022), in its [arXiv version](https://arxiv.org/abs/1512.04922), gives a p-value with such a guarantee. An always-valid p-value is a p-value that stays correct however often you look at a running test and whenever you stop. If there's no real effect, the chance that it ever falls to 0.05 or below is at most 5%. The same holds at any level s: if the change does nothing, then for any day on which the reader stops, the chance that the p-value has fallen to s or lower is at most s. That covers a day chosen because the p-value looks good, which is the case a dashboard creates.

The condition matters. When the change does have an effect, the p-value is meant to fall, and the guarantee puts no limit on how often it does. How often it falls far enough to stop the test is the test's power, which [what each rule costs](#what-each-rule-costs) prints.

The first test here is the mixture sequential probability ratio test, mSPRT. At each day it takes the likelihood of the data under a relative effect, divides it by the likelihood under no effect, and averages that ratio over a Normal prior on the effect. The prior is centred on no effect and scaled to 5.0%, the size of the planned effect. The test rejects when the averaged ratio reaches one over α. Johari and colleagues write the averaged ratio as an integral over the prior. The computation runs on the test's running totals, with the same covariance as [the first section](#peeking-at-an-a-a-test) uses.

The second is a confidence sequence, the interval version of the same idea. Its limits cover the true effect, zero or not, at every look at once, with the chance the level allows. [Howard and colleagues (2021)](https://doi.org/10.1214/20-AOS1991) give the normal-mixture form of this interval for a mean with a known spread, and they call the normal mixture "preferable in many practical situations". The price of covering every look is width. A confidence sequence is wider at the planned end than the fixed interval that a team reading once would report, and [what each rule costs](#what-each-rule-costs) prints by how much.

Example `msprt` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""An always-valid test: a mixture likelihood ratio read at every day, and its confidence sequence.

The ratio mixes the relative effect over a Normal prior with scale TAU, the planned 5% effect. Reading it on every day
and stopping at the first day it reaches 20 (1 / 0.05) keeps the chance of a false win under 5%, however often it is
read, by Ville's inequality. Paths are Normal, as in peeking-aa.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import sequential as sq, world

RUNS, N, EFFECT, TAU = 2_000, 25_000, 0.05, 0.05   # tests, users per arm, planted effect, prior scale (relative)
THRESHOLD = np.log(1 / 0.05)                        # reject when the mixture ratio reaches 1 / alpha
TAUS = (0.02, 0.03, 0.05, 0.08)                     # prior scales tried, relative

run = world.run_experiment("aa-split")  # the covariance of users' running totals comes from a simulated arm
test = run.days >= 0
orders = run.observed.orders[:, test].astype(float)
cov, means = sq.cumulative_model(orders[run.labels == "control"], orders[run.labels == "treatment"])

rng = world.stream("example/msprt")
logl_aa = sq.log_mixture_lr(cov, means, N, sq.differences(cov, N, RUNS, rng), TAU)
false_wins = (logl_aa >= THRESHOLD).any(axis=1)
print(f"mixture prior scale (tau), relative: {TAU:.1%}")
print("true effect (simulator), relative, A/A: +0.0%")
print(f"false wins, any of 14 daily looks: {sq.share_text(int(false_wins.sum()), RUNS)}")

alt = sq.differences(cov, N, RUNS, rng, effect=EFFECT, means=means)
logl = sq.log_mixture_lr(cov, means, N, alt, TAU)
detected = (logl >= THRESHOLD).any(axis=1)
print(f"true effect (simulator), relative, power runs: +{EFFECT:.1%}")
print(f"detected, any of 14 daily looks: {sq.share_text(int(detected.sum()), RUNS)}")
stop = np.argmax(logl >= THRESHOLD, axis=1) + 1  # first day at the threshold; argmax is 0 where none is
stop = np.where(detected, stop, 14)
print(f"stopping day, runs that stop early or at day 14: {sq.mean_text(stop)}")
sweep = [(sq.log_mixture_lr(cov, means, N, alt, tau) >= THRESHOLD).any(axis=1) for tau in TAUS]
print("prior scales tried (tau), relative: " + ", ".join(f"{tau:.1%}" for tau in TAUS))
print(f"detected at each prior scale tried, share and 95% interval: {sq.share_intervals_text([int(d.sum()) for d in sweep], RUNS)}; n = {RUNS:,} runs each")
print(f"z the mixture needs at day 14, at the prior scale used: {sq.mixture_z_boundary(cov, means, N, TAU, 14):.2f}")

low, high = sq.confidence_sequence(cov, means, N, alt, TAU)
print(f"half-width of the confidence sequence at day 14, relative: +/-{(high[:, -1] - low[:, -1]).mean() / 2:.3f} "
      f"(mean over {RUNS:,} runs, n = {N:,} per arm)")
```

Output:

```text
mixture prior scale (tau), relative: 5.0%
true effect (simulator), relative, A/A: +0.0%
false wins, any of 14 daily looks: 16 of 2,000 (0.8%, [0.5%, 1.3%])
true effect (simulator), relative, power runs: +5.0%
detected, any of 14 daily looks: 1,049 of 2,000 (52.4%, [50.3%, 54.6%])
stopping day, runs that stop early or at day 14: 10.3 (n = 2,000, 95% interval [10.1, 10.5])
prior scales tried (tau), relative: 2.0%, 3.0%, 5.0%, 8.0%
detected at each prior scale tried, share and 95% interval: 31.9% [29.9%, 34.0%], 46.6% [44.4%, 48.8%], 52.4% [50.3%, 54.6%], 50.9% [48.8%, 53.1%]; n = 2,000 runs each
z the mixture needs at day 14, at the prior scale used: 3.04
half-width of the confidence sequence at day 14, relative: +/-0.053 (mean over 2,000 runs, n = 25,000 per arm)
```

The mixture stays under the level on A/A tests: it flagged 16 of 2,000 (0.8%, [0.5%, 1.3%]), and its interval lies entirely under the level. The bound the mixture keeps holds for a test with no effect that is read at every moment, and fourteen daily looks use only part of it, so its share falls short of the level. The same prior drives the detection share on the runs with the planned effect, and the next section sets that share beside the other rules.

## What each rule costs {#what-each-rule-costs}

A rule's false-win share is one cost. Three others matter to a team choosing a rule: how often it detects a real effect of the size the team planned for, how wide its interval is at the planned end, and when, on average, it stops once it does stop. The size comes from [chapter 4](#sample-size-by-formula). The free-delivery test plans 50,000 users, so each arm has half of them. The simulation uses 25,000 users per arm, for a true effect of +5.0%.

- The fixed test, read once at day 14, detects 1,648 of 2,000 (82.4%, [80.7%, 84.0%]) of the runs. Its half-width at day 14 is +/-0.034 (n = 25,000 per arm), as a relative effect, and it stops at its end by design.
- The [planned looks](#planned-looks-and-alpha-spending) detect 1,639 of 2,000 (82.0%, [80.2%, 83.6%]). Their half-width at day 14, with the last look's boundary, 2.021, in place of 1.96, is +/-0.035 (n = 25,000 per arm), as a relative effect. Their mean stopping day is 10.0 (n = 2,000, 95% interval [9.8, 10.2]).
- The [mixture](#always-valid-tests) detects 1,049 of 2,000 (52.4%, [50.3%, 54.6%]) of the runs. Its confidence sequence has a half-width at day 14 of +/-0.053 (mean over 2,000 runs, n = 25,000 per arm), as a relative effect, and its mean stopping day is 10.3 (n = 2,000, 95% interval [10.1, 10.5]).

The planned looks give up little power for their early looks. Their detection share and the fixed test's have intervals that overlap. The mixture's share is lower, and its interval lies wholly under theirs. Its width at day 14 is wider than the fixed test's, too. Across the prior scales tried, 2.0%, 3.0%, 5.0%, 8.0%, the mixture detects 31.9% [29.9%, 34.0%], 46.6% [44.4%, 48.8%], 52.4% [50.3%, 54.6%], 50.9% [48.8%, 53.1%]; n = 2,000 runs each, so its lower power is not a matter of tuning the prior. On the runs with the planned effect, counting a run that never stops as day 14, the mean stopping days of the two rules have intervals that overlap, so on these runs they stop on about the same day. At day 14 the mixture needs a z of 3.04, where the planned looks' last boundary is 2.021, and that gap is the price of being free to read on any day.

This is the cost of being able to look at any time: lower power, and a wider interval at the planned end, for a share of false wins that is under the level in this run. [Chapter 6's adjustment](#adjust-with-cuped) can pay back part of that width, because it narrows the spread that the intervals here are built from.

## Replaying real series {#replaying-real-series}

A simulated test has a truth, and a real archive doesn't. A team needs to know what these rules do to tests that real apps ran. The ASOS Digital Experiments Dataset, which [chapter 4](#variances-from-real-metrics) used for its variances, holds checkpointed series of real experiments that ASOS.com ran, one series for each variant and metric. This section reads those series three ways.

Each series is read at its own checkpoints. The peeking rule flags it at the first checkpoint where a fixed two-sided test is significant at the level. The planned looks read three checkpoints, nearest to one third, two thirds and the end of the series' count, with [O'Brien-Fleming-type boundaries](#planned-looks-and-alpha-spending). [The mixture](#always-valid-tests) reads every checkpoint. Its prior scale is a tenth of the control's standard deviation at the series' first checkpoint, so no read uses data from a later one. The planned looks' boundaries are those for looks at exactly one third and two thirds of the count, so they are approximate for a series whose checkpoints fall elsewhere. Not every series can be read this way. Three conditions skip a series: one whose treatment count falls from one checkpoint to the next, which a running count should never do, one with a missing variance at some checkpoint, and one with fewer than three distinct looks. Each skip is counted.

Example `asos-three-ways` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""The ASOS Digital Experiments series read three ways: at every checkpoint, at three planned looks, and always-valid.

Each series is read at its own checkpoints (cumulative counts and means), and the rule flags it at the first checkpoint
that crosses. Series whose treatment count falls, or that lack a variance, are skipped and counted. The figure shows
one series that the peeking rule flags and the final test does not.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import power, sequential as sq
from lib.figures import ACCENT, INK, MUTED, new_figure, save

raw = power.load_asos()
rows, skipped = sq.replay_asos(raw)
print(f"series in the archive: {len(power.asos_final(raw))}")
print(f"series used: {len(rows)}")
print(f"experiments behind the series used: {rows.experiment_id.nunique()}")
for reason, count in skipped.items():
    print(f"series skipped, {reason}: {count}")

rules = {"peeking, every checkpoint": "peek", "three planned looks": "planned", "always-valid mixture": "msprt"}
for label, col in rules.items():
    flagged = rows[col].notna()
    print(f"flagged by {label}: {flagged.sum()} of {len(rows)} ({flagged.mean():.1%}); "
          f"median day of the first flag: {rows.loc[flagged, col].median():.1f}")
print(f"flagged by the final test alone: {int(rows.end.sum())} of {len(rows)} ({rows.end.mean():.1%})")

# The figure: the first series, by ID, that peeking flags and the final test does not.
pick = rows[rows.peek.notna() & (rows.end == 0)].iloc[0]
key = (pick.experiment_id, pick.variant_id, pick.metric_id)
time, z, logl = sq.asos_series_path(raw, key)
print(f"figure series: experiment {pick.experiment_id}, variant {pick.variant_id}, metric {pick.metric_id}")
print(f"figure series, highest mixture ratio: {np.exp(logl).max():.1f}")
fig, (top, bottom) = new_figure(rows=2)
top.plot(time, z, color=ACCENT, label="z-statistic at each checkpoint")
top.axhline(1.96, color=MUTED, linestyle="--", label="fixed 5% test")
top.axhline(-1.96, color=MUTED, linestyle="--")
top.set_ylabel("z")
top.legend(loc="upper left")
bottom.plot(time, np.exp(logl), color=INK, label="mixture likelihood ratio")
bottom.axhline(20, color=MUTED, linestyle="--", label="reject at 1/α = 20")
bottom.set_ylabel("ratio")
bottom.set_yscale("log")
bottom.set_xlabel("days since the test started")
bottom.legend(loc="upper left")
save(fig, "asos-series-and-sequence")
```

Output:

```text
series in the archive: 396
series used: 330
experiments behind the series used: 72
series skipped, treatment count falls: 8
series skipped, missing variance: 34
series skipped, fewer than three looks: 24
flagged by peeking, every checkpoint: 208 of 330 (63.0%); median day of the first flag: 6.0
flagged by three planned looks: 100 of 330 (30.3%); median day of the first flag: 35.0
flagged by always-valid mixture: 67 of 330 (20.3%); median day of the first flag: 7.5
flagged by the final test alone: 92 of 330 (27.9%)
figure series: experiment 036afc, variant 2, metric 1
figure series, highest mixture ratio: 0.6
figure: figures/asos-series-and-sequence.svg
```

The archive holds 396 series, and 330 of them are used. They come from 72 experiments, and series from one experiment share its users and its control, so the counts below are of series, not of independent tests. The skips remove the rest:

- 8, with a treatment count that falls;
- 34, with a missing variance;
- 24, with fewer than three looks.

Peeking at every checkpoint flags far more series than any other rule. Among the series used, the rules flag these:

- peeking, at any checkpoint: 208 of 330 (63.0%); median day of the first flag: 6.0;
- the planned looks: 100 of 330 (30.3%); median day of the first flag: 35.0;
- the always-valid mixture: 67 of 330 (20.3%); median day of the first flag: 7.5.

Read once, at its end, the final test flagged 92 of 330 (27.9%).

The mixture flags fewer series than the final test read alone. The rules differ in their looks and in their cut-offs, and one archive can't say which difference causes that. The archive has no truth, so these counts don't say which flags are real.

Figure 7.1 draws one of these series: the first, by ID, that peeking flags and the final test does not. The upper panel plots its z-statistic at each checkpoint, between the two lines of a fixed 5% test. The lower panel plots its mixture ratio on a log scale, against the reject line. Read the upper panel as the peeking rule reads it, and the lower as the mixture reads it. The series is experiment 036afc, variant 2, metric 1, picked by ID, not as typical. Its mixture ratio rises to 0.6 at most, under the reject line at one over α, so the mixture never flags it.

*Figure 7.1. One ASOS series: its z-statistic at each checkpoint, and its mixture ratio against the reject line.*

![One ASOS series crosses the fixed 5% lines at some checkpoint and ends inside them, and its mixture ratio stays under the reject line, at one over alpha, which is 20](https://rollingedition.ai/books/experimentation-and-ab-testing/2027.01.3/figures/asos-series-and-sequence.svg)

## Reading the odds {#reading-the-odds}

A p-value answers a question about a fixed threshold: how often would a test with no effect give a gap this large? The question changes: how likely is the treatment to be the better arm? A Bayesian posterior answers that question directly, once a prior is written down.

The posterior is what a Bayesian analysis concludes about an unknown quantity after seeing the data. It is a probability distribution that combines the prior, what was believed beforehand, with the evidence. For a share of users, such as the share who ordered, the prior is a Beta distribution. The uniform prior is a Beta distribution with both parameters set to one. After some users order out of the users in an arm, the posterior is again a Beta distribution, with the orders added to the first parameter and the users who did not order added to the second. [Russo and colleagues (2018)](https://arxiv.org/abs/1707.02038), in their tutorial on Thompson sampling, describe this beta posterior for a success probability. The tutorial is about bandits, which [chapter 8](#bandits-against-a-fixed-split) takes up, and this section uses only the posterior. Chapter 8's bandit draws from the same Beta posterior.

From the two arms' posteriors, the difference of the shares is drawn, and three things are read from those draws. The first is an interval for the difference. The second is a probability. Chance to beat control is the probability, given the data and a prior belief, that the treatment in an experiment is better than the control. It comes from a Bayesian analysis, and a p-value doesn't measure it. Here it is the posterior probability that the treatment's share is higher than control's.

The third is what a wrong choice would cost. Expected loss, in a Bayesian test, is the average amount by which the chosen version would turn out worse than the other, given the data and a prior belief. Where the chosen version is the better one, the loss counts as zero. Here the choice is the treatment, and the average is taken over the posterior's draws.

The run uses `reorder-button`, the test from chapter 1, and the share of users who ordered, the same metric that [chapter 5](#kinds-of-metric) printed with its frequentist interval.

The split is checked first, as [chapter 3](#check-the-split) taught. A sample-ratio mismatch (SRM) is a split whose counts differ from the planned shares by more than chance allows, and the SRM p-value is printed before any estimate, with an assertion that it is at least 0.001.

Example `beta-binomial` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""A Beta-binomial posterior for the share of users who order on reorder-button, beside the normal-approximation interval.

Each arm's share has a uniform Beta prior, so its posterior is Beta(1 + ordered, 1 + not ordered). The difference of the
two posteriors is drawn, and read as an interval, a chance to beat control and an expected loss.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
from dataclasses import replace

import numpy as np

from lib import assign, bayes, metrics, plans, stats, world

run = world.run_experiment("reorder-button")
test = run.days >= 0
window = replace(run.observed, orders=run.observed.orders[:, test])
ordered = metrics.user_sums(window, "orders", ["control", "treatment"])
ordered = {arm: (values > 0).astype(float) for arm, values in ordered.items()}  # one 0/1 per user: ordered in the test
counts = [len(ordered["control"]), len(ordered["treatment"])]
srm_chi2, srm_p = assign.srm_chi_square(counts, [0.5, 0.5])
print(f"split check (SRM), p: {srm_p:.3f}")
assert srm_p >= 0.001  # the assigned split matches the plan, so the arms are compared as randomised
print(f"n: {counts[0]:,} control, {counts[1]:,} treatment")

rng = world.stream("example/beta-binomial")
control = bayes.beta_draws(bayes.beta_posterior(ordered["control"].sum(), counts[0]), rng)
treated = bayes.beta_draws(bayes.beta_posterior(ordered["treatment"].sum(), counts[1]), rng)
est = stats.difference(ordered["control"], ordered["treatment"])  # treatment minus control, normal approximation
truth = world.expected_difference("reorder-button", "users_ordering")
print(f"true effect (simulator), absolute: {truth:+.3f} share of users")
print(f"control share: {ordered['control'].mean():.3f}; treatment share: {ordered['treatment'].mean():.3f}")
print(f"difference, normal approximation: {est.diff:+.3f}, 95% interval [{est.low:.3f}, {est.high:.3f}]")
low, high = bayes.interval(treated - control)
print(f"difference, posterior: {np.mean(treated - control):+.3f}, 95% interval [{low:.3f}, {high:.3f}]")
print(f"chance the treatment beats control: {bayes.chance_to_beat(treated, control):.3f}")
loss = bayes.expected_loss(treated, control)
print(f"expected loss of choosing the treatment, users per 100,000: {100_000 * loss:.2f}")
```

Output:

```text
split check (SRM), p: 0.379
n: 19,912 control, 20,088 treatment
true effect (simulator), absolute: +0.009 share of users
control share: 0.319; treatment share: 0.333
difference, normal approximation: +0.013, 95% interval [0.004, 0.023]
difference, posterior: +0.013, 95% interval [0.004, 0.023]
chance the treatment beats control: 0.998
expected loss of choosing the treatment, users per 100,000: 0.28
```

The split's p-value is 0.379, and the two arms hold 19,912 control, 20,088 treatment users. The true effect on this metric is +0.009 share of users.

The two readings of the difference agree at this size: +0.013, 95% interval [0.004, 0.023] from the normal approximation, and +0.013, 95% interval [0.004, 0.023] from the posterior, with the same interval to the printed digits.

The chance the treatment beats control is 0.998, and the expected loss of choosing the treatment is 0.28 users per 100,000. The loss is small because the posterior puts little weight on control being the better arm.

A chance of this size reads as a probability, given the prior and the data. It is not a level, and it does not tell a team when to stop. This section makes no decision from it. [Chapter 8](#test-many-metrics-and-variants) returns to the button's readout, with its guardrails.

## A prior from many tests {#a-prior-from-many-tests}

A single test's effect is noisy, and a team that has run many tests has a record of effects that one estimate can borrow from. The Upworthy archive, which [chapter 3](#a-mismatch-in-real-data) introduced, holds 4,873 tests with two or more arms, of which 127 have exactly two, each run on packages and reporting the clicks and impressions of each arm. Chapter 3 flagged 753 of them for an uneven split, and this section drops those flagged tests.

Each test contributes one contrast, its second arm by position minus its first, in click-through rate, and a test's other arms are not used. Position is not chosen by result, so the contrast is not picked because it did well. The archive has no control arm, so each effect is a difference between two packages. The contrast also rests on the equal split that chapter 3 assumed, an assumption of this book, since the archive does not state the impressions it meant to give each arm. The archive's team advises against cause-and-effect research on the window from June 2013 to January 2014, and says, "we discourage people from doing statistical research about cause and effect from this portion of the Archive." Only the flagged tests are dropped, so unflagged tests from that window stay in the prior.

A normal prior is fitted to the contrasts by the method of moments, which matches its mean and spread to the contrasts and their standard errors. Each test's raw effect is then pulled toward the prior mean, by an amount set by its own standard error. A test with a large standard error moves further, because its own number tells less about its effect. The pulled value is the posterior mean, and the pull is called shrinkage.

Example `upworthy-prior` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""A prior for test effects from the Upworthy tests the flags left in, and the shrinkage it gives the largest raw effects.

Each test contributes one contrast: its second arm's click-through rate minus its first arm's, by position; a test's other arms are not used. Tests with
an uneven impressions split (p < 0.001) are dropped first. The prior is Normal, fitted by the method of moments, and
each test's raw effect is pulled toward it by its own standard error. Effects are in percentage points; tests are named
by ID only.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import archives, bayes, sequential as sq

df = archives.load_upworthy()
c = bayes.upworthy_contrasts(df)
keep = ~c["flagged"]
effect, se, ids = 100 * c["effect"][keep], 100 * c["se"][keep], c["test_id"][keep]  # percentage points
print(f"tests with two or more arms: {len(c['test_id']):,}")
print(f"tests with exactly two arms: {int((df.groupby('test_id').arm_index.nunique() == 2).sum()):,}")
print(f"flagged for an uneven split, p < 0.001, dropped: {int(c['flagged'].sum()):,}")
print(f"tests used for the prior: {len(effect):,}")

mu, tau2 = bayes.fit_normal_prior(effect, se)
print(f"prior mean, points of click-through rate: {mu:+.2f}")
print(f"prior spread (SD), points: {np.sqrt(tau2):.2f}")
median_se = float(np.median(se))
print(f"median standard error of a test's contrast, points: {median_se:.2f}")
print(f"weight on a test's own estimate, median standard error: {tau2 / (tau2 + median_se**2):.2f}")

shrunk = bayes.shrink(effect, se, mu, tau2)
order = np.lexsort((ids, -effect))  # largest raw effect first; ties by test ID
for i in order[:10]:
    print(f"test {ids[i]}: raw {effect[i]:+.2f}, shrunk {shrunk[i]:+.2f}")

top = order[: int(np.ceil(0.01 * len(effect)))]
print(f"raw minus shrunk, top 1%, points: {sq.mean_text(effect[top] - shrunk[top], places=2)}")
```

Output:

```text
tests with two or more arms: 4,873
tests with exactly two arms: 127
flagged for an uneven split, p < 0.001, dropped: 753
tests used for the prior: 4,120
prior mean, points of click-through rate: -0.04
prior spread (SD), points: 0.50
median standard error of a test's contrast, points: 0.27
weight on a test's own estimate, median standard error: 0.77
test 530e906bff24f84145000005: raw +4.57, shrunk +1.99
test 534beea75d4dbe6254000005: raw +3.81, shrunk +1.65
test 535fb34f20efd9acae000033: raw +3.64, shrunk +1.20
test 5356b47475478fe7b1000004: raw +3.30, shrunk +1.58
test 5310d54c10a5f2d06c000062: raw +2.62, shrunk +1.46
test 51df137041a9d49920000ff8: raw +2.57, shrunk +1.10
test 51d714de97c77c10a500563b: raw +2.42, shrunk +1.08
test 5329fee28bf2b360b5000012: raw +2.32, shrunk +0.85
test 533335b8c3a942959300001b: raw +2.10, shrunk +1.25
test 51ddc3d2853e745ddb00034d: raw +2.07, shrunk +1.10
raw minus shrunk, top 1%, points: 0.94 (n = 42, 95% interval [0.78, 1.10])
```

The prior's mean is -0.04 points of click-through rate, and its spread is 0.50 points. The mean is a little below zero, so the first arm by position tends to do slightly better; the archive doesn't say why. The median standard error of a test's contrast is 0.27 points. A test at the median standard error keeps 0.77 of its distance from the prior mean, and a noisier test keeps less.

Shrinkage matters most for the largest raw effects. The winner's curse is the tendency of the best of many measured results to look better than it is, because the one that came out on top was probably also helped by luck. Measured again on new data, it usually drops. Among many tests, the largest raw effects are, on average, too large, since a large raw effect is often one whose noise was also large. This is the exaggeration that [chapter 4](#underpowered-tests-exaggerate) measured as a type M error among significant results, seen here at the top of a ranking. The archive has no truth, so the run cannot show that the shrunken values are closer to the truth. It shows how far the prior pulls the top of the list. The output lists the ten largest raw effects beside their shrunken values, by test ID only. The mean pull on the top 1% of tests is 0.94 (n = 42, 95% interval [0.78, 1.10]) points.

## Stopping at a 95% chance {#stopping-at-95-percent-chance}

A team that has read a posterior may think a Bayesian rule can be read every day without the cost of looks. Consider a rule that stops a test when the [chance to beat control](#reading-the-odds) passes 95%. The posterior is right about the data it has, but a rule that stops on it still stops at the first look that passes. [Sanborn and Hills (2014)](https://doi.org/10.3758/s13423-013-0518-9) put this in their abstract: "the Bayesian interpretation remains correct regardless of the stopping rule used, the choice of stopping rule can, in some situations, greatly increase the chance of experimenters finding evidence in the direction they desire." Their setting is psychology experiments, and this book does not replicate their result. It measures the same question on the A/A tests here.

A flat prior, one that gives every effect the same weight, is used, so the difference's posterior is Normal, and the chance to beat control is the normal distribution's value at the test's z-statistic. At a single look, the rule passing 95% is a one-sided test at the level: it counts only the treatment's gains, while the p-value rule counts both directions. The z-statistics come from the same simulated paths as [the first section](#peeking-at-an-a-a-test), so the two rules read exactly the same data.

Example `bayesian-peeking` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""Stopping an A/A test when the chance to beat control passes 95%: the false-win share, on the paths of peeking-aa.

With a flat prior the difference's posterior is Normal, so the chance to beat control is the normal CDF of the
z-statistic. The paths are the same as peeking-aa's (same stream, same covariance, same size), so the two rules read
the same data. The last line is the paired comparison of the two rules on those paths, the one the prose rests on.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np
from scipy.stats import binomtest

from lib import bayes, sequential as sq, world

RUNS, N = 2_000, 20_000  # the same tests as peeking-aa
Z = 1.959964

run = world.run_experiment("aa-split")  # the same covariance as peeking-aa
test = run.days >= 0
orders = run.observed.orders[:, test].astype(float)
cov, means = sq.cumulative_model(orders[run.labels == "control"], orders[run.labels == "treatment"])

z = sq.peek_aa(cov, N, RUNS, world.stream("example/peeking-aa"))  # identical to peeking-aa's paths
chance = bayes.chance_to_beat_normal(z)
chance_any, p_any = (chance >= 0.95).any(axis=1), (np.abs(z) >= Z).any(axis=1)
print("true effect (simulator), relative: +0.0%")
print(f"stopped at a chance of 95%, day 14 only: {sq.share_text(int((chance[:, -1] >= 0.95).sum()), RUNS)}")
print(f"stopped at a chance of 95%, any of 14 daily looks: {sq.share_text(int(chance_any.sum()), RUNS)}")
print(f"two-sided p < 0.05 at any of 14 daily looks, same paths: {sq.share_text(int(p_any.sum()), RUNS)}")
b, c = int((chance_any & ~p_any).sum()), int((p_any & ~chance_any).sum())
print(f"same paths, stopped by the chance rule only: {b:,} of {RUNS:,}")
print(f"same paths, stopped by the p-value rule only: {c:,} of {RUNS:,}")
print(f"paired test on the tests only one rule stops, p (exact binomial): {binomtest(b, b + c, 0.5).pvalue:.3f}")
```

Output:

```text
true effect (simulator), relative: +0.0%
stopped at a chance of 95%, day 14 only: 103 of 2,000 (5.1%, [4.3%, 6.2%])
stopped at a chance of 95%, any of 14 daily looks: 341 of 2,000 (17.1%, [15.5%, 18.8%])
two-sided p < 0.05 at any of 14 daily looks, same paths: 382 of 2,000 (19.1%, [17.4%, 20.9%])
same paths, stopped by the chance rule only: 142 of 2,000
same paths, stopped by the p-value rule only: 183 of 2,000
paired test on the tests only one rule stops, p (exact binomial): 0.026
```

Read once at day 14, the chance rule stops 103 of 2,000 (5.1%, [4.3%, 6.2%]) of the A/A tests, about the level. Read every day, it stops 341 of 2,000 (17.1%, [15.5%, 18.8%]). The true effect is +0.0%, so every stop is a false win. On the same paths the two-sided p-value rule stops 382 of 2,000 (19.1%, [17.4%, 20.9%]).

Because the two rules read the same tests, they are compared on the tests that only one of them stops: 142 of 2,000 by the chance rule alone and 183 of 2,000 by the p-value rule alone, with a paired p of 0.026. So on these paths the p-value rule stops a little more often, because it counts gains and losses at 1.96 while the chance rule counts gains alone at 1.645. That gap is small beside the jump from one look to fourteen, and a posterior read every day stops on A/A tests too.

## When a dashboard stops a test {#when-a-dashboard-stops-a-test}

The product lead's dashboard reads each running test every morning, and marks a test as a win at its first flag. That is the peeking of [the first section](#peeking-at-an-a-a-test) at production scale: each morning is a look, and the first flag ends the test. The earlier sections give the shares that such a dashboard would produce on A/A tests, one for a p-value read every day and one for a Bayesian threshold read every day.

Such a dashboard fails in three ways. A flag reads as a finding, though on an A/A test it is a false win. A test stopped at its first flag stops on its largest raw effect, which [shrinkage](#a-prior-from-many-tests) pulls back. And the p-value on the screen is quoted at a level that holds for one look, while the dashboard reads it every morning.

The fix is in the rule, and the dashboard can stay. The product lead can keep the morning view if it shows each test's state against the rule that the team wrote before the test began. A test stops when its rule says so, at a planned look or on an always-valid test's bound, and the morning view shows where it stands.

## Decisions on stopping {#decisions-on-stopping}

- Write the rule into the plan before the test starts, with its looks and their boundaries, or its always-valid bound. [Chapter 10's readout](#the-readout) reads the test once, after its last day, unless the plan names planned looks, and it keeps that rule.
- With planned looks, share the level across them with an O'Brien-Fleming-type or a Pocock-type spending, and find the boundaries from the test's own correlation, as `group-sequential` does.
- For reads on any day, use an always-valid test. Accept its lower power and its wider interval at the planned end, and take the cost from [what each rule costs](#what-each-rule-costs).
- Read a posterior as the chance that the treatment is better, with its prior written down. A chance threshold such as 95% is a stopping rule, and it needs the same planning as a p-value threshold.
- Do not pick the rule after the first look, or change its looks after the data arrive.

**Working rule:** If you can name the days you will look before the test starts, plan those looks and spend the level across them, which on these runs cost almost no power. If a dashboard or a launch date may call for a read on any day, use an always-valid test and plan for its lower power at the same size. Either way, the dashboard shows each test against its rule and never ends one at its first flag.
