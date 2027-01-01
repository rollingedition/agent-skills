---
title: "Experimentation and A/B Testing"
chapter: "Choose and compute the metrics"
chapter_id: choose-and-compute-the-metrics
book: experimentation-and-ab-testing
edition: 2027.01.3
verified: 2027-01-01
edition_code: V4T2-Q9YD
canonical: https://rollingedition.com/experimentation-and-ab-testing/choose-and-compute-the-metrics
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Choose and compute the metrics,” chapter 5 of Experimentation and A/B Testing, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/experimentation-and-ab-testing/choose-and-compute-the-metrics. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Choose and compute the metrics

One number rarely says everything a test did. This chapter fixes a test's primary metric, its guardrails and its analysis unit before the test starts. It then computes a ratio metric's interval by the delta method, checks it against a bootstrap and against tea-tasting, and shows why analysing a test per session makes false wins.

[Chapter 1](#test-one-change-on-the-app) read one number from the reorder button's test: orders per user. That number answered the question that the team asked, but it could hide what the button did to how often users opened the app and how much each order held. The free-delivery test that [chapter 4](#size-a-test-before-it-starts) sized has the same gap. Lowering the threshold for free delivery may raise orders per user, and it may also bring in smaller baskets. So the team needs a measure of basket size beside the count. Basket size is a ratio, the cents that a user spends divided by the orders that they place, and its interval needs a different calculation from the mean that [chapter 2](#tell-a-difference-from-noise) used.

The chapter follows the order in which a team meets the problem. It fixes which metric the decision rests on, computes each kind of metric the test can read, asks which unit the metric counts, and deals with the heavy tail that a few users' spending puts into the count. The last two sections cover metrics as code, and what goes wrong when two definitions of one metric disagree.

## Name one primary metric before the test {#one-primary-metric-decided-first}

A metric, in an experiment, is a number computed in the same way for every group, such as orders per user, so that the groups can be compared on it. Its definition is written down before the test, so that the results can't shape what is measured. A test needs one metric that the decision rests on, and it needs the metrics that could stop a launch. [Chapter 1](#what-the-first-readout-shows) gave the two roles: the primary metric is the one that the decision rests on, and a guardrail metric is one that must not get worse by more than its margin.

The free-delivery plan names orders per user as its primary metric, and three guardrails. These are the lines of the plan that set the metrics, with its comments left out:

```toml
primary_metric = "orders_per_user"
guardrail_metrics = ["delivery_minutes_per_order", "cancellation_rate", "revenue_cents_per_user"]
other_metrics = ["users_ordering", "sessions_per_user", "orders_per_session", "basket_cents_per_order"]

[guardrail_margins]
delivery_minutes_per_order = 1.0
cancellation_rate = 0.005
revenue_cents_per_user_relative = -0.02
```

A margin, in an experiment, is the largest worsening that a team will accept in a metric it watches for harm, such as page load time. It's set before the data arrive, so that the result can't influence it. The plan gives each guardrail one: delivery time may rise by one minute per order, the cancellation rate by 0.005 of placed orders, and revenue per user may fall by 2% of its control mean. The other metrics are read and reported, and the decision rule never reads them. They can explain a result, such as a rise in orders that came with fewer sessions, but they cannot ship or stop a test.

The margins matter because they are the part of a plan that a team is tempted to set after the readout. A margin chosen once the numbers are in is a choice made after seeing a result, and the readout has to say so.

**Working rule:** Write the primary metric, each guardrail and its margin into the plan, and freeze them before the first user is assigned. Read the other metrics, and report them as explanations, not as decisions. A metric added after the data arrive is a new plan, and its readout names it as one.

## Kinds of metric {#kinds-of-metric}

Chapter 1's [rough items](#what-is-still-rough) said that orders per user ignores how sessions and baskets moved. Measuring those needs three kinds of metric, and each kind is defined by what a user contributes to it. The table sets them out.

| Kind | What each user contributes | The arm's metric | Example here |
| --- | --- | --- | --- |
| Mean per user | One total, such as sessions | Total over all users, divided by users | Sessions per user |
| Ratio | Two totals, such as cents and orders | Sum of first total over sum of second | Basket cents per order |
| Rate | Yes or no, such as ordered or not | Users who said yes, divided by users | Users ordering |

A percentile, such as the median or the 99th percentile, is a fourth kind. It is not a ratio of sums, and no example in this chapter computes its interval. Every kind in the table is still a ratio of per-user sums in the book's code: a mean's denominator is one for each user, and a rate's numerator is one for a user with any order. One calculation then serves all three, and for a mean or a rate it reduces to chapter 2's standard error, which the example uses.

The reorder button's test, over its 14 test days, is the first place to see the three kinds in one run.

Example `reorder-button-metrics` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""The three kinds of metric on chapter 1's reorder-button test, per arm over its 14 test days, and their difference.

Sessions per user is a mean, basket cents per order is a ratio, and users ordering is a rate. Each is printed with its
kind and n, then the difference between the arms with its 95% interval, and the simulator's true difference.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

from lib import metrics, stats, world


def show(value, cents):
    """A signed number for a printed line: whole cents for money (unsigned when it rounds to zero), three decimals
    otherwise."""
    if not cents:
        return f"{value:+.3f}"
    whole = round(value)
    return f"{whole:+,d} cents" if whole else "0 cents"


run = world.run_experiment("reorder-button")
test = metrics.window(run.observed, run.days >= 0)  # the 14 test days; the 28 history days are dropped
arms = ("control", "treatment")

for name, kind in (("sessions_per_user", "mean"), ("basket_cents_per_order", "ratio"), ("users_ordering", "rate")):
    spec = metrics.METRICS[name]
    cents = spec.unit == "cents per order"
    assert spec.kind == kind
    num, den = metrics.metric_sums(test, spec, arms)  # per-user sums; a rate counts users with any order
    for arm in arms:
        value = num[arm].sum() / den[arm].sum()  # the ratio of sums, the same for all three kinds
        if cents:
            print(f"{arm} {name} ({kind}): {round(value):,} cents")  # money is printed as whole cents
        else:
            print(f"{arm} {name} ({kind}): {value:.3f}")
        print(f"{arm} n: {len(num[arm]):,} users")
    # The difference, treatment minus control: the ratio by the delta method, the others by the difference of
    # per-user values (a mean's denominator is one per user, and a rate's values are 0 or 1).
    if kind == "ratio":
        est = metrics.ratio(num, den, arms)
    else:
        est = stats.difference(num[arms[0]] / den[arms[0]], num[arms[1]] / den[arms[1]])
    print(f"difference {name} ({kind}): {show(est.diff, cents)}, 95% interval [{show(est.low, cents)}, "
          f"{show(est.high, cents)}], n = {est.n_a:,} and {est.n_b:,} users")
    # The simulator's planted difference in expectation, for these users; every metric here has one.
    print(f"true effect (simulator), {name}: {show(world.expected_difference('reorder-button', name), cents)}")
```

Output:

```text
control sessions_per_user (mean): 21.759
control n: 19,912 users
treatment sessions_per_user (mean): 21.562
treatment n: 20,088 users
difference sessions_per_user (mean): -0.197, 95% interval [-0.503, +0.109], n = 19,912 and 20,088 users
true effect (simulator), sessions_per_user: +0.030
control basket_cents_per_order (ratio): 2,824 cents
control n: 19,912 users
treatment basket_cents_per_order (ratio): 2,824 cents
treatment n: 20,088 users
difference basket_cents_per_order (ratio): 0 cents, 95% interval [-95 cents, +95 cents], n = 19,912 and 20,088 users
true effect (simulator), basket_cents_per_order: 0 cents
control users_ordering (rate): 0.319
control n: 19,912 users
treatment users_ordering (rate): 0.333
treatment n: 20,088 users
difference users_ordering (rate): +0.013, 95% interval [+0.004, +0.023], n = 19,912 and 20,088 users
true effect (simulator), users_ordering: +0.009
```

The run cannot say which way the button moved sessions. Sessions per user moved by -0.197, 95% interval [-0.503, +0.109], n = 19,912 and 20,088 users, the opposite sign to the simulator's true effect of +0.030, and the interval covers both zero and that effect.

On basket size the difference is 0 cents, 95% interval [-95 cents, +95 cents], n = 19,912 and 20,088 users, and the simulator's true effect is 0 cents. Its interval comes from [the delta method](#ratio-metrics-and-the-delta-method), which the next section builds. The interval is wide enough to hold a change in basket size in either direction, so this test cannot tell a small change from none.

The share of users who ordered rose from 0.319 to 0.333, a difference of +0.013, 95% interval [+0.004, +0.023], n = 19,912 and 20,088 users. The interval excludes zero, and the simulator's true effect, +0.009, lies inside it. Of the three kinds, only the rate has an interval that excludes zero in this run.

## Ratio metrics and the delta method {#ratio-metrics-and-the-delta-method}

A ratio metric is a metric that divides one total by another, such as revenue by orders. Because both amounts vary from user to user, its uncertainty can't be computed as if it were a plain average per user. So the standard error that [chapter 2](#standard-error-and-the-welch-test) used does not apply to it directly. Chapter 2 gave each user one number and took the standard error of the mean of those numbers. Basket cents per order gives each user two numbers, the cents they spent and the orders they placed, and the metric is the first total over the second. The spread of the ratio depends on how each user's two numbers move together, and the usual formula ignores that.

The delta method handles this with a straight-line approximation. For each arm it takes the arm's ratio, R, and gives each user a residual: the user's cents, c, minus R times the user's orders, d. The residuals average to zero, and their variance, scaled by the number of users and the average orders per user, gives the variance of the ratio:

```text
Var(R) ≈ var(e) / (n × mean(d)²), with e_i = c_i - R × d_i
```

[Deng, Knoblich and Lu's KDD 2018 paper](https://arxiv.org/abs/1803.06336) derives this per-user linear form for a ratio of two metrics. This book uses that form, and takes nothing from the paper's simulations. The difference between two arms' ratios has the two arms' variances added together, and its interval is the normal interval of chapter 2, with the delta-method standard error.

Basket cents per order on the free-delivery test is the ratio to compute.

Example `delta-method` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Ratio metrics on free-delivery-threshold: the delta-method interval, checked against a percentile bootstrap.

Basket cents per order is a ratio of per-user sums. The delta method gives its interval, and a by-hand bootstrap over
users checks it at full size. scipy's percentile bootstrap checks the by-hand bootstrap on a 5,000-user subsample.
scipy's default BCa method would give a different interval, so the check uses the percentile method.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

import numpy as np
from scipy import stats as sps

from lib import assign, metrics, world

EXPERIMENT = "free-delivery-threshold"
ARMS = ("control", "treatment")
run = world.run_experiment(EXPERIMENT)
test = metrics.window(run.observed, run.days >= 0)  # the 14 test days; history days are dropped

# The split check first, as chapter 3 runs it: the two arms' user counts against the planned 50/50 shares.
counts = [int((np.asarray(test.arm) == arm).sum()) for arm in ARMS]
_, p_srm = assign.srm_chi_square(counts, [0.5, 0.5])
print(f"split check (SRM), p: {p_srm:.3f}, n = {sum(counts):,} users")
assert p_srm >= 0.001

num, den = metrics.metric_sums(test, metrics.METRICS["basket_cents_per_order"], ARMS)
est = metrics.ratio(num, den, ARMS)  # arm minus control, delta method
for arm in ARMS:
    print(f"{arm} basket cents per order (ratio): {round(num[arm].sum() / den[arm].sum()):,} cents, "
          f"n = {len(num[arm]):,} users")
print(f"difference, delta method: {est.diff:+.0f} cents per order")
print(f"difference, delta-method 95% interval: [{est.low:.0f}, {est.high:.0f}] cents per order, "
      f"n = {est.n_a:,} and {est.n_b:,} users")

# The by-hand bootstrap resamples each arm's users; the statistic is the difference of the two ratios.
pairs = [np.column_stack([num[arm], den[arm]]) for arm in ARMS]
low, high = metrics.bootstrap_ci(pairs, lambda c, t: t[:, 0] / t[:, 1] - c[:, 0] / c[:, 1],
                                 world.stream("example/delta-method"), n_resamples=2000)
print(f"difference, bootstrap 95% interval: [{low:.0f}, {high:.0f}] cents per order, 2,000 resamples")

truth = world.expected_difference(EXPERIMENT, "basket_cents_per_order")
print(f"true effect (simulator): {round(truth):+,d} cents per order")
assert est.low <= truth <= est.high  # the delta-method interval covers the simulator's true effect

# The check: 5,000 users per arm, the by-hand bootstrap beside scipy's paired percentile bootstrap, for one arm.
sub_rng = world.stream("example/delta-method/subsample")
for arm, pair in zip(ARMS, pairs):
    rows = np.sort(sub_rng.choice(len(pair), size=5_000, replace=False))
    hand = metrics.bootstrap_ci((pair[rows],), lambda s: s[:, 0] / s[:, 1],
                                world.stream("example/delta-method/hand"), n_resamples=2000)
    ci = sps.bootstrap((pair[rows, 0], pair[rows, 1]), lambda a, b, axis=-1: a.sum(axis=axis) / b.sum(axis=axis),
                       paired=True, vectorized=True, method="percentile",
                       rng=world.stream("example/delta-method/scipy"), n_resamples=2000).confidence_interval
    gap = max(abs(hand[0] - ci.low), abs(hand[1] - ci.high)) / (hand[1] - hand[0])
    print(f"{arm} ratio, hand bootstrap 95% interval: [{hand[0]:.0f}, {hand[1]:.0f}] cents, n = 5,000 users")
    print(f"{arm} ratio, scipy percentile 95% interval: [{ci.low:.0f}, {ci.high:.0f}] cents, n = 5,000 users")
    print(f"{arm} largest end gap as a share of the width: {gap:.3f}")
    assert gap < 0.1  # the ends agree to a tenth of the width, which is what the prose claims
```

Output:

```text
split check (SRM), p: 0.198, n = 50,000 users
control basket cents per order (ratio): 2,832 cents, n = 24,856 users
treatment basket cents per order (ratio): 2,708 cents, n = 25,144 users
difference, delta method: -123 cents per order
difference, delta-method 95% interval: [-226, -20] cents per order, n = 24,856 and 25,144 users
difference, bootstrap 95% interval: [-225, -15] cents per order, 2,000 resamples
true effect (simulator): -141 cents per order
control ratio, hand bootstrap 95% interval: [2660, 2881] cents, n = 5,000 users
control ratio, scipy percentile 95% interval: [2662, 2874] cents, n = 5,000 users
control largest end gap as a share of the width: 0.031
treatment ratio, hand bootstrap 95% interval: [2559, 2710] cents, n = 5,000 users
treatment ratio, scipy percentile 95% interval: [2555, 2704] cents, n = 5,000 users
treatment largest end gap as a share of the width: 0.041
```

The formula gives the interval. A bootstrap then checks that interval by resampling users with replacement and recomputing the difference in ratios each time. The bootstrap resamples users, never sessions or orders within a user, the same rule that [Evaluating LLM Applications gives for its bootstrap](https://rollingedition.com/evaluating-llm-applications/s/bootstrap-over-items). Both basket cents per order and orders per session are other metrics in the plan, so the readout reports them and the decision rule never reads them.

Before the free-delivery numbers, [the split check](#check-the-split) runs on the two arms' counts, and the split passes with a p-value of 0.198, n = 50,000 users.

Control's basket is 2,832 cents, n = 24,856 users, and treatment's is 2,708 cents, n = 25,144 users.

The difference, treatment minus control, is -123 cents per order. Its delta-method interval is [-226, -20] cents per order, n = 24,856 and 25,144 users, which excludes zero. The simulator's true effect is -141 cents per order, and the delta-method interval covers it.

The bootstrap interval is [-225, -15] cents per order, 2,000 resamples. It agrees with the delta-method interval on the direction and on the exclusion of zero, and its two ends sit within a few cents of the delta method's.

A bootstrap is itself an approximation, so the example also checks the by-hand bootstrap against scipy's percentile method, on a subsample of 5,000 users per arm. The check uses scipy's percentile method because the by-hand bootstrap is a percentile bootstrap, and scipy's default, BCa, would compare a different interval.

For control's ratio, the two intervals are [2660, 2881] cents, n = 5,000 users by hand and [2662, 2874] cents, n = 5,000 users from scipy. The largest gap between their ends is 0.031 of the width.

For treatment the gap is 0.041 of the width. The example asserts a gap under a tenth of the width, and both pass.

**Working rule:** Compute a ratio metric's interval by the delta method, and check it once against a bootstrap that resamples users. Run the check on the full arms when the run allows it, and on a percentile subsample when it does not, and say which the readout relies on.

## The unit of analysis {#the-unit-of-analysis}

Chapter 3 settled the unit that is randomised, which for the reorder button and the free-delivery test is the user. The analysis unit is a separate choice. It is the unit whose values the analysis treats as independent observations. Usually it is the same as the randomisation unit, or a coarser one; the data often come in finer rows, such as sessions, and the analysis can be tempted to count those rows.

Two sessions of one user are not independent draws of that user's behaviour, because the user's habits and spending appear in both. A test that counts each session as a separate observation has more observations than it has independent users. Its intervals are then too narrow, and it flags differences that are not there more often than its level promises.

An A/A test is an experiment in which both groups get the same version, so any difference it finds comes from chance or from a fault in the setup. Repeated, it shows how often the setup reports a winner when there is none. Here the fault to look for is an analysis in the wrong unit, and a run of A/A splits counts the false wins that it causes. Guess first how many of every 1,000 A/A splits a per-session analysis will call a win, when a 5% test should call about 50.

Example `wrong-unit-aa` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.3:

```python
"""A/A splits randomised by user, analysed per user and per session: the false wins at 5% for each analysis unit.

The users are aa-split's population over its 14 test days. Each of 4,000 splits gives every user a seeded coin flip
for its arm. Each split then tests orders per session twice: per user, by the delta method on each user's order and
session sums, with users as the units; and per session, with sessions treated as independent. The metric and the
splits are the same, so the difference between the two analyses is the unit.
"""
import itertools
import lib  # first: fixes threads and seeds before any numerical library loads

import numpy as np
from statsmodels.stats.proportion import proportion_confint

from lib import metrics, stats, world

SPLITS = 4_000
ARMS = ("control", "treatment")
run = world.run_experiment("aa-split")
test = metrics.window(run.observed, run.days >= 0)  # the 14 test days
orders = test.orders.sum(axis=1).astype(float)  # per user, over the test days
sessions = test.sessions.sum(axis=1).astype(float)  # every order sits inside one of the user's sessions (plan 3.2)
print(f"users per split: {len(run.population.users):,}, sessions per user: {sessions.mean():.1f}")
print(f"true effect (simulator), orders per session: {world.expected_difference('aa-split', 'orders_per_session'):+.4f}")

# A seeded draw per user stands in for the hash here. An A/A split only needs users assigned independently of their
# behaviour, and chapter 3 showed the hash does that, so a fair coin from the example's own stream does the same.
splits = metrics.random_user_splits(len(run.population.users), SPLITS, world.stream("example/wrong-unit-aa"))
first = next(splits)  # split 0 is also the check below

# The check: split 0's per-session rows, analysed as sessions, give the same p-value as the per-user sums do.
rows, _, flags = world.session_rows(test, world.stream("example/wrong-unit-aa/session-rows"))
session_est = stats.difference(flags[~first[rows]], flags[first[rows]])
sums_p, _ = metrics.session_test(orders, sessions, ~first, first)
assert abs(session_est.p - sums_p) < 1e-9 and flags.sum() == orders.sum()

false_user = false_session = 0
variance_ratios = []
for treated in itertools.chain([first], splits):
    control = ~treated
    by_user = metrics.ratio({"control": orders[control], "treatment": orders[treated]},
                            {"control": sessions[control], "treatment": sessions[treated]}, ARMS)
    session_p, session_se = metrics.session_test(orders, sessions, control, treated)
    false_user += by_user.p < 0.05
    false_session += session_p < 0.05
    variance_ratios.append(by_user.se ** 2 / session_se ** 2)

for label, count in (("analysed per user", false_user), ("analysed per session", false_session)):
    low, high = proportion_confint(count, SPLITS, alpha=0.05, method="wilson")
    print(f"{label}: {1000 * count / SPLITS:.0f} false wins per 1,000 splits, "
          f"95% Wilson interval [{1000 * low:.0f}, {1000 * high:.0f}] per 1,000, n = {SPLITS:,} splits")
    if label == "analysed per user":
        user_low, user_high = low, high

ratios = np.asarray(variance_ratios)
mean, spread = ratios.mean(), 1.96 * ratios.std(ddof=1) / np.sqrt(SPLITS)
print(f"variance ratio, per-user (delta method) over per-session: {mean:.4f}, mean over n = {SPLITS:,} splits, "
      f"95% interval [{mean - spread:.4f}, {mean + spread:.4f}]")
assert user_low <= 0.05 <= user_high  # a 5% test's false-win rate sits in the per-user interval
```

Output:

```text
users per split: 40,000, sessions per user: 21.6
true effect (simulator), orders per session: +0.0000
analysed per user: 46 false wins per 1,000 splits, 95% Wilson interval [40, 53] per 1,000, n = 4,000 splits
analysed per session: 219 false wins per 1,000 splits, 95% Wilson interval [207, 232] per 1,000, n = 4,000 splits
variance ratio, per-user (delta method) over per-session: 2.4855, mean over n = 4,000 splits, 95% interval [2.4854, 2.4855]
```

The 4,000 A/A splits of the `aa-split` population each assign users by a fair coin, and every split is analysed twice on the same metric, orders per session. The first analysis takes users as the units, by the delta method on each user's sums. The second treats every session as an independent observation. The metric and the splits are the same, so the difference between the analyses is the unit.

Analysed per user, the A/A splits gave 46 false wins per 1,000 splits, 95% Wilson interval [40, 53] per 1,000, n = 4,000 splits. A 5% test should flag about 5% of its splits, and the per-user interval contains that rate. Analysed per session, the same splits gave 219 false wins per 1,000 splits, 95% Wilson interval [207, 232] per 1,000, n = 4,000 splits, several times the per-user rate. The simulator's true effect is +0.0000, so every one of those wins is false. The per-session analysis calls more than four times the number a 5% test should call.

The simulator explains why the per-session test fails. It gives each user one order rate, which all of that user's sessions share, so a user's sessions move together. Counting each session as a fresh observation gives the test far more independent observations than it has users, and the false wins follow from that. Each split's users average more than twenty sessions over the 14 test days, and the gap grows with both the sessions per user and how alike one user's sessions are. Analysed per user, the estimate's variance, as a multiple of what the per-session analysis assumes, is 2.4855, mean over n = 4,000 splits, 95% interval [2.4854, 2.4855].

This is a different problem from [split by session](#split-by-session), where the session is the unit that is randomised and most users see both arms. Here every user sees one arm, and the analysis is what breaks. Chapter 3's [split by session](#split-by-session) assigned sessions, so a per-session analysis there counts the units that were assigned. What it estimates is the effect on a session, for users most of whom met both arms, not the effect on a user who sees one app, which is what the team's decision is about. One user's sessions are still alike there, so its interval has to resample users with all their sessions, for the reason this section gave. `wrong-unit-aa` is the other case: it assigned users and then analysed sessions.

**Working rule:** Analyse a test in the unit it randomised, with one row of sums per randomisation unit. Aggregate finer rows to that unit before the test, as the per-user sums do. A per-session analysis of a test that randomised users is a false-win generator, and a readout should not contain one.

## Capping heavy tails {#capping-heavy-tails}

Some users spend far more than others. The simulator gives its office accounts a heavy tail of basket sizes, and a single large order can move a mean per user. This book's fix is capping. It replaces each value over a threshold with the threshold, for every user-day, before the values are summed. Values at or below the threshold are unchanged.

The threshold is set from history, before the test. Here it is the 99th percentile of user-days with an order in the 28 days before the test, rounded up to a whole cent. That history comes before any exposure, so neither arm can move it.

The cap is set for the free-delivery test and applied to its test days.

Example `capping` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.3:

```python
"""Capping the basket cents of free-delivery-threshold's test days, with the cap set from the 28 days before the test.

Office accounts place orders with a heavy tail, so a few user-days hold baskets far larger than the rest. The cap is
the 99th percentile of the user-days with an order in the history, which no test value can move. The example prints
each arm's revenue per user with and without the cap, the width of the difference's interval both ways, and each
estimate's true effect under its own metric.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
from dataclasses import replace

import numpy as np

from lib import metrics, stats, world

ARMS = ("control", "treatment")
run = world.run_experiment("free-delivery-threshold")
test = metrics.window(run.observed, run.days >= 0)  # the 14 test days
history = run.observed.cents[:, run.days < 0]  # the 28 days before the test, before any exposure

# The cap comes from history only: the 99th percentile of user-days that had an order in the 28 days before.
threshold = metrics.cap_threshold(history[history > 0], q=0.99)
print(f"cap: {threshold:,} cents per user-day (99th percentile of history user-days with an order)")

office = run.population.users.is_office
print(f"office accounts: {int(office.sum()):,} users, n = {len(office):,} users in the population")
above = test.cents > threshold
print(f"user-days above the cap in the test: {int(above.sum()):,}, of which office accounts: "
      f"{int(above[office].sum()):,}")
assert 2 * above[office].sum() < above.sum()  # office accounts are a minority of the user-days above the cap

capped = replace(test, cents=metrics.cap(test.cents, threshold))  # the same table, each user-day capped
# The simulator runs both arms for every user under common random numbers, so each user's two potential outcomes
# are known. These are the realised average effects on these 50,000 users, not the model's expected values.
control_table, treated_table = (metrics.window(run.tables[arm], run.days >= 0) for arm in ARMS)
for label, table, cap_at in (("uncapped", test, None), ("capped", capped, threshold)):
    per_user = metrics.user_sums(table, "cents", ARMS)  # revenue per user over the test days
    est = stats.difference(per_user["control"], per_user["treatment"])
    for arm in ARMS:
        print(f"{label} {arm} revenue per user: {per_user[arm].mean():,.0f} cents, n = {len(per_user[arm]):,}")
    print(f"{label} difference: {est.diff:+,.0f} cents per user, 95% interval [{est.low:,.0f}, {est.high:,.0f}], "
          f"n = {est.n_a:,} and {est.n_b:,} users")
    truth = metrics.potential_difference(control_table, treated_table, cap_at).mean()
    print(f"{label} true effect on these users (simulator): {truth:+,.0f} cents per user")
    assert est.low <= truth <= est.high  # each interval covers its own metric's truth
    print(f"{label} interval width: {est.high - est.low:,.0f} cents per user")
    if label == "uncapped":
        width_uncapped = est.high - est.low
    else:
        width_capped = est.high - est.low
print(f"width of the capped interval as a share of the uncapped one: {width_capped / width_uncapped:.3f}")
assert width_capped < width_uncapped  # the cap is there to narrow the interval, and this run shows it does
```

Output:

```text
cap: 9,787 cents per user-day (99th percentile of history user-days with an order)
office accounts: 149 users, n = 50,000 users in the population
user-days above the cap in the test: 265, of which office accounts: 102
uncapped control revenue per user: 1,711 cents, n = 24,856
uncapped treatment revenue per user: 1,657 cents, n = 25,144
uncapped difference: -54 cents per user, 95% interval [-138, 31], n = 24,856 and 25,144 users
uncapped true effect on these users (simulator): -22 cents per user
uncapped interval width: 169 cents per user
capped control revenue per user: 1,644 cents, n = 24,856
capped treatment revenue per user: 1,589 cents, n = 25,144
capped difference: -56 cents per user, 95% interval [-115, 4], n = 24,856 and 25,144 users
capped true effect on these users (simulator): -18 cents per user
capped interval width: 119 cents per user
width of the capped interval as a share of the uncapped one: 0.705
```

Revenue per user is computed with and without the cap, with the interval for the difference both ways. The cap is 9,787 cents per user-day (99th percentile of history user-days with an order). In the test, the example counts user-days over the cap as 265, of which office accounts: 102, and office accounts are a minority of those. So the cap is a rule about the size of a user-day, not a list of users.

Uncapped, the difference is -54 cents per user, 95% interval [-138, 31], n = 24,856 and 25,144 users against a true effect of -22 cents per user, with an interval width of 169 cents per user.

Capped, it is -56 cents per user, 95% interval [-115, 4], n = 24,856 and 25,144 users against a true effect of -18 cents per user, with a width of 119 cents per user. The capped interval is 0.705 as wide as the uncapped one. The point estimate barely moves, and the interval narrows.

Each interval covers its own truth, and both estimates sit below their truths by about the same amount, so on this run the cap narrows the interval without moving the estimate away from its truth.

Capping changes what the metric counts, so the simulator's truth changes too. A capped metric is a different metric with its own truth, and its estimate estimates the capped effect.

The 99th percentile is a judgement, made here, and the example does not test any other percentile. A lower cap would usually narrow the interval further and move the metric further from the uncapped one, and a higher cap would do the reverse. The choice belongs in the plan, with the reason for it.

**Working rule:** Cap a heavy-tailed metric only at a threshold fixed from history before the test. Name the capped metric in the plan as a different metric from the uncapped one, with its own definition, and report the uncapped metric beside it.

## Metrics as code {#metrics-as-code}

A metric's definition should live in one place, and every analysis should read it from there. This book keeps eight of its metrics in `lib/metrics.py`, in a registry named `METRICS`: orders per user, users ordering, sessions per user, orders per session, basket cents per order, revenue cents per user, delivery minutes per order and cancellation rate. Each is one `MetricSpec`, which gives its name, its kind, the columns that it sums and its unit. The ratio analyses in this chapter read the spec rather than re-typing its formula.

[Business Intelligence with Agents](https://rollingedition.com/business-intelligence-with-agents/s/semantic-layer) makes the same argument for a company's queries. A semantic layer is a shared set of definitions, kept between a data warehouse and the tools that query it, that states each metric, dimension and join once. Every report or agent then computes the same metric the same way. The layer also settles each metric's grain and how its ratio is computed. The registry plays that role for a test's analysis.

A second implementation is a useful check on the first. The tea-tasting package, at version 2.0.0, has a ratio metric of its own, `RatioOfMeans`, and it can be run on the same data as the delta method.

Example `ratio-of-means-check` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""tea-tasting's RatioOfMeans interval for orders per session on free-delivery-threshold, beside the delta-method one.

The two use the same per-user sums and the same delta-method variance, so their intervals should agree to rounding;
tea-tasting's default Student's t interval matches the book's normal one at this size.
The assertion checks that they agree to a millionth; the printed lines show four decimals. The simulator's true effect
on orders per session is printed beside the intervals, and the delta-method interval is asserted to contain it.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

import numpy as np
import pandas as pd
import tea_tasting as tt

from lib import metrics, world

ARMS = ("control", "treatment")
run = world.run_experiment("free-delivery-threshold")
test = metrics.window(run.observed, run.days >= 0)  # the 14 test days; history days are dropped

# One row per user: the arm and the user's orders and sessions over the test days.
frame = pd.DataFrame({
    "arm": np.asarray(test.arm),
    "orders": test.orders.sum(axis=1).astype(float),
    "sessions": test.sessions.sum(axis=1).astype(float),
})
experiment = tt.Experiment(orders_per_session=tt.RatioOfMeans("orders", "sessions"), variant="arm")
result = experiment.analyze(frame, control="control")["orders_per_session"]  # treatment minus control

num, den = metrics.metric_sums(test, metrics.METRICS["orders_per_session"], ARMS)
delta = metrics.ratio(num, den, ARMS)  # the same estimate by the book's delta-method code
print(f"tea-tasting RatioOfMeans difference: {result.effect_size:+.4f} orders per session")
print(f"tea-tasting RatioOfMeans 95% interval: [{result.effect_size_ci_lower:.4f}, "
      f"{result.effect_size_ci_upper:.4f}], n = {delta.n_a:,} and {delta.n_b:,} users")
print(f"delta method difference: {delta.diff:+.4f} orders per session")
print(f"delta method 95% interval: [{delta.low:.4f}, {delta.high:.4f}], n = {delta.n_a:,} and {delta.n_b:,} users")
truth = world.expected_difference("free-delivery-threshold", "orders_per_session")
print(f"true effect (simulator), orders per session: {truth:+.4f} orders per session")
assert delta.low <= truth <= delta.high  # the interval the two methods agree on covers the planted effect
gap = max(abs(result.effect_size_ci_lower - delta.low), abs(result.effect_size_ci_upper - delta.high))
print(f"largest gap between the interval ends: {gap:.6f} orders per session")
assert abs(result.effect_size - delta.diff) < 1e-6 and gap < 1e-6  # the two methods agree
```

Output:

```text
tea-tasting RatioOfMeans difference: +0.0001 orders per session
tea-tasting RatioOfMeans 95% interval: [-0.0009, 0.0011], n = 24,856 and 25,144 users
delta method difference: +0.0001 orders per session
delta method 95% interval: [-0.0009, 0.0011], n = 24,856 and 25,144 users
true effect (simulator), orders per session: +0.0011 orders per session
largest gap between the interval ends: 0.000000 orders per session
```

`RatioOfMeans` runs on orders per session for the free-delivery test, and its interval is printed beside the delta method's.

At about 25,000 users per arm the two intervals agree to the printed digits. Tea-tasting's is [-0.0009, 0.0011], n = 24,856 and 25,144 users, and the delta method's is [-0.0009, 0.0011], n = 24,856 and 25,144 users. The largest gap between their ends is 0.000000 orders per session.

Neither interval shows a change in orders per session, yet the simulator planted one. Its true effect is +0.0011 orders per session, inside the interval, close to its upper end: the test is too small to detect a change of that size.

That agreement checks the code, not the method. The two implementations use the same per-user sums and the same delta-method variance, as the example's docstring says, so the check that tests the method is the bootstrap in [the delta-method section](#ratio-metrics-and-the-delta-method).

**Working rule:** Define each metric once, as a registry entry or a semantic-layer definition that every analysis imports. Check any second implementation against the first, and read a match as evidence about the code, not about the metric.

## When metrics disagree in production {#when-metrics-disagree-in-production}

In production a metric is often computed twice. A dashboard computes it from the event log, with its own joins and filters, and the readout of a test computes it from the test's per-user sums. When the two definitions differ in which users count, which orders count as completed or which days fall in the window, the dashboard and the readout report different numbers for what the team takes to be one metric. Nobody has done anything wrong in that case, but the team is now deciding from a number that its dashboard does not show.

The unit can cause the same split. A team that reads sessions in its analysis and users on its dashboard has two metrics under one name. The per-session analysis in [the unit of analysis](#the-unit-of-analysis) is the clearest case, because it also makes false wins at several times the rate that a 5% test promises.

Three habits keep the two together. The plan names the unit and the window of each metric, so the analysis and the dashboard can be compared on the same definition. The arm counts from the dashboard and from the readout are compared for one test before the readout is read, and a difference in counts is a split problem first. And a change to a metric's definition during a test is a new plan, because the metric that the arms were compared on has changed.

## Decisions on metrics {#decisions-on-metrics}

- **Orders per user stays the primary metric of both tests.** This chapter reads no decision from either; [chapter 8](#test-many-metrics-and-variants) reads the reorder button's guardrails.
- **The free-delivery guardrails are delivery minutes per order, cancellation rate and revenue per user, with margins of one minute, 0.005 and minus 2%.** Each margin is fixed in the plan before the test's data arrive.
- **Basket cents per order and orders per session are other metrics, read and reported, never decided on.** A team that wanted to decide on either would make it a guardrail in the plan before the data arrive.
- **The analysis unit is the user, the unit that was randomised.** One row of sums per user enters each interval.
- **A ratio's interval comes from the delta method, and a bootstrap over users checks it.**
- **The cap is the 99th percentile of user-days with an order in the history before the test.** It is a judgement, and the capped metric is named as a different metric from the uncapped one.

A metric's kind sets how its interval is computed, and its analysis unit sets which observations count as independent. The guardrails and their margins are the plan's to fix before data, and a team that does so can read a ratio's interval, check it, and keep its readout to the unit that was randomised. [Chapter 6](#reduce-variance-with-what-you-knew) shrinks these intervals with what the team knew before the test.
