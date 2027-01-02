---
title: "Experimentation and A/B Testing"
chapter: "Test one change on the app"
chapter_id: test-one-change-on-the-app
book: experimentation-and-ab-testing
edition: 2027.01.4
verified: 2027-01-02
edition_code: G0NA-KM16
canonical: https://rollingedition.com/experimentation-and-ab-testing/test-one-change-on-the-app
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Test one change on the app,” chapter 1 of Experimentation and A/B Testing, Edition 2027.01.4, examples passed Jan 2, 2027. By Rolling Edition, https://rollingedition.com/experimentation-and-ab-testing/test-one-change-on-the-app. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Test one change on the app

By the end of this chapter you can run a two-week A/B test on an app, read its first estimate with a 95% interval, and say what is still rough about that estimate.

The product team wants to know which changes help. This week's candidate is a button on the home screen that reorders a user's last basket. Users who press it might order more. But a comparison of users who pressed it with users who didn't would mix the button's effect with everything else that makes a user press it, and afterwards nobody can separate the two. So the team needs a comparison in which the button is the only difference between the groups. Then it needs to know how large the difference is, and how sure it can be of that size.

This chapter builds the whole method once, roughly: a plan, a split of users into two groups, two weeks of the app, a comparison of the groups, and a first readout. Each later chapter makes one part of it solid. The last section lists what is still rough, with the chapter that fixes each item.

## The app and the question {#the-app-and-the-question}

Every number in this chapter comes from one grocery-delivery app, which the book calls the app. Users order groceries, and couriers deliver them in three cities: North, Harbour and Hill. The product team ships changes every week, and this chapter follows its test of the reorder button. The measure is orders per user: the completed orders that users place during the test, divided by the number of users in the test.

The fair comparison is one in which the team doesn't choose who sees the button. An experiment, in product work, is a planned test in which a change is given to some users, or some cities, chosen at random. The groups then differ only by the change and by chance, so comparing them gives an estimate of what the change does. The plan is written down before any data arrive.

This chapter runs the kind with two versions. An A/B test, or controlled experiment, compares two versions of something, such as a web page, by giving each to a random share of the users and measuring the same thing for both. Because the shares are random, a difference larger than chance would explain can be put down to the change. Here the two versions are the unchanged app and the app with the button, and the measure is a metric chosen before the test starts.

An arm is one of the versions being compared in an experiment, such as the current version or a proposed change, together with the users or items that get it. Each user is in exactly one arm, and the test compares the arms' measures. This test has two arms. The control is the group in an experiment that keeps the current version, while the treatment group gets the change. Comparing the two gives an estimate of what the change did. The treatment is the change that an experiment tests, such as a new checkout page, and also the group that gets it, which is compared with the control group. In this test, the control keeps the app as it is, and the treatment is the reorder button and the arm that gets it.

The unit of randomisation, or unit, is what an experiment assigns to one group or another, such as a user, a session or a city. Counting a smaller unit as independent, such as each session of an assigned user, usually makes a result look more certain than it is. Here the unit is the user, and [chapter 3](#assign-users-and-check-the-split) explains why the choice of unit matters.

A potential outcome is the result a person would have under one condition, such as with a change or without it, whether or not that is the condition they got. Everyone has one for each condition, but only one is ever seen, so effects must be estimated from groups. Each user of the app has two: the orders the user would place with the button, and the orders the user would place without it. The average treatment effect is the mean, over the users in the test, of the difference between those two. A real test puts each user in one arm, so the other half is always missing. The method in this chapter estimates the average from the half that is seen. Chance is what lets the seen half stand for the whole. Because each user's arm is left to chance, each arm's users are a fair sample of all the test's users. So each arm's mean estimates what all of them would do under that version, and the difference between the two means estimates the average treatment effect. The arms still differ by chance in which users they hold, and the interval later in the chapter accounts for that.

This book's app is simulated, and that matters for every number that follows. The simulator is a model in the book's code that creates users and generates their sessions, baskets and orders. It plants a known effect in the reorder button's test, so it can print the effect it was built with, on a line labelled `true effect (simulator)`: the expected difference in orders per user, averaged over the simulator's random draws. A real app would not print one. Every estimate here is therefore an estimate of an effect the simulator planted. The claims are about the method, not about a product.

For A/B tests on search rankings, the Primer on Search Relevance covers the method in [its A/B test section](https://rollingedition.com/primer-on-search-relevance/s/run-an-ab-test), and covers interleaving, which compares two rankings, in [its interleaving section](https://rollingedition.com/primer-on-search-relevance/s/team-draft-interleaving). This book doesn't cover search rankings.

## Give each user one arm {#give-each-user-one-arm}

Before any orders arrive, the plan says which users see which arm. These are the lines of the `reorder-button` plan that this chapter uses, with their comments left out:

```toml
name = "reorder-button"
hypothesis = "Showing a 'reorder your last basket' button on the home screen raises completed orders per user over two weeks."
unit = "user"
analysis_unit = "user"
hash_salt = "reorder-button"
arms = ["control", "treatment"]
shares = [0.5, 0.5]
population_size = 40000
sizing = "none"
duration_days = 14
whole_weeks = true
primary_metric = "orders_per_user"
guardrail_metrics = ["delivery_minutes_per_order", "cancellation_rate"]
decision_rule = "ship if the primary's interval is above zero and each guardrail is within its margin; iterate if the primary is positive but the interval includes zero; stop otherwise"
```

Three lines set the split. The arms are control and treatment, with half the users each. The salt is `reorder-button`, the experiment's own name, and the salt is what turns each user into an arm. The plan also says the test is not sized: `sizing = "none"`. Its 40,000 users are a sample, drawn before the test, of the users who opened the app at least once in the four weeks before it. Every one of them counts in the comparison, including the few who don't open the app during the test and so place no orders. Nobody worked out from a target effect that the test needed that many, and [chapter 4](#size-a-test-before-it-starts) works out what they can detect.

The rule itself is simple. The assignment turns each user's ID into one of 10,000 numbered buckets, and each arm takes a range of buckets. Control takes the lower half and treatment the upper half. The salt is mixed into the number, so two experiments split the same users independently of each other. The same ID with the same salt always lands in the same bucket, so a user keeps one arm across every visit. The hash behaves like a random assignment. A user's bucket is unrelated to anything about the user, the order of the IDs included. That matters because the IDs are sequential, and a rule such as 'low IDs to control' would also depend only on the ID, but it would put older users in one arm and newer users in the other. With the hash, the arms differ only by chance, and [chapter 3](#assign-users-and-check-the-split) checks that they do.

Keeping a user in one arm across visits is the reason to hash the ID rather than toss a coin on each visit. A coin tossed once per user would keep the arm too, but every visit would then need the stored table, and the hash gives the same arm from the ID alone. Tang and colleagues made the same argument in their 2010 paper on experiment infrastructure, where a user should get a consistent experience over successive queries. Their method keyed the assignment on a cookie. This book keys it on the user's ID, which is the book's own choice ([Tang et al., 2010](https://doi.org/10.1145/1835804.1835810)).

Example `assign-by-hash` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.4:

```python
"""Split the reorder-button users into arms by hashing their IDs, and check that a second run gives the same arms.

The salt, the arm names and the shares come from the experiment's plan. The first user's arm is checked against
its bucket, so the printed split can be read back to the rule that made it.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
from lib import assign, plans, world

plan = plans.load_plan("reorder-button")
users = world.population("reorder-button").users.ids  # the experiment's 40,000 users, sorted by ID
arms = assign.assign_arms(users, plan["hash_salt"], plan["arms"], plan["shares"])
again = assign.assign_arms(users, plan["hash_salt"], plan["arms"], plan["shares"])  # a second run, same inputs

print(f"users: {len(users):,}")
for arm in plan["arms"]:
    count = int((arms == arm).sum())
    print(f"{arm} users: {count:,} ({count / len(users):.1%})")

# The first arm takes the lower buckets: with shares 0.5 and 0.5 of 10,000 buckets, buckets 0 to 4,999 are control.
first = users[0]
bucket = assign.bucket(first, plan["hash_salt"])
print(f"first user's bucket: {bucket:,} of 10,000")
assert arms[0] == ("control" if bucket < 5_000 else "treatment")

changed = int((arms != again).sum())
print(f"users whose arm changed on a second run: {changed}")
assert changed == 0
```

Output:

```text
users: 40,000
control users: 19,912 (49.8%)
treatment users: 20,088 (50.2%)
first user's bucket: 7,404 of 10,000
users whose arm changed on a second run: 0
```

The split is close to even, and a second run gives the same arms. Of 40,000 users, 19,912 (49.8%) are in control and 20,088 (50.2%) in treatment. On the second run, 0 users changed arm.

The example also checks one user against the rule. The first user's bucket is 7,404 of 10,000, in the upper half, so that user is in treatment. The example's assertion fails the run if the rule and the output disagree. [Chapter 3](#assign-users-and-check-the-split) shows what a change of salt would do to a test in progress.

## Run two weeks of the app {#run-two-weeks-of-the-app}

With every user in an arm, the test can run. Its window is 14 days, days 0 to 13. That is two whole weeks, so every day of the week appears twice. The 28 days before the test are history. An order placed on day -1 is recorded by the app but is not part of this test, so the example drops the history days before it counts anything. The analysis sets them aside; [chapter 5](#capping-heavy-tails) reads them first, and [chapter 6](#a-covariate-measured-before-the-test) adjusts with them.

The simulator gives each user one set of random numbers and uses it under both arms. Each user therefore has both potential outcomes, and the difference between them is the planted change and nothing else. A real test has no such thing. It sees one arm for each user, and the other arm's outcome is missing for good.

Example `simulate-two-weeks` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.4:

```python
"""Simulate two weeks of the reorder-button test and count users, sessions and orders in each arm.

Both arms draw from the same random numbers for every user and day, so each user's two potential outcomes differ only
by the planted change. Only the 14 test days (0 to 13) are counted; the 28 days before them are history that the
analysis will use later.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
from lib import world

run = world.run_experiment("reorder-button")
observed = run.observed
test = run.days >= 0  # the test days; the negative days are history

print(f"test days: {int(test.sum())}")
for arm in sorted(set(observed.arm.tolist())):
    rows = observed.arm == arm
    print(f"{arm} users: {int(rows.sum()):,}")
    print(f"{arm} sessions: {int(observed.sessions[rows][:, test].sum()):,}")
    # Sessions per user, so the arms can be compared when their sizes differ.
    print(f"{arm} sessions per user: {int(observed.sessions[rows][:, test].sum()) / int(rows.sum()):.3f}")
    print(f"{arm} orders: {int(observed.orders[rows][:, test].sum()):,}")
```

Output:

```text
test days: 14
control users: 19,912
control sessions: 433,263
control sessions per user: 21.759
control orders: 11,796
treatment users: 20,088
treatment sessions: 433,140
treatment sessions per user: 21.562
treatment orders: 12,558
```

After two weeks the treatment arm has more completed orders, but it also has more users, so the totals alone don't say which arm ordered more often. Control has 19,912 users and treatment has 20,088. Control placed 11,796 completed orders over the two weeks, and treatment placed 12,558.

Sessions per user are a check on that. Users in the two arms opened the app about as often, so the extra orders don't come from one arm having more active users: 21.759 sessions per user in control and 21.562 in treatment. The next section divides each arm's orders by its users, which is the measure the plan names.

## Compare the two arms {#compare-the-two-arms}

The plan's measure is orders per user, not orders, and the arms are different sizes. So the comparison divides each arm's orders by its users.

Give each user one number: the orders that user completed in the test. Each arm then has a mean of those numbers, and the difference between the two means is the estimate. The mean by itself doesn't say how far to trust the difference. Users differ a lot in how often they order, so the mean over many users still moves from one test to the next. Two numbers say how far to trust the difference. Its 95% interval comes from a procedure that, over re-runs of the test, covers the true effect 95% of the time. Its p-value is the probability, if the button did nothing, of a difference at least as large as the one measured. [Chapter 2](#tell-a-difference-from-noise) builds both by hand before anything else.

This chapter gets the interval the quick way, with the normal approximation. Each arm's standard error is its sample standard deviation divided by the square root of its number of users. The two standard errors combine into one for the difference, as the square root of the sum of their squares. The interval is the difference plus or minus 1.96 of those standard errors, because 1.96 standard errors on either side of its centre hold 95% of a normal distribution. The p-value uses the same pieces: divide the difference by its standard error, and take the share of the normal distribution that lies further from zero than that, on both sides. The book's shared function, `lib.stats.difference`, does this, and the example calls it. It is in `examples/lib/stats.py`.

Example `compare-orders` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.4:

```python
"""Compare orders per user between the two arms of the reorder-button test: the difference, its 95% interval and p-value.

The interval and p-value come from the normal approximation in lib.stats.difference. scipy's Welch t-test is printed
beside them as a check. The simulator's true effect is printed last and is never used by the analysis.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
from dataclasses import replace

from scipy import stats as sps

from lib import metrics, plans, stats, world


def p_text(p):
    """The p-value as the book prints it: three decimals, or "< 0.001" below that."""
    return f"{p:.3f}" if p >= 0.001 else "< 0.001"


run = world.run_experiment("reorder-button")
test = run.days >= 0  # the 14 test days
# orders_per_user sums every day in the table it is given, so the history days are dropped first.
window = replace(run.observed, orders=run.observed.orders[:, test])
per_user = metrics.orders_per_user(window, ["control", "treatment"])
control, treatment = per_user["control"], per_user["treatment"]

est = stats.difference(control, treatment)  # treatment minus control
welch = sps.ttest_ind(treatment, control, equal_var=False)  # Welch: unequal variances, as the standard error assumes

print(f"control orders per user: {control.mean():.3f}")
print(f"treatment orders per user: {treatment.mean():.3f}")
print(f"difference: {est.diff:+.3f} orders per user")
print(f"relative difference: {est.diff / control.mean():+.1%}")
print(f"95% interval: [{est.low:.3f}, {est.high:.3f}]")
print(f"n: {est.n_a:,} control, {est.n_b:,} treatment")
print(f"p-value: {p_text(est.p)}")
print(f"scipy p-value (Welch): {p_text(welch.pvalue)}")
assert abs(est.p - welch.pvalue) < 0.01  # the normal approximation agrees with scipy at this size

# The planted truth: model expectations over the test, computed by the simulator, not estimated from the draws.
truth_control, truth_treatment = world.expected_means("reorder-button", "orders_per_user")
true_diff = world.expected_difference("reorder-button", "orders_per_user")
true_rel = true_diff / truth_control
print(f"true effect (simulator): {true_diff:+.3f} orders per user")
print(f"true effect (simulator), relative: {true_rel:+.1%}")
# The planted multiplier (plan truth.toml) and the model expectation agree to a tenth of a point.
assert abs(true_rel - plans.load_truth("reorder-button")["truth"]["orders_per_user"]["relative"]) < 0.001
```

Output:

```text
control orders per user: 0.592
treatment orders per user: 0.625
difference: +0.033 orders per user
relative difference: +5.5%
95% interval: [0.010, 0.056]
n: 19,912 control, 20,088 treatment
p-value: 0.005
scipy p-value (Welch): 0.005
true effect (simulator): +0.030 orders per user
true effect (simulator), relative: +5.0%
```

The treatment arm averaged more orders per user, and the interval for the difference is greater than zero on this run. Control averaged 0.592 orders per user over the test, and treatment averaged 0.625. The difference is +0.033 orders per user. Measured against control's unrounded mean, its relative difference is +5.5%.

The 95% interval is [0.010, 0.056], from 19,912 control, 20,088 treatment users. The p-value is 0.005.

As a second check, Welch's t-test from [SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html) at version 1.18.1 gives 0.005, which agrees with the normal approximation's p-value at three decimals, as it should with samples this size ([chapter 2](#tell-a-difference-from-noise) says why). scipy's `ttest_ind` pools the two arms' variances unless it is told not to, so the example passes `equal_var=False` to get Welch's test, which doesn't assume the arms have equal spread. Pooling is a different assumption, and it can give a different p-value on the same data.

The last two lines are the simulator's. The true effect (simulator) is +0.030 orders per user, or +5.0% in relative terms. That is the effect the simulator was built with, its expected value. It is not the exact average of these users' own differences between their two potential outcomes, which lands a little away from it on any one run. The estimate lands close to it. The analysis never read that line, so the closeness is a result to show, not a number that the estimate was tuned to reach. A single run is a single draw, and [chapter 2](#tell-a-difference-from-noise) measures how often an interval built this way covers the true effect when the test is repeated.

## The same steps on an A/A split {#the-same-steps-on-an-a-a-split}

A method is easier to trust once it has been run where the answer is known. An A/A test is one of those checks. It splits users into two arms the way an A/B test does, but gives both arms the same app. Its true effect is zero by construction, so any difference it finds is noise, and a winner from an A/A test is a false one.

Here the lines of `compare-orders` run on the `aa-split` experiment. The check matters because the steps include the assignment, the arithmetic and the readout. If any of them invents a difference, A/A tests show it, since no planted effect can account for it.

Before the example, predict its result. The interval for the difference in [the comparison](#compare-the-two-arms) above has some width, and this split runs the same steps on users who get the same app. Do you expect this split's interval to include zero, and how far from zero do you expect its estimate to land?

Example `aa-split` (Python 3.13.16 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.4:

```python
"""An A/A test: the two arms get the same app, so the planted difference is zero and any estimate is noise.

The lines are those of compare-orders, run on the aa-split experiment. The interval should include zero about
95% of the time over repeated splits; one split shows one draw.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
from dataclasses import replace

from scipy import stats as sps

from lib import metrics, plans, stats, world


def p_text(p):
    """The p-value as the book prints it: three decimals, or "< 0.001" below that."""
    return f"{p:.3f}" if p >= 0.001 else "< 0.001"


run = world.run_experiment("aa-split")
test = run.days >= 0  # the 14 test days
# orders_per_user sums every day in the table it is given, so the history days are dropped first.
window = replace(run.observed, orders=run.observed.orders[:, test])
per_user = metrics.orders_per_user(window, ["control", "treatment"])
control, treatment = per_user["control"], per_user["treatment"]

est = stats.difference(control, treatment)  # treatment minus control
welch = sps.ttest_ind(treatment, control, equal_var=False)  # Welch: unequal variances, as the standard error assumes

print(f"control orders per user: {control.mean():.3f}")
print(f"treatment orders per user: {treatment.mean():.3f}")
print(f"difference: {est.diff:+.3f} orders per user")
print(f"relative difference: {est.diff / control.mean():+.1%}")
print(f"95% interval: [{est.low:.3f}, {est.high:.3f}]")
print(f"n: {est.n_a:,} control, {est.n_b:,} treatment")
print(f"p-value: {p_text(est.p)}")
print(f"scipy p-value (Welch): {p_text(welch.pvalue)}")
assert abs(est.p - welch.pvalue) < 0.01  # the normal approximation agrees with scipy at this size

# No change was planted, so the model expectations of the two arms are equal.
truth_control, truth_treatment = world.expected_means("aa-split", "orders_per_user")
true_diff = world.expected_difference("aa-split", "orders_per_user")
true_rel = true_diff / truth_control
print(f"true effect (simulator): {true_diff:+.3f} orders per user")
print(f"true effect (simulator), relative: {true_rel:+.1%}")
# The planted relative effect (plan truth.toml) is zero, and the model expectation agrees to a tenth of a point.
assert abs(true_rel - plans.load_truth("aa-split")["truth"]["orders_per_user"]["relative"]) < 0.001
```

Output:

```text
control orders per user: 0.594
treatment orders per user: 0.586
difference: -0.008 orders per user
relative difference: -1.3%
95% interval: [-0.030, 0.015]
n: 19,962 control, 20,038 treatment
p-value: 0.502
scipy p-value (Welch): 0.502
true effect (simulator): +0.000 orders per user
true effect (simulator), relative: +0.0%
```

On this A/A split, the estimate is close to zero: the difference is -0.008 orders per user, a relative difference of -1.3%.

Its 95% interval is [-0.030, 0.015], which runs from a negative value to a positive one, so it includes zero. The p-value is 0.502. The simulator's true effect is zero orders per user, as it should be when nothing was planted.

One split is one draw. If an interval is built this way, about 95 in 100 A/A splits should have intervals that include zero, and about 5 in 100 should not. A single split tells you little either way. [Chapter 2](#tell-a-difference-from-noise) measures that rate over many splits, and the readout below depends on that rate being right.

## What the first readout shows {#what-the-first-readout-shows}

A readout is the written summary of a finished experiment: the plan, the results with their uncertainty, and the decision. The team decides from it whether to ship the change, and keeps it as a record of why. This test ends in one too. It gives each estimate with its interval, and the team reads it once, when the planned two weeks are over.

A decision rule is a statement, written before an experiment starts, of what the team will do for each possible result: ship the change, revise it or drop it. Writing it first stops the result from shaping the standard it's judged by. Here it was written before any data arrived: the rule is the `decision_rule` line of the `reorder-button` plan, and its three words are ship, iterate and stop.

The rule reads two kinds of metric. The primary metric is the one measure, chosen before an experiment starts, that the decision about the change rests on. Other metrics can show harm that stops a launch, or help explain the result, but a gain in one of them doesn't make the change a success. Here the primary metric is orders per user. A guardrail metric is a measure that an experiment watches for harm, such as cancellations, while another metric is the one meant to improve. If it gets worse by more than a margin agreed beforehand, the change normally isn't shipped. [Chapter 5](#choose-and-compute-the-metrics) says how the margin is fixed before the data. The plan names two: delivery minutes per order and the cancellation rate.

Example `first-readout` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pytest 9.2.0 · scipy 1.18.1), passing in Edition 2027.01.4:

```python
"""Read the reorder-button test once, after two weeks: each arm's orders per user with its 95% interval, and the figure.

The figure and the printed lines come from the same estimates. Whether the interval for the difference includes
zero is printed as yes or no, and asserted, because the prose says which it is.
"""
import lib  # first: fixes threads and seeds before any numerical library loads
from dataclasses import replace

import numpy as np
from scipy import stats as sps

from lib import metrics, stats, world
from lib.figures import ACCENT, INK, MUTED, new_figure, save

run = world.run_experiment("reorder-button")
test = run.days >= 0  # the 14 test days
# orders_per_user sums every day in the table it is given, so the history days are dropped first.
window = replace(run.observed, orders=run.observed.orders[:, test])
per_user = metrics.orders_per_user(window, ["control", "treatment"])
control, treatment = per_user["control"], per_user["treatment"]

z = sps.norm.ppf(0.975)  # the multiple that leaves 95% of the normal distribution in the middle, about 1.96
means, lows, highs = {}, {}, {}
for arm, values in (("control", control), ("treatment", treatment)):
    se = values.std(ddof=1) / np.sqrt(len(values))  # the standard error of one arm's mean
    means[arm] = values.mean()
    lows[arm], highs[arm] = values.mean() - z * se, values.mean() + z * se
    print(f"{arm} mean: {means[arm]:.3f}")
    print(f"{arm} 95% interval: [{lows[arm]:.3f}, {highs[arm]:.3f}]")
    print(f"{arm} n: {len(values):,}")

est = stats.difference(control, treatment)  # treatment minus control
print(f"difference: {est.diff:+.3f} orders per user")
print(f"difference 95% interval: [{est.low:.3f}, {est.high:.3f}]")
includes_zero = est.low <= 0 <= est.high
print(f"interval includes zero: {'yes' if includes_zero else 'no'}")
assert not includes_zero  # the interval excludes zero on this run; one run still does not settle the question

fig, ax = new_figure()
ax.errorbar([0], [means["control"]],
            yerr=[[means["control"] - lows["control"]], [highs["control"] - means["control"]]],
            fmt="o", color=INK, capsize=4, label="control")
ax.errorbar([1], [means["treatment"]],
            yerr=[[means["treatment"] - lows["treatment"]], [highs["treatment"] - means["treatment"]]],
            fmt="o", color=ACCENT, capsize=4, label="treatment")
# The control mean, dashed and muted, so the treatment's place against it is visible without colour alone.
ax.axhline(means["control"], color=MUTED, linestyle="--", linewidth=1)
ax.set_xticks([0, 1], ["control", "treatment"])
ax.set_xlim(-0.5, 1.5)
ax.set_ylabel("orders per user over 14 days")
save(fig, "orders-per-user-by-arm")
```

Output:

```text
control mean: 0.592
control 95% interval: [0.576, 0.608]
control n: 19,912
treatment mean: 0.625
treatment 95% interval: [0.609, 0.642]
treatment n: 20,088
difference: +0.033 orders per user
difference 95% interval: [0.010, 0.056]
interval includes zero: no
figure: figures/orders-per-user-by-arm.svg
```

Figure 1.1 shows the two arms' means from [the comparison](#compare-the-two-arms) with their intervals. Look at the control's dot first, then the treatment's. The treatment's dot sits higher, and the dashed line marks the control's mean, so the gap can be read against it.

*Figure 1.1. Orders per user in each arm, with each arm's 95% interval; the dashed line is the control mean.*

![Two dots with bars: the treatment's mean sits above the control's, and a dashed line marks the control mean](https://rollingedition.ai/books/experimentation-and-ab-testing/2027.01.4/figures/orders-per-user-by-arm.svg)

The treatment's mean sits above the control's, and the decision rests on the difference's interval, which [the comparison](#compare-the-two-arms) reports. Control's 95% interval is [0.576, 0.608] on 19,912 users, and treatment's is [0.609, 0.642] on 20,088 users. The two arms' intervals show how precisely each arm's mean is known, and whether they overlap is not the test. The difference has a smaller standard error than the two arms' standard errors added together, so two arm intervals can overlap while the interval for the difference excludes zero. The interval for the difference does not include zero, which the example asserts.

Apply the rule to this readout as the plan wrote it. The primary's interval is greater than zero, so the first condition holds. The second condition needs each guardrail's margin, and this chapter reads only orders per user. So this result fits no line of the rule. Read literally, 'stop otherwise' would end a test whose primary metric looks good, only because nobody read the guardrails. The readout says so: the primary's condition holds, the guardrails weren't measured, and the decision waits for them. [Chapter 8](#test-many-metrics-and-variants) extends the rule to many metrics.

One run cannot settle the question. A repeat of the test would draw different orders and give a different interval, and [chapter 2](#tell-a-difference-from-noise) shows how far the interval moves between runs.

**Working rule:** Write the decision rule into the plan before the test starts. Read the test once, when its last day is in, and apply the rule as written. If a result fits no line of the rule, say so in the readout and don't pick a line after seeing the number, because a choice made after the result is a choice that the result can't test.

## What is still rough {#what-is-still-rough}

This version of the method is rough in seven ways. Each item is a limit of this chapter, and each is fixed by a later chapter.

1. **The interval is wide, and the size was not computed.** The interval is wide compared with the estimate, and 40,000 is a number set without a calculation, not a number chosen to detect an effect of a given size. [Chapter 2](#tell-a-difference-from-noise) says why the interval is this wide, and [chapter 4](#size-a-test-before-it-starts) says what 40,000 users can detect.
2. **Nobody checked that the split came out as planned.** This chapter checked the hash's rule, but not whether the split came out as planned. It put 19,912 (49.8%) in control and 20,088 (50.2%) in treatment, and nobody asked whether a gap that size is chance. [Chapter 3](#assign-users-and-check-the-split) tests it.
3. **Orders per user ignores how sessions and baskets moved.** The button could change how often users open the app or how much they buy per order, and this measure sees only the total. The plan's two guardrails were never read either. [Chapter 5](#choose-and-compute-the-metrics) measures sessions and basket size, and [chapter 8](#test-many-metrics-and-variants) reads the guardrails.
4. **Four weeks of history went unused.** The 28 days before the test could tighten an interval like this one, and this chapter leaves them out. [Chapter 6](#reduce-variance-with-what-you-knew) shows how, on a later test.
5. **Nothing yet says what an earlier look would cost.** This chapter reads its test once, after day 13, and doesn't look early. [Chapter 7](#stop-early-without-fooling-yourself) says what reading a running test would do to its result.
6. **Only one metric was read.** Reading many metrics produces false wins, and this chapter reads one. [Chapter 8](#test-many-metrics-and-variants) reads more.
7. **Two weeks can't show whether the effect lasts.** A change may draw more orders in its first days and fewer later, and a two-week test can't show which. [Chapter 9](#find-what-time-and-users-do-to-a-test) looks at what happens after the first weeks.

## Decisions for the first test {#decisions-for-the-first-test}

This chapter made five decisions. Each one is in the plan, or in the example that uses it. Changing any of them means writing a new plan and running a new test, not editing this one after the data arrive. The list is short on purpose, because each item is a place that the rest of the book will revisit.

- **The salt is the experiment's name, `reorder-button`.** A different salt would move users to other arms, so the salt is fixed before the test starts.
- **The test runs 14 days, days 0 to 13, in whole weeks.** The 28 days before it are history, and no analysis reads them before [chapter 5](#choose-and-compute-the-metrics).
- **The test has 40,000 users, drawn from those active in the four weeks before it.** It is not a computed size, and [chapter 4](#size-a-test-before-it-starts) says what it detects.
- **The interval and p-value use the normal approximation, with 95% coverage.** [Chapter 2](#tell-a-difference-from-noise) builds the method behind them.
- **The readout is read once, after day 13.** No early reads are taken, and [chapter 7](#stop-early-without-fooling-yourself) says why that matters.

The arms were fixed by a hash before any order arrived, so the button and chance are the only differences between them. The A/A split showed that the steps don't invent a difference, and the decision rests on the difference's interval, read once, against a rule written before the data. The rough places are listed above, and the rest of the book makes each one solid. The next chapter starts with the interval, and asks why it is this wide.
