---
title: "Causal Inference for Data Scientists"
chapter: "Use a randomised nudge as an instrument"
chapter_id: use-a-randomised-nudge-as-an-instrument
book: causal-inference-for-data-scientists
edition: 2027.01.1
verified: 2027-01-01
edition_code: A1BQ-CVHM
canonical: https://rollingedition.com/causal-inference-for-data-scientists/use-a-randomised-nudge-as-an-instrument
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Use a randomised nudge as an instrument,” chapter 7 of Causal Inference for Data Scientists, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/causal-inference-for-data-scientists/use-a-randomised-nudge-as-an-instrument. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Use a randomised nudge as an instrument

By the end of this chapter you can use a randomised nudge as an instrument: check its first stage, name the assumption no data can check, and read the estimate as the local average treatment effect (LATE), the average effect of buying the pass among the users whose purchase the nudge moved. The trouble is where [chapter 6](#the-causal-readout) ends: what no adjustment can reach. Something about each household raises both buying and orders, and the logs never recorded it, so no adjustment on the logged variables reaches it. The [naive difference](#the-naive-difference) from chapter 1 cannot be cleaned up by adding variables. This chapter does not find the household. It uses a message that a random draw sent to half of the users, and measures what the message did to buying and how that buying lines up with orders.

## Compliers, always-takers and never-takers {#compliers-always-takers-and-never-takers}

An **instrument**, in causal inference, is a variable that changes who gets a treatment, affects the outcome only through that treatment, and shares no causes with the outcome. It allows an effect to be estimated even when some confounders weren't measured, though usually only for the people whose treatment it changes. Here the instrument is the message. A random draw sent it to half of the users, so the draw, not the household, determines who was messaged. The purchase, buying the pass, is the treatment, and the outcome is the orders each user placed afterwards.

The draw is the reason the instrument is useful. Buying the pass is tangled up with the household, but whether a user was messaged is not. What the message can do, though, is limited by who responds to it, so the first question is how many users it moves.

Four conditions carry the design. The message must move buying, which the [first stage](#wald-and-the-late) measures and the logs can check. The draw must be unrelated to the users, the exchangeability that [chapter 2](#the-assumptions-behind-an-estimate) sets out, applied to the message, and the draw itself secures it.

The **exclusion restriction** (exclusion, for short), in an analysis that uses an instrument such as a random invitation, is the assumption that the instrument affects the outcome only through the treatment. If it also works in another way, that extra effect is wrongly credited to the treatment. Here it says that the message changes orders only by getting users to buy the pass.

The fourth condition is about direction. **Monotonicity**, in an analysis with an instrument such as a random invitation, is the assumption that the instrument never pushes anyone the opposite way: nobody takes the treatment only because they weren't invited. Without it, the estimated effect is hard to interpret. Here it says that no user buys the pass only because they were left out.

No data can check the last two conditions. Each is a claim about [potential outcomes](#what-the-potential-outcomes-are), what a user would have done under the message they did not get, and that is never seen. The simulator holds all four in the message trial; the reminder scenario later breaks exclusion on purpose.

Each user falls into one of four types, by what the user would do with and without the message. The type that the message works on is the complier. A **complier** is someone who would take a treatment if assigned to it, or encouraged to, and wouldn't otherwise. When people can ignore their assignment, an experiment can usually measure the treatment's effect only for this group. Here a complier buys if messaged and not otherwise.

Two types do the same thing either way. An **always-taker**, in causal inference, is someone who takes the treatment whether or not they're assigned or encouraged to. Encouragement doesn't change what they do, so a study based on it can't measure the treatment's effect on them. A **never-taker**, in an instrumental variable study, is someone who wouldn't take the treatment whether or not they were encouraged or assigned to. They never show an outcome with the treatment, so the study can't say what it would do for them. Here the always-takers buy the pass with or without the message, and the never-takers buy it in neither case.

The fourth type is assumed away. A **defier** is someone who would do the opposite of their assignment, taking the treatment only if not assigned to it. Many analyses of experiments with imperfect compliance assume there are none, an assumption called monotonicity. Here a defier would buy only if left out.

The simulator plants each user's type from the first three, and the example counts them. An analyst never sees the types, because each user shows only whether that user was messaged.

Example `who-complies` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The planted compliance types in the message trial (pass-trial-message): the count and share of compliers, always-takers
and never-takers, the complier share for new and established users, and the randomised message's split, with a balance
check of pre-period orders and the share of new users across the messaged and unmessaged groups. It asserts that no
never-taker bought, no unmessaged complier bought, and every always-taker bought."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import iv, report, world

NAME = "pass-trial-message"
w = world.scenario(NAME)
logs = w.observed
planted = w.planted
n = len(logs["pass"])

# the simulator's planted types: a user is in exactly one, and the shares must partition the sample
types = {"complier": planted["complier"], "always-taker": planted["always_taker"], "never-taker": planted["never_taker"]}
shares = iv.type_shares(types)
report.show("users", report.count(n))
for label, mask in types.items():
    report.show(f"{label}s, planted (simulator)", f"{report.count(mask.sum())} ({report.percent(shares[label])})")

# the complier share by kind of user: new users are far more likely to comply than established ones
new = logs["new"].astype(bool)
report.show("complier share, new users, planted (simulator)", report.percent(planted["complier"][new].mean()))
report.show("complier share, established users, planted (simulator)", report.percent(planted["complier"][~new].mean()))

# the randomised message: exactly half of the users, chosen by a named stream
messaged = logs["messaged"].astype(bool)
bought = logs["pass"].astype(bool)
report.show("messaged", f"{report.count(messaged.sum())} of {report.count(n)}")
# balance: the check a practitioner runs on a randomised assignment, before the outcome is read
pre = logs["pre_orders"].astype(float)
report.show("pre-period orders per user, messaged / not messaged (balance)",
            f"{report.fixed(pre[messaged].mean(), 2)} / {report.fixed(pre[~messaged].mean(), 2)}")
report.show("share of new users, messaged / not messaged (balance)",
            f"{report.percent(new[messaged].mean())} / {report.percent(new[~messaged].mean())}")

# why OLS of orders on buying sits low here: the message adds buyers who are mostly new, and new users ordered less
# before week 0, so the buyers it adds start from a lower base (all observed columns, no planted values)
report.show("share of new users among buyers, messaged", report.percent(new[bought & messaged].mean()))
report.show("share of new users among buyers, not messaged", report.percent(new[bought & ~messaged].mean()))
report.show("pre-period orders per user, new users", report.fixed(pre[new].mean(), 2))
report.show("pre-period orders per user, established users", report.fixed(pre[~new].mean(), 2))

# what the types imply, checked against the buying the simulator produced
assert not bought[planted["never_taker"]].any(), "a never-taker bought the pass"
assert not bought[planted["complier"] & ~messaged].any(), "an unmessaged complier bought the pass"
assert bought[planted["always_taker"]].all(), "an always-taker did not buy the pass"
```

Output:

```text
users: 40,000
compliers, planted (simulator): 10,609 (26.5%)
always-takers, planted (simulator): 5,667 (14.2%)
never-takers, planted (simulator): 23,724 (59.3%)
complier share, new users, planted (simulator): 90.6%
complier share, established users, planted (simulator): 15.1%
messaged: 20,000 of 40,000
pre-period orders per user, messaged / not messaged (balance): 2.21 / 2.21
share of new users, messaged / not messaged (balance): 15.0% / 15.2%
share of new users among buyers, messaged: 36.8%
share of new users among buyers, not messaged: 10.6%
pre-period orders per user, new users: 0.47
pre-period orders per user, established users: 2.52
```

About a quarter of the users are compliers: 10,609 (26.5%). Among new users the complier share is 90.6%, against 15.1% among established users. Because the message can change buying only for compliers, any change it makes in orders, if exclusion holds, comes through them.

## Wald and the LATE {#wald-and-the-late}

Two comparisons between messaged and unmessaged users are clean, because the draw made the groups alike. The first estimates the [intention-to-treat effect (ITT)](#hold-the-methods-to-a-randomised-benchmark): the mean orders of messaged users minus the mean for the rest. It counts every user the message reached, including the always-takers and never-takers, whose buying the message did not change. So it equals the share the message moved, times what those users added, averaged over all users in the test.

The second is the difference in who buys. The first stage, in an instrumental variable analysis, is the effect of the instrument on the treatment that people take, such as how far an invitation raises sign-ups. If it's small compared with its own uncertainty, the instrument is [weak](#weak-instruments) and the final estimate is unreliable. Here it is the difference in the share buying, messaged minus not. Among messaged users that share is their take-up, in [chapter 4's](#hold-the-methods-to-a-randomised-benchmark) sense, but unlike chapter 4's offer the pass can be bought without the message, so the first stage subtracts the share who bought anyway.

Dividing the first by the second gives one number for the two comparisons. The **Wald ratio** is the difference that an instrument, such as a random invitation, makes to the outcome, divided by the difference that it makes to who gets treated. If the instrument pushes nobody the opposite way, the ratio estimates the treatment's effect on the people it moved to take it. The formula here is: Wald ratio = (mean orders, messaged minus not) / (share buying, messaged minus not).

Under the four conditions, the ratio recovers the LATE. The **LATE**, the local average treatment effect, is the average effect of a treatment on compliers, the people who take it if assigned to it and not otherwise. It is what an instrumental variable analysis estimates when its assumptions hold, and it can differ from the average effect on everyone. Here it is the average, over compliers, of how much buying the pass changes their orders. With the conditions now stated, the book can call this difference an effect, and it always names the group: LATE (compliers), never LATE alone. Chapter 4 gives the one-sided case of this ratio. Under [one-sided non-compliance](#hold-the-methods-to-a-randomised-benchmark), nobody buys without the offer, so there are no always-takers, the Wald ratio is chapter 4's ITT over take-up, and its LATE is the ATT among redeemers.

Example `wald-by-hand` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The Wald estimate by hand on the message trial (pass-trial-message): the intention-to-treat difference in orders,
averaged over all users in the test (messaged minus not), divided by the first-stage difference in buying (messaged
minus not). Each interval is a percentile bootstrap over users. It also prints the regression of orders on buying with
an HC1 interval, and the simulator's LATE (compliers) and ATE truths, labelled as such. It asserts that the Wald
interval covers the LATE truth and that the regression's interval misses it."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import iv, report, world
from lib.ols import hc1_ols

NAME = "pass-trial-message"
logs = world.scenario(NAME).observed
y = logs["orders"].astype(float)            # outcome: orders in the post-window
bought = logs["pass"].astype(float)         # take-up: the pass was bought
messaged = logs["messaged"].astype(float)   # the instrument: the message was sent, at random
n = len(y)
rng = world.stream("analysis/wald-by-hand/bootstrap")   # one named stream for every interval on this page

(late, lo_w, hi_w), (itt, lo_i, hi_i), (gap, lo_g, hi_g) = iv.wald_bootstrap(y, messaged, bought, rng, B=500)

# the regression of orders on buying, HC1: the naive comparison the household spoils
X = np.column_stack([np.ones(n), bought])
beta, se = hc1_ols(X, y)
ols_lo, ols_hi = beta[1] - 1.96 * se[1], beta[1] + 1.96 * se[1]   # normal approximation, 1.96 x SE

report.show("n", report.count(n))
report.show("ITT, orders per user (messaged minus not)", f"{report.fixed(itt, 2)} {report.interval(lo_i, hi_i, 2)}")
report.show("first stage, share buying (messaged minus not)",
            f"{report.percent(gap)} {report.interval(100 * lo_g, 100 * hi_g, 1)} percentage points")
report.show("Wald estimate, LATE (compliers), orders per user",
            f"{report.fixed(late, 3)} {report.interval(lo_w, hi_w, 3)}")
report.show("OLS of orders on buying, HC1 (not the LATE or the ATE)",
            f"{report.fixed(beta[1], 3)} {report.interval(ols_lo, ols_hi, 3)}")

# the simulator's truths, printed beside the estimates, labelled with their estimands
late_truth = world.expected_difference(NAME, "LATE (compliers)")
report.show("true effect (simulator), LATE (compliers), orders per user, n = " + report.count(n),
            report.fixed(late_truth, 3))
report.show("true effect (simulator), ATE, all users, orders per user, n = " + report.count(n),
            report.fixed(world.expected_difference(NAME, "ATE"), 3))

# the claims the prose relies on: the Wald interval covers the LATE truth, the OLS interval does not
assert lo_w <= late_truth <= hi_w, "the Wald interval should cover the LATE truth"
assert not (ols_lo <= late_truth <= ols_hi), "the OLS interval should miss the LATE truth"
```

Output:

```text
n: 40,000
ITT, orders per user (messaged minus not): 0.09 [0.01, 0.17]
first stage, share buying (messaged minus not): 26.7% [25.9, 27.6] percentage points
Wald estimate, LATE (compliers), orders per user: 0.332 [0.048, 0.675]
OLS of orders on buying, HC1 (not the LATE or the ATE): 0.071 [-0.022, 0.164]
true effect (simulator), LATE (compliers), orders per user, n = 40,000: 0.316
true effect (simulator), ATE, all users, orders per user, n = 40,000: 0.277
```

The example computes the ratio from the logs. The ITT is 0.09 [0.01, 0.17] orders per user, and the first stage is 26.7% [25.9, 27.6] percentage points, which is close to the complier share the simulator planted. Their ratio is the Wald estimate, 0.332 [0.048, 0.675]. Its interval covers the simulator's LATE truth, 0.316. The interval is a [percentile bootstrap](#intervals-by-bootstrap) over 500 resamples of users.

The ordinary least squares (OLS) regression of orders on buying, the comparison that the book began with, gives 0.071 [-0.022, 0.164], and its interval does not contain the LATE truth. The regression is neither the LATE nor the [average treatment effect (ATE)](#the-naive-difference), because it mixes the effect of buying the pass with who buys it.

In this trial the message adds buyers who are far more often new users: new users are 36.8% of the messaged buyers, against 10.6% of the others. New users ordered far less before week 0 than established users, as the example prints, so the buyers the message adds start from a lower base, and that pulls the regression below the truth. The household pushes the other way. The ratio avoids both, because the draw, not the household, determines who was messaged.

## Two-stage least squares, by hand {#two-stage-least-squares}

**Two-stage least squares (2SLS)** is a regression method for estimating an effect using an instrument: something that shifts the treatment, affects the outcome in no other way and shares no causes with it. It first predicts the treatment from the instrument, then regresses the outcome on that prediction. Here the first stage regresses buying on the message and keeps each user's fitted buying, and the second stage regresses orders on that fitted value. With one instrument and no other control, the second stage's coefficient is the Wald ratio, so the two methods must agree. The coefficient is right if you run the two regressions yourself, but the second regression's standard error is not; the example computes the residuals with actual buying, as IV2SLS does. The code writes 2SLS out by hand, checks it against the 7.1 IV2SLS class, and then adds pre-period orders as a control, the variable that [chapter 2](#the-backdoor-criterion) put in the adjustment set.

Example `two-stage-by-hand` (Python 3.13.16 · linearmodels 7.1 · numpy 2.5.5 · pandas 3.1.2 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.1:

```python
"""Two-stage least squares by hand, checked against linearmodels' IV2SLS, on the message trial (pass-trial-message): one
instrument with no controls, and with pre-period orders as a control. It asserts that the by-hand coefficients, standard
errors and first-stage F equal IV2SLS's and the Wald ratio's. It prints each 2SLS estimate with a normal-approximation
interval (1.96 times the homoskedastic standard error), the first-stage F, and the simulator's LATE and ATE truths."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import iv, report, world

NAME = "pass-trial-message"
logs = world.scenario(NAME).observed
y = logs["orders"].astype(float)
endog = logs["pass"].astype(float)              # the treatment: buying the pass
z = logs["messaged"].astype(float)              # the excluded instrument: the message
pre = logs["pre_orders"].astype(float)          # an included control (random assignment: precision only)
n = len(y)

fit = iv.message_trial_fits(y, endog, z, pre)   # asserts: by hand = Wald = IV2SLS, and the F = linearmodels' F

report.show("n", report.count(n))
report.show("2SLS, intercept only, LATE (compliers), orders per user, by hand = IV2SLS = Wald",
            iv.with_interval(fit["late0"], fit["se0"]))
report.show("2SLS, with pre-period orders as a control, LATE (compliers), orders per user, by hand = IV2SLS",
            iv.with_interval(fit["late1"], fit["se1"]))
report.show("interval method, both 2SLS lines", "normal approximation, 1.96 x SE, homoskedastic")
report.show("first-stage F, homoskedastic, 1 instrument (by hand = IV2SLS diagnostics)", report.fixed(fit["f"], 1))
report.show("first-stage F, linearmodels f.dist", fit["f_dist"])

# the simulator's truths, labelled, beside the estimates
report.show("true effect (simulator), LATE (compliers), orders per user, n = " + report.count(n),
            report.fixed(world.expected_difference(NAME, "LATE (compliers)"), 3))
report.show("true effect (simulator), ATE, all users, orders per user, n = " + report.count(n),
            report.fixed(world.expected_difference(NAME, "ATE"), 3))
```

Output:

```text
n: 40,000
2SLS, intercept only, LATE (compliers), orders per user, by hand = IV2SLS = Wald: 0.332 [0.031, 0.632]
2SLS, with pre-period orders as a control, LATE (compliers), orders per user, by hand = IV2SLS: 0.320 [0.146, 0.494]
interval method, both 2SLS lines: normal approximation, 1.96 x SE, homoskedastic
first-stage F, homoskedastic, 1 instrument (by hand = IV2SLS diagnostics): 3944.2
first-stage F, linearmodels f.dist: F(1,39998)
true effect (simulator), LATE (compliers), orders per user, n = 40,000: 0.316
true effect (simulator), ATE, all users, orders per user, n = 40,000: 0.277
```

With no control, the 2SLS estimate by hand is 0.332 [0.031, 0.632]. It is the same as the Wald ratio and as IV2SLS, to the precision that the example checks. With pre-period orders as a control it is 0.320 [0.146, 0.494], with a smaller standard error. Its target is still the LATE, because the draw is independent of pre-period orders. The first-stage F, the F statistic for the instrument's coefficient in the first stage, is 3944.2, and linearmodels reports the same F on n minus k degrees of freedom.

These standard errors are homoskedastic: they assume every user's orders vary by the same amount around the fit, and they divide by n minus k. linearmodels' default is a robust covariance, which gives different intervals. The checks pass the options that match the book's formulas, so the two agree.

## The four assumptions {#the-four-assumptions}

The four conditions from the first section are not all of one kind. Two the book can check, and it does. Two it can only state.

The first stage is checked by the logs. The difference in buying between the groups is the first stage in the [Wald section](#wald-and-the-late), and its F, in the two-stage example, is far above the rule of thumb in the [weak instruments](#weak-instruments) section. The draw is the design. The who-complies example prints how many users were messaged, and it prints two balance lines, pre-period orders and the share of new users, for each group. Those are the check a practitioner runs. They show the groups match on what the logs record, and nothing in the logs shows that they match on what they do not record. The draw is what makes them match on that, and that is the claim the design rests on.

Exclusion is a different kind of claim. It says that a message which changed nothing but the purchase would leave orders where they were. No log holds that counterfactual, so no test on the logs can confirm exclusion, and none would detect this reminder. To see what a breach does, suppose the trial also sent a reminder with the message, and that the reminder raised orders for messaged users whether or not they bought.

Example `exclusion-broken` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The Wald estimate in two simulated trials: the message alone (pass-trial-message) and the message with a reminder that
raises messaged users' orders by a relative 2% whether or not they buy (pass-trial-reminder). The reminder trial is a
fresh draw of who is messaged and who complies, not the same trial with a reminder added. Each estimate has a percentile
bootstrap interval over users. It prints the ITT, the simulator's LATE truth for each trial, and, from the simulator's
planted arrays, the expected ITT the reminder adds, the expected Wald estimate with the reminder and its bias. It asserts
that the reminder's estimate sits above its truth."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import iv, report, world
from lib.bootstrap import bootstrap_interval

CLEAN, BROKEN = "pass-trial-message", "pass-trial-reminder"
rng = world.stream("analysis/exclusion-broken/bootstrap")   # one named stream for every interval on this page

rows = []
for name, label in [(CLEAN, "message only (exclusion holds)"), (BROKEN, "message and reminder (exclusion fails)")]:
    n = len(world.scenario(name).observed["orders"])
    lo, hi = bootstrap_interval(lambda idx, name=name: iv.trial_wald(name, idx), n, rng, B=500)
    rows.append((label, name, n, iv.trial_wald(name), lo, hi))

for label, name, n, estimate, lo, hi in rows:
    report.show(f"Wald estimate, LATE (compliers), {label}, n = {report.count(n)}",
                f"{report.fixed(estimate, 3)} {report.interval(lo, hi, 3)}")
    report.show(f"ITT, orders per user, {label}", report.fixed(iv.trial_itt(name), 2))
    report.show(f"true effect (simulator), LATE (compliers), {label}, n = {report.count(n)}",
                report.fixed(world.expected_difference(name, "LATE (compliers)"), 3))

# the reminder's planted lift: a relative effect on messaged users' expected orders (the simulator's parameter)
lift = world.global_worlds(BROKEN)["reminder_lift"]
report.show("planted reminder lift, messaged users, relative (simulator)", report.percent(lift))

# expectations from the planted arrays, not estimates: who buys if messaged and if not, then the reminder's lift on
# every messaged user; the ITT averages over all users in the test, messaged minus not
p = world.scenario(BROKEN).planted
base_msg = np.where(p["complier"] | p["always_taker"], p["mu1"], p["mu0"])   # expected orders if messaged, no reminder
base_unmsg = np.where(p["always_taker"], p["mu1"], p["mu0"])                 # expected orders if not messaged
exp_added = (lift * base_msg).mean()                                          # the reminder's part of the ITT
exp_itt = ((1 + lift) * base_msg - base_unmsg).mean()
exp_wald = exp_itt / p["complier"].mean()
broken_truth = world.expected_difference(BROKEN, "LATE (compliers)")
report.show("expected ITT the reminder adds, orders per user (simulator, expected)", report.fixed(exp_added, 3))
report.show("expected Wald estimate, LATE (compliers), message and reminder (simulator, expected)",
            report.fixed(exp_wald, 3))
report.show("expected bias of the Wald estimate, message and reminder (simulator, expected)",
            report.fixed(exp_wald - broken_truth, 3))

# the claim the prose relies on: with the reminder, the Wald estimate sits above the complier truth
broken_estimate = rows[1][3]
assert broken_estimate > broken_truth, "the reminder should push the Wald estimate above the complier truth"
```

Output:

```text
Wald estimate, LATE (compliers), message only (exclusion holds), n = 40,000: 0.332 [0.001, 0.650]
ITT, orders per user, message only (exclusion holds): 0.09
true effect (simulator), LATE (compliers), message only (exclusion holds), n = 40,000: 0.316
Wald estimate, LATE (compliers), message and reminder (exclusion fails), n = 40,000: 0.535 [0.186, 0.830]
ITT, orders per user, message and reminder (exclusion fails): 0.14
true effect (simulator), LATE (compliers), message and reminder (exclusion fails), n = 40,000: 0.317
planted reminder lift, messaged users, relative (simulator): 2.0%
expected ITT the reminder adds, orders per user (simulator, expected): 0.052
expected Wald estimate, LATE (compliers), message and reminder (simulator, expected): 0.517
expected bias of the Wald estimate, message and reminder (simulator, expected): 0.200
```

With the message alone, the Wald estimate is 0.332 [0.001, 0.650], against a LATE truth of 0.316.

The reminder raises orders for messaged users by a planted lift of 2.0%, a relative lift and not a count of orders. The ITT rises to 0.14, because the reminder adds orders that have nothing to do with buying. The Wald estimate becomes 0.535 [0.186, 0.830], and its truth is 0.317.

The estimate sits above the truth, but its interval still covers the truth. So the broken estimate is biased, and its interval gives no sign of it. A reader who has only these logs would not see the reminder. The reminder scenario is a fresh draw of who is messaged and who complies, which is why its truth differs slightly from the message-only truth. The move from the message-only estimate is the reminder's effect plus that draw's noise, not all of the reminder's. The model's expected values, from the planted arrays, give a Wald estimate of 0.517 and a bias of 0.200 orders per user.

The message-only estimate here is the same 0.332 [0.001, 0.650] as the Wald estimate above, but its interval ends differ, because this example draws its own 500 resamples from its own stream. The data are the same; only the resamples differ. Both are bootstrap intervals, and both cover the truth. A reader who compares them should not take the difference in the ends as a difference in the estimate.

Monotonicity is the last condition. The simulator plants only three types, with no defiers, and the logs cannot show that there are none, so the book states it.

## Weak instruments {#weak-instruments}

A weak instrument is an instrumental variable that changes who gets the treatment so little that the change is hard to tell from noise. The estimate divides by that small change, so it becomes unstable and can be badly biased, even with a lot of data. A message that moved buying so little would have the Wald ratio divide a small and noisy number by another small number. [The Effect](https://theeffectbook.net/ch-InstrumentalVariables.html), a textbook on causal inference, gives a rule of thumb: the first-stage F should be 10 or above, and the textbook calls the rule very rough. The rule is a guide for when to worry, not a test that the estimate is right.

Example `weak-message` (Python 3.13.16 · linearmodels 7.1 · numpy 2.5.5 · pandas 3.1.2 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.1:

```python
"""The message trial with a weaker message (pass-trial-weak), in which only 1 in 100 users complies. It prints the
first-stage difference in buying and its homoskedastic F by hand, linearmodels' default first-stage statistic beside
it, the intention-to-treat difference (averaged over all users in the test), the Wald and two-stage estimate with a
percentile bootstrap interval over users, the OLS estimate with an HC1 interval, and the simulator's LATE and ATE truths.
It asserts that the first-stage F is below 10."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np
from linearmodels.iv import IV2SLS

from lib import iv, report, world
from lib.ols import hc1_ols

NAME = "pass-trial-weak"
w = world.scenario(NAME)
logs = w.observed
y = logs["orders"].astype(float)
endog = logs["pass"].astype(float)
z = logs["messaged"].astype(float)
n = len(y)
one = np.ones(n)
rng = world.stream("analysis/weak-message/bootstrap")   # one named stream for every interval on this page

# the Wald ratio (= 2SLS with one instrument) with its bootstrap interval, and the first stage with its F (by hand)
(late, lo, hi), (itt, _, _), (take_up, _, _) = iv.wald_bootstrap(y, z, endog, rng, B=500)
f_stat, q = iv.first_stage_f(endog, z[:, None], one[:, None])
assert f_stat < 10, "this scenario should sit below the rule-of-thumb first-stage F of 10"

# linearmodels, with its default robust covariance: the first-stage statistic is a chi-squared, not an F
robust = IV2SLS(y[:, None], one[:, None], endog[:, None], z[:, None]).fit()
robust_stat = robust.first_stage.diagnostics["f.stat"].iloc[0]
robust_dist = robust.first_stage.diagnostics["f.dist"].iloc[0]

# the two-stage estimate, by hand (one instrument, no controls): it must equal the Wald ratio (rounding ~1e-9)
beta, se = iv.two_sls(y, endog, z[:, None], one[:, None])
assert np.isclose(beta[1], late, rtol=1e-8, atol=0), "2SLS with one instrument should equal the Wald ratio"

# the regression of orders on buying, HC1: steady, and aimed at the wrong number
X = np.column_stack([one, endog])
b_ols, se_ols = hc1_ols(X, y)
ols_lo, ols_hi = b_ols[1] - 1.96 * se_ols[1], b_ols[1] + 1.96 * se_ols[1]

report.show("n", report.count(n))
report.show("first stage, share buying (messaged minus not)", report.percent(take_up))
report.show("first-stage F, homoskedastic, 1 instrument (by hand)", report.fixed(f_stat, 1))
report.show("first-stage statistic, linearmodels default covariance (" + robust_dist + ", not an F)",
            report.fixed(robust_stat, 1))
report.show("ITT, orders per user (messaged minus not)", report.fixed(itt, 2))
report.show("2SLS, LATE (compliers), orders per user, by hand", f"{report.fixed(late, 3)} {report.interval(lo, hi, 3)}")
report.show("interval method, 2SLS line", "percentile bootstrap over users, B = 500")
report.show("OLS of orders on buying, HC1 (not the LATE or the ATE)",
            f"{report.fixed(b_ols[1], 3)} {report.interval(ols_lo, ols_hi, 3)}")
report.show("true effect (simulator), LATE (compliers), orders per user, n = " + report.count(n),
            report.fixed(world.expected_difference(NAME, "LATE (compliers)"), 3))
report.show("true effect (simulator), ATE, all users, orders per user, n = " + report.count(n),
            report.fixed(world.expected_difference(NAME, "ATE"), 3))
```

Output:

```text
n: 40,000
first stage, share buying (messaged minus not): 1.0%
first-stage F, homoskedastic, 1 instrument (by hand): 7.5
first-stage statistic, linearmodels default covariance (chi2(1), not an F): 7.5
ITT, orders per user (messaged minus not): 0.03
2SLS, LATE (compliers), orders per user, by hand: 3.431 [-5.452, 14.750]
interval method, 2SLS line: percentile bootstrap over users, B = 500
OLS of orders on buying, HC1 (not the LATE or the ATE): 0.417 [0.294, 0.539]
true effect (simulator), LATE (compliers), orders per user, n = 40,000: 0.277
true effect (simulator), ATE, all users, orders per user, n = 40,000: 0.277
```

The weak message's estimate says little. A weaker message still, in which only 1 in 100 users complies, is run the same way. Its 2SLS estimate is 3.431 [-5.452, 14.750]. The interval covers the truth, 0.277, but it is wide enough to hold almost any value, so it says little. The OLS estimate, 0.417 [0.294, 0.539], is steadier, and its interval misses the truth. Here it lands above the truth, where the same regression in the [Wald section](#wald-and-the-late) lands below it.

The first stage, the difference in the share buying, messaged minus not, is 1.0%, and the first-stage F is 7.5, below 10. linearmodels' default statistic is a chi-squared statistic with one degree of freedom, which with one instrument is the robust version of the F; the book reads the homoskedastic F, by its convention.

One draw cannot show a pull toward OLS; here the noise dominates, and the 2SLS estimate sits far above OLS. The conventional standard errors are also not the last word. [Lee, McCrary, Moreira and Porter (2022)](https://doi.org/10.1257/aer.20211063) report that researchers commonly rely on t-ratio intervals in the single-instrument model, and that the literature has quantified their potentially severe large-sample distortions. For one quarter of the specifications in 61 papers in the *American Economic Review*, their corrected standard errors are at least 49% larger at the 5% level than conventional 2SLS ones. This chapter does not apply their correction. The standard errors in the two-stage and quarter-of-birth examples are the conventional kind they correct; the bootstrap intervals are a different method, which this chapter does not test under a weak first stage.

Real data make a different point with the same tool. [Angrist and Krueger (1991)](https://doi.org/10.2307/2937954) used quarter of birth as the instrument for years of schooling. Their sample is men from the 1980 Census, 5 percent Public Use Sample. Their Table III reports a Wald estimate of the return to education of 0.102 (standard error 0.0239), and OLS of 0.0709 (standard error 0.0003). The book's extract is Angrist and Krueger's posted extract, from Harvard Dataverse, released under CC0. It has 329,509 rows and no sex variable, so this chapter does not call its sample men. Its point estimates match the paper's. On [personal data](https://rollingedition.com/concepts/data-governance/personal-data), the extract is census microdata with no names or addresses, and the book keeps four columns and drops place of birth. [Bound, Jaeger and Baker (1995)](https://doi.org/10.1080/01621459.1995.10476536) point out that in Angrist and Krueger's samples the R² of schooling on quarter of birth was only 0.0001 to 0.0002. A small R² and a large sample can still leave one quarter with a strong first stage on the homoskedastic F, as the next example shows.

Example `quarter-of-birth` (Python 3.13.16 · linearmodels 7.1 · numpy 2.5.5 · pandas 3.1.2 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.1:

```python
"""Quarter of birth on the shipped census extract (1930 to 1939 cohorts): OLS, and two-stage least squares with one
instrument (the first quarter of birth) and with 30 instruments (quarter by year of birth, with year dummies as
controls). Each 2SLS estimate is printed with a heteroskedasticity-robust interval, and the one- and 30-instrument
estimates also with an interval and a first-stage statistic clustered by year and quarter of birth (40 clusters). It
prints the partial R-squared of quarter 1 beside its first-stage F. It checks the by-hand coefficients and robust and
clustered standard errors against linearmodels' IV2SLS. The extract has no simulator truth."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import iv, report
from lib.datasets import quarter_of_birth_arrays
from lib.ols import hc1_ols

y, educ, year, quarter, cell = quarter_of_birth_arrays()   # educ is the endogenous regressor; cell: birth year by quarter
one = np.ones(len(y))

# OLS: log weekly wage on years of schooling, HC1 errors (the naive regression, not an IV estimate)
b_ols, se_ols = hc1_ols(np.column_stack([one, educ]), y)
report.show("n", report.count(len(y)))
report.show("OLS, log weekly wage on years of schooling, HC1 (not the LATE)", iv.with_interval(b_ols[1], se_ols[1]))
report.show("interval method, OLS and robust 2SLS lines", "normal approximation, 1.96 x SE, heteroskedasticity-robust")

# one instrument: an indicator for the first quarter of birth, no controls
q1, exog, instruments = iv.quarter_designs(year, quarter)   # the first-quarter indicator, and quarter by year instruments
one_q = iv.clustered_fit(y, educ, q1, one[:, None], cell)
iv.check_sandwich_against_iv2sls(y, educ, q1, one[:, None], cell)     # asserts against IV2SLS
r2 = iv.partial_r2(educ, q1, one[:, None])
report.show("2SLS, effect of years of schooling, a weighted average (not a LATE (compliers)), one instrument (first quarter), no controls, by hand = IV2SLS",
            iv.with_interval(one_q["b"][1], one_q["s"][1]))
report.show("2SLS, one instrument, clustered by year and quarter of birth (40 clusters)",
            iv.with_interval(one_q["bc"][1], one_q["sc"][1]))
report.show("first-stage F, one instrument, homoskedastic", report.fixed(one_q["f"], 1))
report.show("first-stage F, one instrument, clustered by year and quarter of birth (40 clusters)", report.fixed(one_q["fc"], 1))
report.show("partial R-squared, quarter 1, one instrument", report.fixed(r2, 6))

# thirty instruments: quarter by year of birth, with year dummies as controls
thirty = iv.clustered_fit(y, educ, instruments, exog, cell)
report.show("2SLS, effect of years of schooling, a weighted average (not a LATE (compliers)), 30 instruments (quarter by year), year dummies as controls, robust, by hand",
            iv.with_interval(thirty["b"][-1], thirty["s"][-1]))
report.show("2SLS, 30 instruments, year dummies as controls, clustered by year and quarter of birth (40 clusters)",
            iv.with_interval(thirty["bc"][-1], thirty["sc"][-1]))
report.show("first-stage F, 30 instruments, joint, homoskedastic, " + str(thirty["q"]) + " excluded", report.fixed(thirty["f"], 1))
if thirty["conditioning"] > 1e-8:
    report.show("first-stage F, 30 instruments, clustered by year and quarter of birth (40 clusters)", report.fixed(thirty["fc"], 1))
else:
    report.show("first-stage F, 30 instruments, clustered by year and quarter of birth (40 clusters), not reported",
                "clustered covariance singular with 30 instruments and 40 clusters")

# the check on every eleventh row (about 30,000, covering every year and quarter): by hand against IV2SLS, homoskedastic,
# robust and clustered; IV2SLS with 30 instruments is slow on all rows
sub = slice(None, None, 11)
iv.check_sandwich_against_iv2sls(y[sub], educ[sub], instruments[sub], exog[sub], cell[sub])
```

Output:

```text
n: 329,509
OLS, log weekly wage on years of schooling, HC1 (not the LATE): 0.071 [0.070, 0.072]
interval method, OLS and robust 2SLS lines: normal approximation, 1.96 x SE, heteroskedasticity-robust
2SLS, effect of years of schooling, a weighted average (not a LATE (compliers)), one instrument (first quarter), no controls, by hand = IV2SLS: 0.102 [0.055, 0.149]
2SLS, one instrument, clustered by year and quarter of birth (40 clusters): 0.102 [-0.048, 0.252]
first-stage F, one instrument, homoskedastic: 67.6
first-stage F, one instrument, clustered by year and quarter of birth (40 clusters): 2.2
partial R-squared, quarter 1, one instrument: 0.000205
2SLS, effect of years of schooling, a weighted average (not a LATE (compliers)), 30 instruments (quarter by year), year dummies as controls, robust, by hand: 0.089 [0.057, 0.121]
2SLS, 30 instruments, year dummies as controls, clustered by year and quarter of birth (40 clusters): 0.089 [0.065, 0.114]
first-stage F, 30 instruments, joint, homoskedastic, 30 excluded: 4.9
first-stage F, 30 instruments, clustered by year and quarter of birth (40 clusters), not reported: clustered covariance singular with 30 instruments and 40 clusters
```

The extract has no simulator truth, so the example's point is what the numbers do. OLS gives 0.071 [0.070, 0.072]. With quarter 1 as one instrument, 2SLS gives 0.102 [0.055, 0.149], and its first-stage F is 67.6. That 2SLS figure is a weighted average of the effect of a year of schooling among people whose schooling the quarter shifted. Because schooling is not a yes-or-no purchase, it is not a LATE (compliers) in this chapter's sense. Nothing on this extract builds the assumptions in: exclusion, that quarter of birth touches wages only through schooling, is Angrist and Krueger's claim, and no test here checks it.

The main intervals are heteroskedasticity-robust, which treats people as independent, as Angrist and Krueger's do. If people born in the same year and quarter share shocks, the clustered lines apply. The clustered estimate and interval for one instrument are 0.102 [-0.048, 0.252], beside the robust one. The partial R² of quarter 1 is 0.000205, and its homoskedastic F is strong, but the first-stage F clustered by year and quarter of birth is 2.2, well below 10. So the conclusion depends on that choice, which this chapter does not settle.

Using 30 instruments, the quarters by year of birth with year dummies as controls, the estimate is 0.089 [0.057, 0.121], and the joint first-stage F is 4.9, under 10. The joint F, not any one quarter's, is the number to read for the 30. Clustered by year and quarter of birth, the interval for the same model is 0.089 [0.065, 0.114]. The clustered first-stage F for the 30 is not reported. Its 30 instruments are dummies for the same year-and-quarter cells that the errors are clustered on, so the clustered covariance is singular and no statistic can be formed from it.

The estimate moves from the one-instrument value toward OLS. The output cannot say that the weak instruments caused the move, because the 30-instrument model also adds year dummies as controls, which changes the comparison as well as the instruments. Both changes are printed; neither is isolated.

## LATE is not the ATE {#late-is-not-ate}

The Wald ratio is a LATE, and it answers a question about compliers. The [ATE that chapter 3's weights estimate](#weights-for-the-ate) answers a question about every user. In the message trial the two truths differ: the LATE for compliers is 0.316, and the ATE over all users is 0.277, both from the wald example. The gap is there because the compliers' average and the whole population's average are different averages, and the trial can estimate only the first.

The weak-message scenario cannot show the gap, because its compliers are drawn at random, not mostly from new users, and its two truths are both 0.277.

## Decisions on the instrument {#decisions-on-the-instrument}

- **The instrument, the treatment and the outcome are the message, buying the pass and the orders afterwards** in the trial examples. The quarter-of-birth example uses quarter of birth as its instrument and log weekly wage as its outcome.
- **The headline is the Wald ratio for pass-trial-message,** named as LATE (compliers), with its bootstrap interval. The chapter does not estimate an ATE with an instrument.
- **The trial examples' standard errors and F are homoskedastic and divide by n minus k.** The quarter-of-birth example's main intervals are heteroskedasticity-robust, with clustered intervals printed beside them. linearmodels' robust statistic is a chi-squared on q degrees of freedom, and the book divides it by q where it compares it with the F.
- **Every bootstrap interval is a percentile bootstrap over users with 500 resamples,** from its own example's named stream. Two examples print the same estimate with different ends, and the prose says why.
- **The quarter-of-birth extract is used as shipped.** The chapter calls its sample neither men nor the paper's sample.
- **The chapter has no figure.** Its tables are the numbers the examples print.
