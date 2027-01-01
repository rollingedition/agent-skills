---
title: "Experimentation and A/B Testing"
chapter: "Size a test before it starts"
chapter_id: size-a-test-before-it-starts
book: experimentation-and-ab-testing
edition: 2027.01.3
verified: 2027-01-01
edition_code: V4T2-Q9YD
canonical: https://rollingedition.com/experimentation-and-ab-testing/size-a-test-before-it-starts
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Size a test before it starts,” chapter 4 of Experimentation and A/B Testing, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/experimentation-and-ab-testing/size-a-test-before-it-starts. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Size a test before it starts

Before a test starts, a team can compute the users it needs, by formula and by simulation, check that number against two libraries, say what a given size can detect, and see why a small test's wins are exaggerated.

Chapter 1's reorder-button test ran on 40,000 users, and it was never sized. Those users were drawn before the test from people with a session in the 28 days before it, and [what is still rough](#what-is-still-rough) says that 40,000 is "a number set without a calculation". Nobody had asked what those users could detect. Without that answer, a team learns whether its test could have seen the change only after the test has run.

This chapter answers the question before the test, and then sizes the next test the team plans, `free-delivery-threshold`, which lowers the basket value for free delivery from 3,500 to 2,500 cents and has no users yet. It needs three quantities that trade against each other: the users per arm, the smallest true effect the test is sized to detect, and how often the test detects that effect when it is there. The first sections take each in turn. The later ones show what a test does when it is smaller than its plan, and what a team should write down before the data arrive.

## What a test must detect {#what-a-test-must-detect}

The reorder button's question has two parts. How large a change would matter to the team? And could a test with 40,000 users see a change of that size if it were there?

Think of an estimate as a number that moves from one run of the same test to the next, as [chapter 2](#tell-a-difference-from-noise) shows. A change that is large compared with that movement stands out. A change that is small compared with it does not stand out, however carefully the test is run. A sizing fixes how many users it takes for a change of a given size to stand out.

Three terms carry the argument. Power, in statistics, is the chance that a test detects a real effect of a given size. It grows with the number of independent observations, and a test with low power will often miss an effect that is there. It is one minus β, where β is the type II error rate that [chapter 2](#tell-a-difference-from-noise) defines.

The minimum detectable effect (MDE) is the smallest real effect that a test, given its size and significance level, has a good chance of detecting, usually 80%. Choosing it first lets a team work out how many users the test needs. The level, written α, is also defined in chapter 2. This chapter keeps it at 5% and sizes at 80% power.

The third term is what a sizing usually solves for. The sample size is the number of users or items in an experiment, given for each group or in total, so check which. It should be chosen beforehand, large enough to give the test a good chance of detecting the smallest effect that would matter. In this book's sizing, it is the number of users per arm that gives the test that power at that MDE.

Fix any two of the three and the third follows. A test with 80% power and a 5% level has an MDE that, for a given metric's spread and mean, depends only on its users per arm. A team that wants a particular MDE gets its users from the formula in the next section.

The MDE is often misread, so two misreadings are worth naming. The MDE is not the effect the team expects. It is the smallest effect the test can see at its size, and a plan that sizes for a 5% effect has not predicted a 5% effect. And power is not a single number for all effects. It is defined at one true effect, and a smaller true effect gives less power at the same size.

The `reorder-button` test's 40,000 users are 20,000 per arm, which is the size this chapter's first example checks. The next section computes what that size detects.

## Sample size by formula {#sample-size-by-formula}

A team that has an effect to detect needs the users per arm for it, and for a difference in means the formula gives that directly.

The reason the formula looks the way it does is the spread of one user's outcome. More spread means more users to see the same change. A smaller change also needs more users, and the change enters squared: halving the effect needs four times the users per arm. The formula writes both facts in one line:

```
n = 2 × (z_(α/2) + z_β)² × σ² / Δ²
```

Here σ is the standard deviation of one user's outcome, Δ is the absolute effect to detect, and z_(α/2) and z_β are the upper normal quantiles for the two-sided level and for the power, 1.96 and 0.84 here. The 2 comes from the two arms. Each arm's mean has variance σ² divided by its users, so the difference of two arms has variance 2σ² divided by the users per arm, and its square root is the standard error that [chapter 2](#tell-a-difference-from-noise) builds. The book states its MDE as a relative effect, so Δ is that relative effect times the planning mean: the control mean expected before the test, here the pre-period's.

Two books the reader may know write this formula in other forms. [A Primer on Search Relevance](https://rollingedition.com/primer-on-search-relevance/s/size-tests-with-power) gives Kohavi and colleagues' rule of thumb for two groups at 95% confidence and 80% power: about 16 σ² over Δ², with σ and Δ written as here. Its 16 is this formula with the quantile terms rounded into one coefficient, so the two agree. The paired case is different. [Evaluating LLM Applications](https://rollingedition.com/evaluating-llm-applications/s/how-many-questions) sizes a comparison in which each question is scored in both arms. There the variance is that of one question's paired difference, which already counts both arms, so no 2 appears; pairing saves questions only as far as a question's two scores move together. It answers a different design. This chapter's arms are unpaired: each user is in one arm, and so the formula carries the 2.

The formula's answer for the reorder button's metric, its check against a second library, and the sizes of the other tests in the case all come out of one example.

Example `sample-size-by-hand` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""The users a test needs for a 5% relative effect on orders per user, by formula for a mean and for a rate, checked
against statsmodels and tea-tasting, and what the reorder-button test detects at its planned size.

The planning SD and mean come from the 28-day pre-period, as the free-delivery-threshold plan says: its two 14-day
halves give one SD and one mean, measured before any test starts. The line the point rests on is
`means, users per arm, formula`, which the prose's 5% effect rests on.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

from lib import plans, power, stats

# The test reads 14 days of orders, so the planning window is two 14-day halves of the pre-period, pooled.
pre = power.pre_period_orders()
halves = power.planning_halves(pre)
mean, sd = halves.mean(), halves.std(ddof=1)
delta = 0.05 * mean  # a 5% relative effect is 5% of the planning (pre-period) mean

print(f"pre-period, orders per user over 14 days, mean: {mean:.3f}")
print(f"pre-period, orders per user over 14 days, SD: {sd:.3f}")
print(f"effect to detect, orders per user: {delta:.3f}")

# The planning mean and SD, once per day of the week: day -28 is a Monday, so column 0 is Monday.
by_weekday = power.weekday_means(pre)
print(f"pre-period, busiest weekday, orders per user per day: {power.WEEKDAYS[by_weekday.argmax()]} {by_weekday.max():.3f}")
print(f"pre-period, quietest weekday, orders per user per day: {power.WEEKDAYS[by_weekday.argmin()]} {by_weekday.min():.3f}")
assert (-28) % 7 == (-14) % 7 == 0
print("planning halves and test start on a Monday: yes")

# The formula and statsmodels' NormalIndPower solve the same equation, so their n agree once rounded up.
n_formula = stats.sample_size_means(delta, sd)
n_statsmodels = power.statsmodels_sample_size(delta, sd)
print(f"means, users per arm, formula: {n_formula:,}")
print(f"means, users per arm, statsmodels: {n_statsmodels:,}")
assert n_formula == n_statsmodels

# A rate: the share of users with at least one order in a 14-day window, and its 5% relative effect.
p_control = (halves > 0).mean()
p_treat = 1.05 * p_control
print(f"rate, users ordering in 14 days, before the test: {p_control:.3f}")
print(f"rate, users per arm for a 5% relative effect: {power.sample_size_rates(p_control, p_treat):,}")

# The free-delivery-threshold plan: its population is the sized one, both arms together.
planned = plans.load_plan("free-delivery-threshold")["population_size"]
print(f"free-delivery-threshold, users needed for 5% at 80% power, both arms: {2 * n_formula:,}")
print(f"free-delivery-threshold, users planned, both arms: {planned:,}")
assert planned >= 2 * n_formula

# The reorder-button test has 40,000 users, 20,000 per arm, and is not sized by a plan: this is what it detects.
per_arm = 20_000
print(f"reorder-button, minimum detectable effect at 20,000 per arm, relative: {stats.mde_means(per_arm, sd) / mean:.1%}")
print(f"reorder-button, power for a 5% effect on the planning mean at 20,000 per arm: {stats.power_means(delta, sd, per_arm):.2f}")

# tea-tasting divides by the mean of the data it is given, so on the test's own users it returns a relative effect against the test's mean.
data = power.arm_data("free-delivery-threshold")
rel = power.tea_tasting_detectable(data)  # the detectable relative effect
print(f"tea-tasting, users in the data: {len(data):,}")
print(f"tea-tasting, relative effect detectable at 80% power: {rel:.1%}")
print(f"tea-tasting, test data (both arms), orders per user over 14 days, mean: {data.orders.mean():.3f}")
print(f"tea-tasting, test data (both arms), orders per user over 14 days, SD: {data.orders.std(ddof=1):.3f}")

# The pre-period halves, split into two arms of equal size, give the plan's own mean for the same users.
plan_rel = power.tea_tasting_detectable(power.halves_as_arms(halves), n_obs=50_000)
print(f"tea-tasting, relative effect detectable at 80% power, pre-period data at 50,000 users: {plan_rel:.1%}")
```

Output:

```text
pre-period, orders per user over 14 days, mean: 0.577
pre-period, orders per user over 14 days, SD: 1.152
effect to detect, orders per user: 0.029
pre-period, busiest weekday, orders per user per day: Saturday 0.045
pre-period, quietest weekday, orders per user per day: Sunday 0.034
planning halves and test start on a Monday: yes
means, users per arm, formula: 24,984
means, users per arm, statsmodels: 24,984
rate, users ordering in 14 days, before the test: 0.310
rate, users per arm for a 5% relative effect: 14,166
free-delivery-threshold, users needed for 5% at 80% power, both arms: 49,968
free-delivery-threshold, users planned, both arms: 50,000
reorder-button, minimum detectable effect at 20,000 per arm, relative: 5.6%
reorder-button, power for a 5% effect on the planning mean at 20,000 per arm: 0.71
tea-tasting, users in the data: 50,000
tea-tasting, relative effect detectable at 80% power: 4.8%
tea-tasting, test data (both arms), orders per user over 14 days, mean: 0.608
tea-tasting, test data (both arms), orders per user over 14 days, SD: 1.176
tea-tasting, relative effect detectable at 80% power, pre-period data at 50,000 users: 5.0%
```

The plan's mean and standard deviation come from the 28 days before any test, split into two 14-day windows so that each matches the 14 days the test reads. The two halves give one mean and one standard deviation of orders per user over a 14-day window. The mean is 0.577 orders per user and the standard deviation is 1.152. A 5% relative effect is 0.029 orders per user.

For means, a 5% relative effect at 80% power needs 24,984 users per arm. Solving the same equation with statsmodels' `NormalIndPower`, which works in the standardised effect (the effect divided by σ), gives 24,984 per arm. The example asserts that the two agree, so a change to either fails the run.

The same question for a rate uses the share of users with at least one order in the window. That share is 0.310 before the test, and a 5% relative effect on it needs 14,166 users per arm. The formula for a rate uses the rates' binomial variances, pooled under no effect and separate under the effect, not a single standard deviation, so its number is not a like-for-like comparison with the mean's.

`free-delivery-threshold` is planned at 50,000 users, both arms together. At 5% and 80% power, the formula needs 49,968 users in total, so the plan's users cover it, with the formula's figure rounded up to the next thousand, because a random split rarely puts exactly half the users in each arm. [Chapter 5](#choose-and-compute-the-metrics) starts from that plan.

The `reorder-button` test is the case that was never sized. Its 20,000 per arm can detect a relative effect of 5.6% at 80% power. Its power for a 5% effect on the planning mean is 0.71, so a test this size would find that effect in most runs but not in all of them. The [decisions for the first test](#decisions-for-the-first-test) rested on a number nobody had computed, and this is the number.

The library check runs the other way. tea-tasting's `Experiment.solve_power`, asked for the relative effect that 80% power detects on the users of `free-delivery-threshold`, returns 4.8%. That is not the 5.0% this chapter plans on, and the gap is not a disagreement. tea-tasting computes the relative effect against the mean of the data it is given, here both arms of the test, whose mean is 0.608 against the planning mean given above, so the same absolute effect is a smaller relative one. The test's SD, 1.176, is a little higher than the plan's, which on its own would raise the figure. Given the pre-period's data for the same number of users, the library returns 5.0%, the formula's figure.

Later chapters reuse this equation. [Chapter 6](#reduce-variance-with-what-you-knew) shrinks σ with pre-test history, which is how it saves users. [Chapter 7](#stop-early-without-fooling-yourself) reports each stopping rule's power at these users and this MDE. [Chapter 8](#test-many-metrics-and-variants) applies it at half the level, and [chapter 9](#cities-as-clusters) with a design effect, for a test that assigns whole cities.

## Power by simulating the app {#power-by-simulating-the-app}

The formula gives an answer under an assumption that the difference in means is close to normal. A simulation answers the question directly: of many tests of a given size, how many come out significant when the change is there?

Each simulated test draws its users with replacement from the population of [the reorder button's test](#test-one-change-on-the-app). Control draws come from every sampled user's simulated orders without the change, and treatment draws from their orders with it. Every test is therefore a fresh sample of that population, and the spread of the estimates is the sampling spread of a test with that many users. The simulator's own randomness is fixed in the pool, so the runs differ only by which users the draws pick.

The share of 1,000 simulated tests that come out significant, at three sizes, sits beside the formula's power at the same sizes.

Example `power-by-simulation` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""The share of simulated reorder-button tests that come out significant at three sizes, against the power the formula
gives, with the free-delivery-threshold plan's size marked on the figure.

The simulator's outcomes for the reorder-button population are the pool each test draws from (power.simulated_tests
says how). The planted effect is +5%, so the share of significant tests is the power for that effect.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import plans, power, stats, world
from lib.figures import ACCENT, INK, MUTED, new_figure, save

RUNS = 1_000
SIZES = (20_000, 25_000, 40_000)  # users per arm
ALPHA = 0.05

control_pool, treatment_pool = power.experiment_pools("reorder-button")
sd = control_pool.std(ddof=1)  # the formula's SD: orders per user over 14 days, without the change, across all sampled users

truth_control, truth_treatment = world.expected_means("reorder-button", "orders_per_user")
true_diff = world.expected_difference("reorder-button", "orders_per_user")
true_rel = true_diff / truth_control
print(f"control orders per user, 14 days, SD: {sd:.3f}")
print(f"true effect (simulator): {true_diff:+.3f} orders per user")
print(f"true effect (simulator), relative: {true_rel:+.1%}")
# The planted relative effect (plan truth.toml) is +5%, and the model expectation agrees to a tenth of a point.
assert abs(true_rel - plans.load_truth("reorder-button")["truth"]["orders_per_user"]["relative"]) < 0.001

# The planned size is the free-delivery-threshold plan's: its population over two arms.
planned = plans.load_plan("free-delivery-threshold")["population_size"] // 2
assert planned in SIZES
print(f"planned size, free-delivery-threshold, users per arm: {planned:,}")

# One stream for all three sizes, so each size's draws follow the previous size's in a fixed order.
rng = world.stream("example/power-by-simulation")
shares = {}
for n in SIZES:
    significant = power.significant_tests(control_pool, treatment_pool, n, rng, RUNS, ALPHA)
    shares[n] = significant / RUNS
    # The 95% interval for a share, from the Wilson score method, which stays inside 0 and 1 at small counts.
    low, high = power.wilson_interval(significant, RUNS)
    print(f"significant at {n:,} per arm, share of {RUNS:,} simulated tests: {shares[n]:.1%} "
          f"[{low:.1%}, {high:.1%}], n {RUNS:,} tests")
    print(f"formula power at {n:,} per arm: {stats.power_means(true_diff, sd, n):.2f}")
    assert abs(shares[n] - stats.power_means(true_diff, sd, n)) < 0.05

print(*(f"formula power at {n:,} per arm: {stats.power_means(true_diff, sd, n):.2f}" for n in (5_000, 50_000)), sep="\n")

# The figure: the formula's power from 5,000 to 50,000 users per arm, the simulated shares, and the planned size.
users = np.arange(5_000, 50_001, 500)
fig, ax = new_figure()
ax.plot(users, [stats.power_means(true_diff, sd, n) for n in users], color=INK, label="formula")
ax.scatter(SIZES, [shares[n] for n in SIZES], color=ACCENT, zorder=3, label=f"simulated, {RUNS:,} tests")
ax.axvline(planned, color=MUTED, linestyle="--", linewidth=1)
ax.text(planned + 600, 0.06, f"planned: {planned:,}", color=MUTED)
ax.set(ylim=(0, 1), xlabel="users per arm", ylabel="power (share significant)")
ax.xaxis.set_major_formatter("{x:,.0f}")
ax.legend(loc="upper left")
save(fig, "power-against-users")
```

Output:

```text
control orders per user, 14 days, SD: 1.151
true effect (simulator): +0.030 orders per user
true effect (simulator), relative: +5.0%
planned size, free-delivery-threshold, users per arm: 25,000
significant at 20,000 per arm, share of 1,000 simulated tests: 72.7% [69.9%, 75.4%], n 1,000 tests
formula power at 20,000 per arm: 0.73
significant at 25,000 per arm, share of 1,000 simulated tests: 79.8% [77.2%, 82.2%], n 1,000 tests
formula power at 25,000 per arm: 0.82
significant at 40,000 per arm, share of 1,000 simulated tests: 93.8% [92.1%, 95.1%], n 1,000 tests
formula power at 40,000 per arm: 0.95
formula power at 5,000 per arm: 0.25
formula power at 50,000 per arm: 0.98
figure: figures/power-against-users.svg
```

The printed truth is the effect the simulator was built with, its expected value: +0.030 orders per user, which is +5.0% relative.

The share of significant tests rises with the users per arm, from 72.7% [69.9%, 75.4%], n 1,000 tests at 20,000 per arm to 93.8% [92.1%, 95.1%], n 1,000 tests at 40,000. The formula gives 0.73 and 0.95 at those sizes. Each simulated share lies within five points of the formula, which the example asserts. The middle size, 25,000 per arm, is the planned size of `free-delivery-threshold`.

Figure 4.1 draws the formula's curve from 5,000 to 50,000 users per arm, the three simulated shares, and a dashed line at the planned 25,000 per arm. The formula's power rises from 0.25 at 5,000 users per arm to 0.98 at 50,000, climbing fastest below 20,000 and flattening as it nears full power.

*Figure 4.1. Power against users per arm, with the planned size marked.*

![Power against users per arm: a formula curve rises with users, and three simulated shares lie near it, with the planned size marked.](https://rollingedition.ai/books/experimentation-and-ab-testing/2027.01.3/figures/power-against-users.svg)

For this pool the simulation and the formula agree. The simulation needs no assumption about that shape, so it can size a test whose analysis has no formula, provided the test inside the loop is the one the real test will use.

## Variances from real metrics {#variances-from-real-metrics}

The simulator gives one set of spreads, and they are its own. A team sizing a test needs spreads from metrics that real apps measure. The ASOS Digital Experiments Dataset is a public archive of such metrics. [Liu and colleagues (2021)](https://arxiv.org/abs/2111.10198) describe it: results from real online experiments run by ASOS.com, the online fashion retailer. The archive holds 396 series, each one an experiment's variant and one of four metrics, across 99 treatments. The dataset's documentation gives each metric's type (binary, count, count, non-negative real) but not its name or unit, so this chapter numbers them 1 to 4.

Each series is a sequence of checkpoints. The paper describes the checkpoints as cumulative from the start of the experiment, but not every series behaves that way. In 8 of the 396 series the treatment count falls at a checkpoint. So the example never adds rows down a series. It reads each series at its own final checkpoint, and it says so in its docstring.

For each metric, the example gives the median of the control arm's per-user variance across its series, and the users per arm that a 1% relative effect would need at 80% power from that variance.

Example `asos-variances` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""The four unnamed ASOS metrics: each comparison's per-user variance at its final time point, and the users per arm a
1% lift needs at 80% power from that variance.

Every series (experiment, variant, metric) is read at its own last time point, because counts are not cumulative in
every series. Series whose final row has no control variance are skipped and counted; the datasheet's own count of
missing variances is not used here.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np

from lib import power, stats

SERIES = ["experiment_id", "variant_id", "metric_id"]


def treatments(frame):
    """The number of distinct experiment-variant pairs in a frame: each pair is one treatment."""
    return frame[["experiment_id", "variant_id"]].drop_duplicates().shape[0]


raw = power.load_asos()
final = power.asos_final(raw)

print(f"series (experiment, variant, metric): {len(final):,}")
print(f"treatments (experiment and variant): {treatments(final)}")

# Missing variances at any time point, against the final time point alone.
missing_any = raw[raw.variance_c.isna() | raw.variance_t.isna()]
print(f"series with a missing variance at some time point: {len(missing_any[SERIES].drop_duplicates())} "
      f"({treatments(missing_any)} treatments)")
skipped = final[~final.has_control_variance]
print(f"series skipped, no control variance at the final time point: {len(skipped)} ({treatments(skipped)} treatments)")
assert set(map(tuple, skipped[SERIES].to_numpy())) <= set(map(tuple, missing_any[SERIES].to_numpy()))

# Treatment counts fall at one time point in some series, so the final time point is not a sum of the rows above it.
ordered = raw.sort_values(SERIES + ["time_since_start"], kind="stable")
falls = ordered.groupby(SERIES)["count_t"].diff() < 0
print(f"series where the treatment count falls at a time point: {len(ordered.loc[falls, SERIES].drop_duplicates())}")

kept = final[final.has_control_variance].copy()
print(f"series used: {len(kept):,}")

# A 1% lift is 1% of the control mean, and the SD is the square root of the control's per-user variance.
kept["users_per_arm"] = [stats.sample_size_means(0.01 * mean, np.sqrt(var))
                         for mean, var in zip(kept.mean_c, kept.variance_c)]
for metric, rows in kept.groupby("metric_id"):
    print(f"metric {metric}, median per-user variance over {len(rows)} series: {rows.variance_c.median():,.3f}")
    print(f"metric {metric}, median users per arm for a 1% lift at 80% power: {int(np.median(rows.users_per_arm)):,}")
```

Output:

```text
series (experiment, variant, metric): 396
treatments (experiment and variant): 99
series with a missing variance at some time point: 34 (12 treatments)
series skipped, no control variance at the final time point: 15 (5 treatments)
series where the treatment count falls at a time point: 8
series used: 381
metric 1, median per-user variance over 99 series: 0.158
metric 1, median users per arm for a 1% lift at 80% power: 639,062
metric 2, median per-user variance over 94 series: 0.768
metric 2, median users per arm for a 1% lift at 80% power: 1,191,407
metric 3, median per-user variance over 94 series: 11.289
metric 3, median users per arm for a 1% lift at 80% power: 1,635,170
metric 4, median per-user variance over 94 series: 7,032.012
metric 4, median users per arm for a 1% lift at 80% power: 1,847,159
```

Some series lose their variance, and the example counts how many before it reads any series. The dataset has 396 series in all, and the counts here are of series, with treatments in brackets. Empty variance cells at some checkpoint leave 34 (12 treatments) with a gap. Read only at the final checkpoint, the example skips 15 (5 treatments), because their control variance is empty there. That leaves 381 series at their final checkpoint. The datasheet's own count is 5 of its treatments with missing variances. The final-checkpoint skips touch 5 treatments and the gaps at any checkpoint touch 12, and the datasheet does not say which of the two it counts, so this chapter reports both.

The spreads differ by metric, and so do the users they need. The median variance for metric 1 is 0.158, and the median of the series' users per arm for a 1% relative effect is 639,062. For metric 4 the median variance is 7,032.012, and the same effect needs 1,847,159. The effect is relative, so these counts depend on each metric's mean as well as its spread; a plan takes the variance and mean of its own metric.

The archive has no known true effect for any of its series, so nothing here checks a test. These are planning spreads. They tell a team what a metric like these costs in users, and they do not say that any treatment in the archive worked or failed.

## Whole weeks and the plan {#whole-weeks-and-the-plan}

A test's length is the last sizing decision, and it is the one most often set by the calendar. The book's convention is whole weeks, and we recommend it for a reason that comes from the app rather than from the formula. In the simulator's app, the busiest weekday is Saturday 0.045 orders per user per day and the quietest Sunday 0.034 orders per user per day, so a test that ends mid-week reads a different mix of weekdays from one that ends on a Sunday. Whole weeks give an estimate that describes a full week of the app.

The planning window in [the sample-size example](#sample-size-by-formula) is also whole weeks. Its two 14-day halves of the pre-period give the standard deviation and the mean, and each half holds every weekday twice, as the test does, so the planning mean and the test's mean describe the same mix of days. The planning halves and the test both start on a Monday (checked: yes), so the plan's MDE and its users refer to one window.

A longer test changes the window, so the plan reads its mean and standard deviation over a pre-period window of the new length and sizes again. To get more users, the team widens the population.

**Working rule:** Choose the duration in whole weeks, at least one, and write it into the plan with the users, the MDE and the power, for every plan. A metric with no weekly cycle may run in days, but the plan says so. Then check the users with the formula.

## Underpowered tests exaggerate {#underpowered-tests-exaggerate}

A test with too few users for its MDE can still come out significant, and when it does, its estimate is likely to be too large. Make a guess first: among the significant results from 2,500 users per arm, how far past the true effect will the average one land?

Two errors name what happens. A type M error, where M stands for magnitude, is a statistically significant estimate that exaggerates the true effect. The lower a test's power, the larger the exaggeration tends to be, so a win from a small test usually promises too much. The exaggeration is measured as the mean significant estimate, using the signed estimates, divided by the true effect, so a value of 2 means that the significant estimates average twice the effect.

A type S error, where S stands for sign, is a statistically significant estimate that points the wrong way, such as a gain from a change that does harm. It's rare when a test has enough users, and becomes more likely as the test's power falls.

[Gelman and Carlin (2014)](https://doi.org/10.1177/1745691614551642) define both errors for significant results and show that exaggeration grows as power falls. Their exaggeration ratio averages the estimates' absolute values, so it differs from this book's only when some estimates have the wrong sign. The [Primer](https://rollingedition.com/primer-on-search-relevance/s/size-tests-with-power) quotes Kohavi and colleagues to the same effect: a significant finding from a low-power test is likely to highly exaggerate the effect's size.

The mechanism is short. A small test is significant only when its estimate happens to be large, so the estimates that clear the threshold are the large ones. The simulation shows how large.

Example `underpowered-wins` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""Among the simulated reorder-button tests that come out significant, how far the estimates overshoot the true effect
and how often they point the wrong way, at sizes below and at the planned size.

The tests are the ones power-by-simulation draws, from the same pool. Exaggeration (type M) is the mean significant
estimate over the true effect; a significant estimate with the wrong sign is a type S error.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
import numpy as np
from scipy import stats as sps

from lib import power, world

RUNS = 1_000
SIZES = (2_500, 5_000, 10_000, 25_000)  # users per arm; the last is the planned size
ALPHA = 0.05

run = world.run_experiment("reorder-button")
test = run.days >= 0  # the 14 test days
control_pool = run.tables["control"].orders[:, test].sum(axis=1).astype(float)
treatment_pool = run.tables["treatment"].orders[:, test].sum(axis=1).astype(float)

# The truth the estimates are measured against: the model's expected difference, which the planted +5% produces.
true_diff = world.expected_difference("reorder-button", "orders_per_user")
print(f"true effect (simulator): {true_diff:+.3f} orders per user")

rng = world.stream("example/underpowered-wins")
for n in SIZES:
    diffs, pvalues = power.simulated_tests(control_pool, treatment_pool, n, rng, RUNS, ALPHA)
    significant = pvalues < ALPHA
    kept = diffs[significant]
    k = len(kept)
    low, high = sps.binomtest(k, RUNS).proportion_ci(confidence_level=0.95, method="wilson")
    print(f"significant at {n:,} per arm, of {RUNS:,} tests: {k:,} ({k / RUNS:.1%} [{low:.1%}, {high:.1%}])")
    # The interval for the mean estimate is 1.96 standard errors either side, divided by the true effect.
    exaggeration = kept.mean() / true_diff
    half_width = 1.96 * kept.std(ddof=1) / np.sqrt(k) / true_diff
    print(f"mean exaggeration, significant tests at {n:,} per arm: {exaggeration:.2f}x "
          f"[{exaggeration - half_width:.2f}, {exaggeration + half_width:.2f}], n {k} significant")
    wrong_sign = int(np.count_nonzero(significant & (diffs < 0)))
    low, high = sps.binomtest(wrong_sign, k).proportion_ci(confidence_level=0.95, method="wilson")
    print(f"wrong sign among significant tests at {n:,} per arm: {wrong_sign:,} of {k} significant "
          f"({wrong_sign / k:.1%} [{low:.1%}, {high:.1%}])")
```

Output:

```text
true effect (simulator): +0.030 orders per user
significant at 2,500 per arm, of 1,000 tests: 153 (15.3% [13.2%, 17.7%])
mean exaggeration, significant tests at 2,500 per arm: 2.60x [2.43, 2.76], n 153 significant
wrong sign among significant tests at 2,500 per arm: 5 of 153 significant (3.3% [1.4%, 7.4%])
significant at 5,000 per arm, of 1,000 tests: 234 (23.4% [20.9%, 26.1%])
mean exaggeration, significant tests at 5,000 per arm: 2.02x [1.97, 2.07], n 234 significant
wrong sign among significant tests at 5,000 per arm: 0 of 234 significant (0.0% [0.0%, 1.6%])
significant at 10,000 per arm, of 1,000 tests: 439 (43.9% [40.9%, 47.0%])
mean exaggeration, significant tests at 10,000 per arm: 1.47x [1.45, 1.50], n 439 significant
wrong sign among significant tests at 10,000 per arm: 0 of 439 significant (0.0% [0.0%, 0.9%])
significant at 25,000 per arm, of 1,000 tests: 809 (80.9% [78.3%, 83.2%])
mean exaggeration, significant tests at 25,000 per arm: 1.10x [1.08, 1.12], n 809 significant
wrong sign among significant tests at 25,000 per arm: 0 of 809 significant (0.0% [0.0%, 0.5%])
```

The smaller the test, the further its significant estimates overshoot. The run has 1,000 simulated reorder-button tests at each of 2,500, 5,000, 10,000 and 25,000 users per arm, measured against the effect the simulator was built with, +0.030 orders per user. At 2,500 per arm, the significant tests number 153 (15.3% [13.2%, 17.7%]), and their mean is 2.60x [2.43, 2.76], n 153 significant, as a multiple of the true effect. At 25,000 per arm the mean is 1.10x [1.08, 1.12], n 809 significant. The small tests' wins are the ones to distrust, because they overstate the effect by the most.

The sign is the other error. Among the significant estimates at 2,500 per arm, the wrong sign is 5 of 153 significant (3.3% [1.4%, 7.4%]). At 5,000 per arm it is 0 of 234 significant (0.0% [0.0%, 1.6%]), and at 25,000 per arm it is 0 of 809 significant (0.0% [0.0%, 0.5%]). These runs have one true effect and one pool, so the counts describe this effect and not a general rate for small tests.

The 25,000 line is the free-delivery plan's per-arm size, and the smaller sizes show what an underpowered test looks like. The run shows the effect of size.

## When a test is sized too late {#when-a-test-is-sized-too-late}

The sizing so far assumes the plan is written before the data arrive. In practice it is often written after. A team that has a result in hand is tempted to choose its MDE from the result, so that the test appears to have been sized for the effect it found.

That turns the MDE from a plan into a description of the test that happened. A test with 20,000 users per arm has an MDE of 5.6% on the `reorder-button` test, as [the sample-size example](#sample-size-by-formula) computes, and a team that writes a target below the MDE after the data is claiming a power that the test did not have when it started. The result that clears its threshold in a small test then looks like a win that the team designed, when [the section on underpowered tests](#underpowered-tests-exaggerate) shows that the significant results of small tests are the ones most overstated.

The fix is in the order of work. Write the users, the MDE and the power in the plan before the test starts, and when the data arrive, read the test's interval together with its size. The readout reports the MDE that the plan wrote down, not one computed from the result.

## Decisions on sizing {#decisions-on-sizing}

The chapter makes five decisions, and the book uses them throughout.

- Size every test before it starts, from the planning standard deviation and mean taken from history, and write the users, the power and the MDE in the plan. The book sizes two-sided at a 5% level and 80% power.
- State the MDE as a relative effect of the planning mean, to one decimal place, as the sized plans do.
- Compute the users with the formula, and check it against a second library once for each plan. Give the library the planning data, because a library that reads the test's own data divides by a different mean.
- Choose the duration in whole weeks, and write it in the plan.
- Do not read an MDE as the effect the team expects, and do not take a significant result from a small test at face value. Read its interval with its size.

A test is sized for the smallest effect that would change the decision, before any data arrive, and a test too small for the true effect overstates the effects it finds significant. The next chapter picks and computes the metrics that the decision rests on, for the test this chapter sized.

**Working rule:** Before the test starts, compute the users for the smallest effect that would change the decision. If the users are not there, lengthen the window, which changes the planning mean and SD, or widen the population, and leave the MDE as it was written.
