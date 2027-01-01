---
title: "Causal Inference for Data Scientists"
chapter: "Estimate what the delivery pass did"
chapter_id: estimate-what-the-delivery-pass-did
book: causal-inference-for-data-scientists
edition: 2027.01.1
verified: 2027-01-01
edition_code: A1BQ-CVHM
canonical: https://rollingedition.com/causal-inference-for-data-scientists/estimate-what-the-delivery-pass-did
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Estimate what the delivery pass did,” chapter 1 of Causal Inference for Data Scientists, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/causal-inference-for-data-scientists/estimate-what-the-delivery-pass-did. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Estimate what the delivery pass did

By the end of this chapter you can make a rough estimate of what the delivery pass did to users' orders, with an interval around it, and say what makes the estimate rough. It won't be a good estimate yet. It is a whole one: a question, a comparison, an adjustment, a figure, and a list of what makes it rough, which the rest of the book takes in turn.

The app is the grocery-delivery app from the companion book, *Experimentation and A/B Testing*, a year on. It runs in three cities, North, Harbour and Hill, and it sells a monthly delivery pass. At week 0, 27.3% of users bought it, and the buyers then placed 0.71 [0.58, 0.83] more orders per user than everyone else in weeks 0 to 7. Nobody randomised the pass, so the users who bought it may differ from those who didn't, in ways that also change how often they order. So how much of that did the pass cause, and for whom? This chapter gives a rough first answer from the logs.

The logs come from the book's simulator, which was built to behave like the app. So each estimate can be held against the truth, the mean over these users of the effect the simulator gave each one. The book never claims that truth for the app's real data.

## The pass logs {#the-pass-logs}

The logs have one row per user. A column `pass` is true for buyers, and the rest of the row holds the user's orders in two windows, the eight weeks before week 0 (weeks -8 to -1) and the eight weeks after it (weeks 0 to 7), along with the covariates the book uses later. Loading them shows who bought the pass and how often each group ordered.

Example `load-the-pass-logs` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""Load the delivery-pass logs and describe who bought the pass. It prints the sizes of the two groups and the orders
per user before and after week 0 for each group. The point the prose draws from it: buyers already ordered more
before the pass existed, so the groups differ before any treatment."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, world

logs = world.scenario("delivery-pass").observed  # the columns an analysis may read; no planted values

bought = logs["pass"]                     # True if the user bought the monthly pass at week 0
before = logs["pre_orders"].astype(float) # orders in weeks -8 to -1 (56 days)
after = logs["orders"].astype(float)      # orders in weeks 0 to 7 (56 days)

report.show("users", report.count(len(bought)))
report.show("buyers (bought the pass at week 0)", report.count(bought.sum()))
report.show("buy rate", report.percent(bought.mean()))

# two rows, in a fixed order: buyers first, then others
for label, mask in (("buyers", bought), ("others", ~bought)):
    report.show(f"{label}, n", report.count(mask.sum()))
    report.show(f"{label}, orders per user before (weeks -8 to -1)", report.fixed(before[mask].mean(), 2))
    report.show(f"{label}, orders per user after (weeks 0 to 7)", report.fixed(after[mask].mean(), 2))

# the logs hold every user of the scenario exactly once: a check, not a finding
assert np.unique(logs["user_id"]).size == len(bought)
```

Output:

```text
users: 20,000
buyers (bought the pass at week 0): 5,467
buy rate: 27.3%
buyers, n: 5,467
buyers, orders per user before (weeks -8 to -1): 2.74
buyers, orders per user after (weeks 0 to 7): 2.93
others, n: 14,533
others, orders per user before (weeks -8 to -1): 2.05
others, orders per user after (weeks 0 to 7): 2.22
```

Buyers ordered more in both windows, before the pass existed as well as after. Before week 0 they placed 2.74 orders per user against 2.05 for everyone else; after week 0, 2.93 against 2.22. The output counts the users in each group.

## The naive difference {#the-naive-difference}

To say what the pass did for a buyer, you need what that buyer would have ordered without it, and the logs never show it. Each user has two **potential outcomes**: the orders the user would place with the pass, and the orders that the user would place without it. The companion book's [section on the app and the question](https://rollingedition.com/experimentation-and-ab-testing/s/the-app-and-the-question) defines this for the app's button. Here the definition stands alone: a unit's potential outcomes are the values its outcome would take under each treatment it could receive, and only one of them is ever seen. The framework goes back to Neyman's 1923 essay, in its 1990 translation in *Statistical Science* 5(4) ([the Berkeley copy](https://digitalassets.lib.berkeley.edu/sdtr/ucb/text/235.pdf)), and [Hernán and Robins](https://miguelhernan.org/whatifbook) credit Rubin (1974) with extending it to observational studies.

An **estimand** is the exact quantity that a study sets out to learn, such as a drug's average effect on the people who took it. It's named before any data are read, and it isn't the estimate, which is the number that the data give for it. This question is about the people who bought the pass, so its estimand is an average over them. The **average treatment effect on the treated (ATT)** is the average effect of a treatment on those who received it: their average outcome minus what that average would have been without the treatment. It can differ from the average effect on everyone. Here it is the mean, over the buyers, of the difference between each buyer's two potential outcomes.

The average over everyone has a name of its own. The **average treatment effect (ATE)** is the mean, over everyone in a population, of the difference between the outcome each would have with the treatment and the outcome they would have without it. In this chapter the population is every user in the logs. The two averages differ when the difference between potential outcomes varies between treated and untreated users. Here the ATE is 0.237 and the ATT is 0.245, close enough that the choice of target barely moves the truth in this world (chapter 3 shows what it changes).

The naive estimate is the buyers' orders minus the others', after week 0.

Example `naive-difference` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The naive difference: orders per user after week 0 for buyers minus everyone else, with a percentile bootstrap
interval over users. It prints the simulator's true ATT beside it. The point the prose draws from it: the naive
difference lands far above the true effect on the buyers, because buyers were already ordering more."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

from lib import report, world
from lib.estimates import naive_difference

logs = world.scenario("delivery-pass").observed
bought = logs["pass"]

n = len(bought)
n_buyers = int(bought.sum())

# the interval is over users, from this example's named stream (first-causal-readout reuses these draws)
estimate, lo, hi = naive_difference(logs, world.stream("analysis/naive-difference/bootstrap"))

true_att = world.expected_difference("delivery-pass", "ATT")  # the simulator's truth, printed beside the estimate

report.show("users (n)", report.count(n))
report.show("buyers (n)", report.count(n_buyers))
report.show("others (n)", report.count(n - n_buyers))
report.show("naive difference, buyers minus others, orders per user, weeks 0 to 7",
            f"{report.fixed(estimate, 2)} {report.interval(lo, hi, 2)}")
report.show("interval", "95% percentile bootstrap over users, B = 500")
report.show("true effect (simulator), ATT for buyers, orders per user", report.fixed(true_att, 3))
report.show("naive difference as a multiple of the true ATT", report.fixed(estimate / true_att, 2))
```

Output:

```text
users (n): 20,000
buyers (n): 5,467
others (n): 14,533
naive difference, buyers minus others, orders per user, weeks 0 to 7: 0.71 [0.58, 0.83]
interval: 95% percentile bootstrap over users, B = 500
true effect (simulator), ATT for buyers, orders per user: 0.245
naive difference as a multiple of the true ATT: 2.92
```

The naive difference lands at 2.92 times the true ATT, and its interval does not contain it. The naive difference itself is 0.71 [0.58, 0.83] orders per user. The interval is a percentile bootstrap over users: the example draws 500 resamples of users, and the interval is the middle 95% of the estimates from those resamples. That number describes who buys the pass, not what the pass does.

## The gap before the pass {#the-gap-before-the-pass}

A **confounder** is a variable that affects both who gets a treatment and the outcome, such as how ill people were to begin with. Unless the comparison allows for it, its effect gets mixed up with the treatment's. Pre-period orders belong in the adjustment for a reason of their own: in the simulator they cause nothing after week 0, but each user's choice to buy reads them, and the same underlying order rate that produced them also drives later orders. The buyers' higher ordering before week 0 is a sign of confounding, because whatever made users buy the pass may also have made them order more. Part of the gap runs the other way, though. A user's own ordering before week 0 moved the choice, since new users who had ordered least almost never bought, so the gap is partly selection on a noisy count, which does not carry into weeks 0 to 7. The gap before week 0 shows confounding and selection on the noisy count together, before the pass could act. The same buyers-minus-others difference, computed on weeks -8 to -1, when the pass had not started, is the pre-period gap.

The simulator's truth for that window is 0.000, because the pass starts at week 0.

Example `gap-before-the-pass` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The same buyers-minus-others difference, on the eight weeks before week 0, when the pass had not started. Orders
before week 0 cannot be an effect of the pass, so this gap is selection: it is the confounding the naive difference
carries. The true effect before week 0 is zero by construction: the simulator plants the pass's effect only on
orders from week 0. The point the prose draws from it: buyers already ordered more before the pass."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, world
from lib.bootstrap import bootstrap_interval

logs = world.scenario("delivery-pass").observed
bought = logs["pass"]
before = logs["pre_orders"].astype(float)  # orders in weeks -8 to -1, before the pass existed

n = len(bought)


def gap(idx):
    """Buyers minus others on pre-period orders, among the users at positions idx."""
    y, b = before[idx], bought[idx]
    return y[b].mean() - y[~b].mean()


estimate = gap(np.arange(n))
lo, hi = bootstrap_interval(gap, n, world.stream("analysis/gap-before-the-pass/bootstrap"), B=500)

report.show("pre-period gap, buyers minus others, orders per user, weeks -8 to -1",
            f"{report.fixed(estimate, 2)} {report.interval(lo, hi, 2)}")
report.show("interval", "95% percentile bootstrap over users, B = 500")
report.show("n, buyers and others", f"{report.count(bought.sum())} and {report.count(n - bought.sum())}")
# no pass before week 0, so the simulator's effect there is zero: the gap is all selection
report.show("true effect before week 0 (simulator), orders per user", report.fixed(0.0, 3))
assert estimate > 0, "buyers should already order more before week 0 in this world"
```

Output:

```text
pre-period gap, buyers minus others, orders per user, weeks -8 to -1: 0.69 [0.55, 0.81]
interval: 95% percentile bootstrap over users, B = 500
n, buyers and others: 5,467 and 14,533
true effect before week 0 (simulator), orders per user: 0.000
```

The pre-period gap is 0.69 [0.55, 0.81], and the [naive difference](#the-naive-difference) is 0.71 [0.58, 0.83]. The two are close in size, which is arithmetic on two numbers and not a measure of the bias. It is tempting to take the pre-period gap away from the naive difference, which leaves almost nothing. That subtraction would estimate the ATT only if both groups would have moved in parallel without the pass. Here they would not, because buyers were picked partly on a noisy pre-period count, which drifts back after week 0, so this chapter does not use the subtraction. A before-and-after comparison needs its own assumptions about how both groups would have moved without the pass, and these logs do not check them.

**Working rule:** Before you read a difference between treated and untreated users after a change, compute the same difference on a window before the change. If it is large, don't read the after-period difference as the change's effect, and don't subtract the gap either, unless both groups would have moved in parallel without the change; adjust for what made the groups differ first.

## Adjust for history {#one-adjustment-for-history}

**Regression adjustment** is a way to estimate a treatment's effect: fit a regression of the outcome on the treatment and on characteristics measured before it. The treatment's coefficient then compares like with like on those characteristics, which can reduce bias in observational data and noise in experiments. Here the characteristics are covariates from the logs, and the coefficient on the pass compares buyers and others as if they shared those covariates, through the fitted line. The companion book uses [regression adjustment](https://rollingedition.com/experimentation-and-ab-testing/s/regression-adjustment) for the second purpose, to reduce variance in a randomised test. This book adds that without randomisation the adjustment carries the identification too, not only the precision. It removes the gap only if the covariates are the right ones.

This chapter adjusts for three covariates: pre-period orders, city and platform. That is the set that the book's proposal named, and it is a rough choice. Zones are not in the adjustment yet, and [chapter 3](#the-choice-model-by-hand) adds them.

Writing the regression out by hand shows where the coefficient comes from: it solves the normal equations and computes HC1 standard errors, which multiply the robust sandwich variance by n/(n-k), a small-sample factor. Then the example checks the result against the fit from statsmodels, and the two must agree to within `1e-8`. Before you run it, predict: will adjusting for history move the naive difference onto the true ATT, short of it or past it?

Example `adjust-for-history` (Python 3.13.16 · numpy 2.5.5 · pandas 3.1.2 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.1:

```python
"""One regression adjustment: orders after week 0 on the pass, with pre-period orders, city and platform as controls.
The coefficient on the pass is computed by hand in numpy (normal equations, HC1 standard errors), then checked
against statsmodels at the pin. The point the prose draws from it: adjusting for history moves the estimate past the
truth, because the set chosen here is a rough one (chapter 2 checks it against the graph)."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np
import statsmodels.api as sm

from lib import report, world
from lib.estimates import adjusted_pass, pass_design
from lib.ols import hc1_ols

logs = world.scenario("delivery-pass").observed
X, names = pass_design(logs)          # intercept, pass, pre-period orders, city and platform dummies
y = logs["orders"].astype(float)
j = names.index("pass")

# by hand: the book's own code, normal equations and the HC1 sandwich
beta, se = hc1_ols(X, y)
coef, coef_se = beta[j], se[j]
lo, hi = coef - 1.96 * coef_se, coef + 1.96 * coef_se   # normal approximation

# the same fit from statsmodels with its own HC1 covariance; the two must agree
fit = sm.OLS(y, X).fit(cov_type="HC1")
assert np.allclose(beta, fit.params, rtol=0, atol=1e-8), "by-hand coefficients differ from statsmodels"
assert np.allclose(se, fit.bse, rtol=0, atol=1e-8), "by-hand HC1 errors differ from statsmodels"
assert report.fixed(coef, 3) == report.fixed(fit.params[j], 3)

# the helper the readout uses must give the same number
assert report.fixed(adjusted_pass(logs)[0], 3) == report.fixed(coef, 3)

report.show("adjusted for", "pre-period orders, city, platform")
report.show("not adjusted for", "new, office, log_basket, zone")
report.show("n", report.count(len(y)))
report.show("OLS pass coefficient, by hand (not the ATT or the ATE)",
            f"{report.fixed(coef, 3)} {report.interval(lo, hi, 3)}")
report.show("OLS pass coefficient, HC1 SE",
            f"{report.fixed(coef_se, 3)} (interval: normal approximation, 1.96 x SE)")
report.show("OLS pass coefficient, statsmodels HC1",
            f"{report.fixed(fit.params[j], 3)} (SE {report.fixed(fit.bse[j], 3)})")
report.show("pre-period orders coefficient", report.fixed(beta[names.index("pre_orders")], 3))

# the simulator's truths, printed beside the estimate, labelled with their estimands
report.show("true effect (simulator), ATT for buyers, orders per user",
            report.fixed(world.expected_difference("delivery-pass", "ATT"), 3))
report.show("true effect (simulator), ATE for all users, orders per user",
            report.fixed(world.expected_difference("delivery-pass", "ATE"), 3))
```

Output:

```text
adjusted for: pre-period orders, city, platform
not adjusted for: new, office, log_basket, zone
n: 20,000
OLS pass coefficient, by hand (not the ATT or the ATE): 0.131 [0.059, 0.203]
OLS pass coefficient, HC1 SE: 0.037 (interval: normal approximation, 1.96 x SE)
OLS pass coefficient, statsmodels HC1: 0.131 (SE 0.037)
pre-period orders coefficient: 0.843
true effect (simulator), ATT for buyers, orders per user: 0.245
true effect (simulator), ATE for all users, orders per user: 0.237
```

The regression's pass coefficient is 0.131 [0.059, 0.203]. If the three covariates blocked every backdoor [path](#confounders-colliders-and-mediators) and orders were a straight line in them, it would be a weighted average of users' effects, which is neither the ATT nor the ATE. In this world they don't ([the assumed graph](#the-assumed-graph-and-figure)), so it is that average plus a bias. The pre-period orders coefficient is 0.843: holding the pass and the other covariates fixed, each order that a user placed before week 0 goes with that many more orders in weeks 0 to 7. The adjusted estimate is far below the naive difference, and below the truth as well.

## What the adjustment assumes, and where it lands {#the-assumed-graph-and-figure}

An adjustment is only as good as the graph behind it. The regression's pass coefficient reads as a causal quantity under, among others, two assumptions. The first is the backdoor condition: every path between the pass and orders that begins with an arrow into the pass must be blocked by the three covariates, and none of them may be caused by the pass. Pearl (1995), in [*Causal diagrams for empirical research*](https://doi.org/10.1093/biomet/82.4.669), *Biometrika* 82(4), states that condition as a rule on a graph. The second is that the mean of orders must be a straight line in those covariates. No data can check the first assumption, because a test on the logs cannot find a confounder that the logs do not hold. The second is checkable in principle, and this chapter does not check it. The rest are in plain words: every kind of user could have bought the pass or not, the pass is one thing, and one user's pass doesn't change another's orders. [Chapter 2](#the-assumptions-behind-an-estimate) sets them out.

The simulator is the book's own world, and its graph shows what the first assumption requires.

It has four more covariates that move the pass and the orders, which this regression does not adjust for. `new` and `zone` move both the pass and the orders. `office` moves orders through the fee, and `log_basket` stands for the basket that sets the fee. In that world the first assumption is false for this set of covariates, so the regression's pass coefficient is biased, and the readout that follows is read with that in mind.

The pre-period orders coefficient, 0.843, shows why fit is not cause. It predicts orders after week 0 well, yet in the simulator pre-period orders cause nothing after week 0: they stand in for each user's order rate. So a coefficient that explains orders well need not be a cause, as [Machine Learning with Tabular Data](https://rollingedition.com/machine-learning-with-tabular-data/s/explain-what-goes-wrong) puts it for model explanations.

Example `first-causal-readout` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The first readout: the naive difference and the adjusted pass coefficient, each with its interval, against the true
ATT the simulator was built with. It draws one figure of the three and prints how far each estimate lies from the
truth. The point the prose draws from it: adjustment removes most of the naive difference's distance from the truth
but lands below it, and the interval of the adjusted estimate still misses the truth in this world."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, world
from lib.estimates import adjusted_pass, naive_difference
from lib.figures import ACCENT, INK, new_figure, save

logs = world.scenario("delivery-pass").observed

# the naive difference uses the stream of naive-difference.py, so its interval is the one that example printed
naive_est, naive_lo, naive_hi = naive_difference(logs, world.stream("analysis/naive-difference/bootstrap"))
adj_est, _, adj_lo, adj_hi, _, _ = adjusted_pass(logs)  # HC1 normal approximation: no draws

att = world.expected_difference("delivery-pass", "ATT")  # the truths, printed beside the estimates
ate = world.expected_difference("delivery-pass", "ATE")
report.show("true effect (simulator), ATT for buyers, orders per user", report.fixed(att, 3))
report.show("true effect (simulator), ATE for all users, orders per user", report.fixed(ate, 3))
report.show("naive difference, buyers minus others (ATT is the target), orders per user",
            f"{report.fixed(naive_est, 2)} {report.interval(naive_lo, naive_hi, 2)}")
report.show("adjusted OLS pass coefficient (not an ATT), orders per user",
            f"{report.fixed(adj_est, 3)} {report.interval(adj_lo, adj_hi, 3)}")

for label, est, lo, hi in (("naive difference", naive_est, naive_lo, naive_hi),
                           ("adjusted OLS pass coefficient", adj_est, adj_lo, adj_hi)):
    miss = est - att
    report.show(f"{label}, distance from the true ATT, orders per user", report.fixed(miss, 3))
    report.show(f"{label}, distance from the true ATT, relative", report.percent(miss / att))
    report.show(f"{label}, interval contains the true ATT", "yes" if lo <= att <= hi else "no")

# adjustment removes most of the naive gap and lands below the truth: both are facts this world shows, so they are asserts
assert abs(adj_est - att) < abs(naive_est - att), "adjustment should move the estimate toward the truth"
assert abs(adj_est - att) > 0.05, "adjustment should not close the whole gap"
assert adj_est < att, "the adjusted coefficient lands below the truth in this world"
assert naive_lo > att, "the naive interval should sit above the true ATT"
assert adj_hi < att, "the adjusted interval should sit below the true ATT"
report.show("adjusted OLS pass coefficient, below the true ATT, orders per user", report.fixed(att - adj_est, 3))

# the one figure: the two estimates with their intervals, and the true ATT as a dashed line
fig, ax = new_figure()
x = np.array([0.0, 1.0])
est = np.array([naive_est, adj_est])
yerr = np.array([[naive_est - naive_lo, adj_est - adj_lo], [naive_hi - naive_est, adj_hi - adj_est]])
ax.errorbar(x, est, yerr=yerr, fmt="o", color=ACCENT, capsize=4, label="estimate, 95% interval")
ax.axhline(att, color=INK, linestyle="--", label="true ATT (simulator)")
ax.set_xticks(x, ["naive difference", "adjusted pass coefficient"])
ax.set_xlim(-0.5, 1.5)
ax.set_ylabel("orders per user, weeks 0 to 7")
ax.legend(loc="upper right")
save(fig, "naive-adjusted-true")
```

Output:

```text
true effect (simulator), ATT for buyers, orders per user: 0.245
true effect (simulator), ATE for all users, orders per user: 0.237
naive difference, buyers minus others (ATT is the target), orders per user: 0.71 [0.58, 0.83]
adjusted OLS pass coefficient (not an ATT), orders per user: 0.131 [0.059, 0.203]
naive difference, distance from the true ATT, orders per user: 0.470
naive difference, distance from the true ATT, relative: 191.9%
naive difference, interval contains the true ATT: no
adjusted OLS pass coefficient, distance from the true ATT, orders per user: -0.114
adjusted OLS pass coefficient, distance from the true ATT, relative: -46.4%
adjusted OLS pass coefficient, interval contains the true ATT: no
adjusted OLS pass coefficient, below the true ATT, orders per user: 0.114
figure: figures/naive-adjusted-true.svg
```

Adjustment moves the estimate past the true ATT, because the set leaves out `new`, `zone`, `office` and `log_basket`: from 0.470 above it to 0.114 below it, -46.4% relative.

*Figure 1.1. The naive difference, the regression's pass coefficient and the true ATT (simulator), each with a 95% interval.*

![The naive difference sits far above the dashed line of the true ATT; the regression's pass coefficient sits below the line, and neither interval reaches it](https://rollingedition.ai/books/causal-inference-for-data-scientists/2027.01.1/figures/naive-adjusted-true.svg)

Figure 1.1 draws those three numbers, with the true ATT as a dashed line. What the figure adds is the two intervals on either side of that line: the naive interval lies above it, and the adjusted interval lies below it.

## What is still rough {#what-is-still-rough}

The chapter has an estimate and an interval, and neither can be trusted yet, because the adjustment lands below the truth the simulator was built with. Six things make it rough, and the rest of the book takes them in turn:

- **Which variables belong in the regression.** The set leaves out `new`, `zone`, `office` and `log_basket`, and each of them moves both the pass and orders. [Chapter 2](#the-backdoor-criterion) draws the graph that says which ones do.
- **Buyers with no comparable non-buyers.** Some users had almost no chance of buying, so no buyer is like them, and no adjustment can compare them. This matters most for the ATE. [Chapter 3](#overlap-and-trimming) checks where the two groups overlap.
- **The straight-line model of orders.** The regression assumes orders move in a straight line. [Chapter 4](#why-fitting-and-estimating-on-the-same-users-biases) fits an outcome model that can bend.
- **One average.** The ATT is one number, and it hides who gains. [Chapter 5](#why-one-average-hides-who-gains) finds who gains.
- **How wrong the answer could be, and what the logs missed.** Some household effects that the logs don't record could move every estimate in this chapter together. In this chapter's world there is none; [chapter 6](#a-household-nobody-logged) switches one on, and shows how wrong that could be.
- **Questions about zones and rules.** Zones that were chosen, and a rule that assigns free delivery, need other designs. [Chapter 8](#two-groups-and-two-periods) starts with zones that waited.

## Decisions for the first estimate {#decisions-for-the-first-estimate}

- **The target is the ATT for buyers.** The question is what the pass did for the users who bought it. The ATE is printed beside it, because it answers another question.
- **Both differences carry a 95% percentile bootstrap over users, with 500 resamples.** The regression's pass coefficient uses its analytic HC1 standard error and a normal approximation instead.
- **The figure reuses the naive difference's bootstrap draws,** so the interval it shows is the one that the naive-difference example printed.
- **The adjustment uses pre-period orders, city and platform.** These are the rough choice that the book's proposal named. [The list](#what-is-still-rough) says what they leave out.

Before you read a difference after a change, read the same difference before it. Name the estimand before the number, and read a regression's pass coefficient as an effect only when its covariates block every backdoor path.
