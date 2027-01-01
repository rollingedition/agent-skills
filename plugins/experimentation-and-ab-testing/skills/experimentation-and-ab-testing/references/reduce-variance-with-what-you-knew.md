---
title: "Experimentation and A/B Testing"
chapter: "Reduce variance with what you knew before"
chapter_id: reduce-variance-with-what-you-knew
book: experimentation-and-ab-testing
edition: 2027.01.2
verified: 2027-01-01
edition_code: T8EQ-SMVZ
canonical: https://rollingedition.com/experimentation-and-ab-testing/reduce-variance-with-what-you-knew
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Reduce variance with what you knew before,” chapter 6 of Experimentation and A/B Testing, Edition 2027.01.2, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/experimentation-and-ab-testing/reduce-variance-with-what-you-knew. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Reduce variance with what you knew before

This chapter tightens a test's interval with what each user did before it began, checks that adjustment three ways, and shows why a covariate measured after assignment biases the result.

The free-delivery threshold test that [chapter 4](#size-a-test-before-it-starts) sized has 50,000 users. Its interval is set by how much those users' orders vary, and part of that variation is already known. Each user has weeks of orders behind them before the test starts. [Chapter 1's list of what is still rough](#what-is-still-rough) set four weeks of unused history aside for this chapter, and this chapter uses it on the test that chapter 4 sized. It uses each user's orders in the 28 days before the test to predict part of what they order during the test, subtracts that part, and compares the arms on what is left. The spread of the difference shrinks, and the estimate keeps its meaning.

The adjustment works only for some measurements. A covariate has to be something the change cannot move, and much of this chapter is about the measurements to refuse. Every example here uses the free-delivery threshold test. Its outcome is orders per user over the 14 test days, which run from day 0 to day 13, and its covariate is orders over the 28 days before, from day minus 28 to day minus 1.

## A covariate measured before the test {#a-covariate-measured-before-the-test}

A covariate is a measurement of each user or other unit, besides its group and its outcome, that an analysis takes into account, such as past spending. In an experiment, one taken before the start can reduce noise without biasing the result. This chapter adjusts only for pre-treatment covariates, measured before assignment, which the change cannot move. The test's arms come from the hash rule that [chapter 3](#assign-users-and-check-the-split) checks, so each user's history is whatever it was before the change reached them. No arm can move a day that ended before the test began.

That is the whole argument for using history. Randomisation gives each arm a fair sample of the same users, so the two arms' histories differ only by chance. A gap in history between the arms says nothing about the change. It is a gap the adjustment can correct, and the correction is only honest because the history was fixed before the change could act on it.

The history has to stop on the day before the test starts, which in this book is day minus 1. In this book's test the first day is day 0, and the history window is days minus 28 to minus 1. Chapters 1 to 4 never read those days, and [chapter 5](#capping-heavy-tails) used them only to set its capping threshold. This chapter is the first to put them into an estimate.

**Working rule:** Use a covariate only when every value of it was measured before the first day of assignment. Write its window, and the day the window ends, into the plan before the test starts. A measurement that the test could have moved stays out of the adjustment, however well it predicts the outcome.

## Adjust with CUPED {#adjust-with-cuped}

[Chapter 4's sample-size formula](#sample-size-by-formula) takes σ, the spread of one user's outcome, and the users that the formula requires grow with σ squared. Chapter 4 computes 49,968 users for a 5% effect at 80% power, both arms together, and the plan sets 50,000 for this test. With a covariate, the spread that matters is the spread of the adjusted outcome. The paper's algebra makes it the unadjusted spread times the square root of one minus the squared correlation between outcome and covariate. The formula's σ squared falls by that factor, and so do the users it requires. The users saved in this section are counted against the same 50,000.

CUPED, short for controlled-experiment using pre-experiment data, is a way to make an A/B test more precise. It adjusts each user's outcome by what their earlier behaviour predicts, which removes variation the change didn't cause, so smaller effects can be detected. Deng, Xu, Kohavi and Walker (2013) introduced it, and set out its form, in a [WSDM paper](https://www.exp-platform.com/Documents/2013-02-CUPED-ImprovingSensitivityOfControlledExperiments.pdf). In the book's notation, with Y the outcome and X the covariate:

```
adjusted outcome = Y - theta * (X - mean of X over both arms)
theta = covariance of Y and X / variance of X
```

The formula subtracts θ times each user's centred pre-test value from their outcome, with θ chosen to remove the most variance. θ is the CUPED coefficient. It is the slope of the outcome on the covariate, so a user with one more order before the test has θ more orders in the test taken away. The adjustment removes the part of each user's test orders that their history predicts. X is centred on its mean over all users in the test, so the adjusted outcome keeps the overall average. Each arm's mean moves by θ times that arm's covariate gap from it, which is what moves the difference below.

The paper shows one thing about this form that matters here: the variance of the adjusted difference is the unadjusted variance times one minus the squared correlation between the outcome and the covariate. With θ estimated from the test's own data, the adjusted difference is unbiased in large samples, because its bias shrinks as n grows ([Lin 2013](https://arxiv.org/abs/1208.2301)), provided the covariate was measured before assignment. The paper reports that on Bing's experiments the method cut variance by about 50%, which it presents as the same power with half the users. That is one platform's result.

The book's θ is computed inside each arm first. Each arm is centred on its own mean, and the slope is taken over both arms together. The difference between the arms therefore cannot enter θ.

Example `cuped-by-hand` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.2:

```python
"""Adjust the test with CUPED: subtract the part of each user's outcome that their pre-test orders predict.

The covariate is orders in the 28 days before the test, which no arm can move. The share of variance removed is what
the users-saved line rests on, and the simulator's expected effect is printed last as the truth to compare with.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

from lib import stats, variance, world

run = world.run_experiment("free-delivery-threshold")
test, pre = run.days >= 0, run.days < 0
arm = (run.labels == "treatment").astype(int)  # 0 for control, 1 for treatment
y = run.observed.orders[:, test].sum(axis=1).astype(float)  # orders over the 14 test days
x = run.observed.orders[:, pre].sum(axis=1).astype(float)  # orders over the 28 days before the test

# Theta from both arms pooled, each centred on its own arm's mean, so the difference between arms can't enter it.
theta = variance.cuped_theta(y, x, arm=arm)
adjusted = variance.cuped_adjust(y, x, theta)
print(f"theta: {theta:.3f}")

raw = stats.difference(y[arm == 0], y[arm == 1])
cuped = stats.difference(adjusted[arm == 0], adjusted[arm == 1])
var_raw, var_adj = raw.se ** 2, cuped.se ** 2
removed = 1 - var_adj / var_raw  # the share of the raw variance the covariate takes out
print(f"variance of the raw difference: {var_raw:.6f}")
print(f"variance of the adjusted difference: {var_adj:.6f}")
print(f"share of variance removed: {removed:.1%}")
# The adjusted test needs (1 - removed) of the users for the same standard error, so this many users are saved.
print(f"users saved for the same precision: {len(y) * removed:,.0f} of {len(y):,}")
assert cuped.high - cuped.low < raw.high - raw.low  # the adjustment narrows the interval on this run

# The adjusted point moves by theta times this gap: the arms' pre-test orders differ by chance on this run.
gap = x[arm == 1].mean() - x[arm == 0].mean()
print(f"pre-test orders per user, treatment minus control: {gap:+.3f}")
print(f"unadjusted difference: {raw.diff:+.3f} orders per user, interval [{raw.low:.3f}, {raw.high:.3f}], "
      f"n = {len(y):,}")
print(f"CUPED-adjusted difference: {cuped.diff:+.3f} orders per user, interval [{cuped.low:.3f}, {cuped.high:.3f}], "
      f"n = {len(y):,}")
truth = world.expected_difference("free-delivery-threshold", "orders_per_user")
print(f"true effect (simulator): {truth:+.3f} orders per user")
```

Output:

```text
theta: 0.365
variance of the raw difference: 0.000111
variance of the adjusted difference: 0.000067
share of variance removed: 39.4%
users saved for the same precision: 19,703 of 50,000
pre-test orders per user, treatment minus control: -0.035
unadjusted difference: +0.008 orders per user, interval [-0.013, 0.028], n = 50,000
CUPED-adjusted difference: +0.020 orders per user, interval [0.004, 0.036], n = 50,000
true effect (simulator): +0.024 orders per user
```

The adjustment takes out 39.4% of the variance of the difference, worth 19,703 of 50,000 users at the same precision.

θ comes out at 0.365, and the variance of the estimated difference falls by 39.4%.

The point estimate moves too, and the reason is [the chance gap from the first section](#a-covariate-measured-before-the-test). In the 28 days before the test, treatment minus control was -0.035 orders per user. The treatment arm's users had ordered slightly less before the test, by chance. The adjustment subtracts θ times that gap, so it credits treatment for the shortfall, and the adjusted estimate sits higher than the unadjusted one. The unadjusted difference is +0.008 orders per user, interval [-0.013, 0.028], n = 50,000. The adjusted difference is +0.020 orders per user, interval [0.004, 0.036], n = 50,000. The simulator's effect, printed as the truth, is +0.024 orders per user.

On this run, the adjustment changes what the interval says. The unadjusted interval includes zero, and the adjusted one does not. The adjusted estimate is also closer to the simulator's effect. One run does not show that the adjustment always lands nearer the truth. What the theory promises is an estimate that is unbiased in large samples, with a smaller spread, as long as the covariate comes from before assignment.

**Working rule:** Report the unadjusted difference beside the adjusted one, each with its interval and n. When the two estimates differ a lot, look at the covariate's gap between the arms before you trust the adjusted interval, and report that gap with the result.

## Check the adjustment with a regression {#regression-adjustment}

Many teams already run regressions on their tests, and they will ask whether the adjustment is one. For this design it gives the same estimate. Regression adjustment is a way to estimate a treatment's effect: fit a regression of the outcome on the treatment and on characteristics measured before it. The treatment's coefficient then compares like with like on those characteristics, which can reduce bias in observational data and noise in experiments. Here it is an ordinary least squares fit of the outcome on the arm and on the centred covariate, with standard errors that stay valid when users' outcomes vary by different amounts:

```
orders = a + b * treatment + c * (covariate - its mean)
```

The fit has one slope, c, shared by both arms, and no treatment-by-covariate interaction. The coefficient b on the arm is the effect. With one slope for both arms, that slope is the pooled within-arm θ from [adjust with CUPED](#adjust-with-cuped), so b is the CUPED difference. The point estimate matches, and the interval agrees to three decimals.

The robust standard errors are there because of a result by Lin (2013), ["Agnostic notes on regression adjustments to experimental data: Reexamining Freedman's critique"](https://arxiv.org/abs/1208.2301) in the *Annals of Applied Statistics*. It shows that the Huber–White sandwich standard error is consistent or asymptotically conservative, whether or not the interactions are in the model. The same paper shows that least squares adjustment with a full set of treatment-by-covariate interactions cannot hurt asymptotic precision, while without the interactions it can. This chapter's fit has no interactions, and its interval is the no-interaction fit's interval. Nothing in the examples tests whether the interacted fit would do better.

Example `cuped-three-ways` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.2:

```python
"""The same CUPED adjustment three ways: this book's regression code, statsmodels, and tea-tasting's covariate option.

All three fit y = a + b * treatment + c * (covariate - its mean), with no interaction, so one slope serves both arms;
b is the effect. The HC1 robust standard errors are the regression's; tea-tasting fits its own covariate slope.
They should agree to three decimals, and the assertions check that they do.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

import pandas as pd
import statsmodels.formula.api as smf
import tea_tasting as tt

from lib import variance, world

run = world.run_experiment("free-delivery-threshold")
test, pre = run.days >= 0, run.days < 0
arm = (run.labels == "treatment").astype(int)  # 0 for control, 1 for treatment
y = run.observed.orders[:, test].sum(axis=1).astype(float)  # orders over the 14 test days
x = run.observed.orders[:, pre].sum(axis=1).astype(float)  # orders over the 28 days before the test
n = len(y)

book = variance.regression_adjust(y, arm, x)  # this book's code: OLS with HC1 standard errors
frame = pd.DataFrame({"orders": y, "treatment": arm, "covariate": x - x.mean()})
fit = smf.ols("orders ~ treatment + covariate", data=frame).fit(cov_type="HC1")  # statsmodels, formula form
low, high = fit.conf_int().loc["treatment"]
# tea-tasting's Mean with a covariate: its own CUPED fit, on a frame with one row per user and the arm as text.
users = pd.DataFrame({"variant": run.labels, "orders": y, "orders_pre_28d": x})
result = tt.Experiment(orders=tt.Mean("orders", covariate="orders_pre_28d")).analyze(users, control="control")
tea = result["orders"]

print(f"book's regression code, diff: {book.diff:+.3f} orders per user, interval [{book.low:.3f}, {book.high:.3f}], "
      f"n = {n:,}")
print(f"statsmodels OLS, diff: {fit.params['treatment']:+.3f} orders per user, interval [{low:.3f}, {high:.3f}], "
      f"n = {n:,}")
print(f"tea-tasting Mean with covariate, diff: {tea.effect_size:+.3f} orders per user, interval "
      f"[{tea.effect_size_ci_lower:.3f}, {tea.effect_size_ci_upper:.3f}], n = {n:,}")
# The book's code and statsmodels fit the same design, so they agree to rounding error.
assert abs(book.diff - fit.params["treatment"]) < 1e-9
assert abs(book.high - high) < 1e-6
# tea-tasting differs in the sixth decimal: it fits its slope over both arms pooled, without centring each arm first.
assert abs(book.diff - tea.effect_size) < 0.0005
```

Output:

```text
book's regression code, diff: +0.020 orders per user, interval [0.004, 0.036], n = 50,000
statsmodels OLS, diff: +0.020 orders per user, interval [0.004, 0.036], n = 50,000
tea-tasting Mean with covariate, diff: +0.020 orders per user, interval [0.004, 0.036], n = 50,000
```

Three fits give the same difference and the same interval to the printed digits: this book's regression code, a statsmodels OLS fit with HC1 standard errors, one form of the sandwich (statsmodels 0.15.0), and tea-tasting's covariate option (tea-tasting 2.0.0). tea-tasting has no separate CUPED class. Its `Mean` takes a `covariate` argument and fits its slope over both arms pooled, without centring each arm first, so its estimate differs from the book's in the sixth decimal. The example's assertions require the statsmodels fit to match this book's code to rounding error, and tea-tasting's estimate to lie within 0.0005 of it.

All three print +0.020 orders per user, interval [0.004, 0.036], n = 50,000, each with its interval and n.

**Working rule:** Fit the adjustment as a regression when the team already runs one, with robust standard errors. Say whether the arms share one slope, and centre the covariate on its overall mean, so that the arm's coefficient stays the average effect once interactions are in. Add treatment-by-covariate interactions when you want the no-loss result that Lin gives.

## Predict the covariate from history {#predicting-the-covariate}

A single number, orders in the 28 days before the test, summarises a user's history in one way. Sessions, basket size and the user's city are also measured before the test, and any of them may carry information about the orders. This chapter calls such a covariate CUPAC and builds it as follows. It replaces the single pre-test value with a prediction from several features, fitted on earlier history only.

The predictor is a least-squares fit. Its inputs are the features of an earlier window, days minus 56 to minus 29: each user's orders, sessions and basket size, a flag for the `is_new` field, and indicators for two cities and two platforms. Its target is the orders in the window after that, days minus 28 to minus 1. The fitted coefficients are then applied to the features of the 28 days before the test, and the prediction for each user becomes the covariate. The lagged orders are in the features on purpose, because the target is the next window's orders, and they are the feature closest to it. The fit never sees the test, and the arm and the test's outcome are never inputs.

A fit on the same window it predicts would look better than it is. [Chapter 5](#choose-and-compute-the-metrics) uses the same history-only rule for its capping thresholds.

Before running it, guess whether a predictor built from eight features will remove much more of the variance than the pre-test orders alone.

Example `cupac` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.2:

```python
"""CUPAC: predict each user's orders in the next 28-day window from earlier features, and use the prediction as the
covariate.

The predictor is a least-squares fit from window A (days -56 to -29, orders included) to window B's orders (days -28 to
-1). Its coefficients are then applied to window B's features. No test-period data enters the fit.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

import numpy as np

from lib import metrics, stats, variance, world

run = world.run_experiment("free-delivery-threshold")
test, pre = run.days >= 0, run.days < 0
users = run.population.users
# Window A, days -56 to -29. Before the test nobody has the change, so the simulator's untreated ('baseline') draws
# are what every user did.
earlier = world.simulate(users, np.arange(-56, -28))["baseline"]
window_b = metrics.window(run.observed, pre)

# The target is window B's orders over all 28 days, the same length as the features, so the fit maps one window to the
# next. The test is 14 days; theta in the adjustment absorbs the difference in scale.
target = window_b.orders.sum(axis=1).astype(float)
predictor = variance.cupac_fit(variance.cupac_features(earlier, users), target)  # fitted on window A only
share = variance.in_sample_share(target, predictor.predict(variance.cupac_features(earlier, users)))
print(f"history fit, share of the window-B orders explained (in sample): {share:.1%}")

arm = (run.labels == "treatment").astype(int)  # 0 for control, 1 for treatment
y = run.observed.orders[:, test].sum(axis=1).astype(float)  # orders over the 14 test days
x = run.observed.orders[:, pre].sum(axis=1).astype(float)  # CUPED's covariate: orders in the 28 days before the test
cupac_x = predictor.predict(variance.cupac_features(window_b, users))  # the fitted rule applied to window B's features
print(f"correlation of the CUPAC covariate with pre-test orders: {np.corrcoef(cupac_x, x)[0, 1]:.3f}")

raw = stats.difference(y[arm == 0], y[arm == 1])
results = {}
for label, covariate in (("CUPED", x), ("CUPAC", cupac_x)):
    theta = variance.cuped_theta(y, covariate, arm=arm)
    adjusted = variance.cuped_adjust(y, covariate, theta)
    results[label] = stats.difference(adjusted[arm == 0], adjusted[arm == 1])
    removed = 1 - results[label].se ** 2 / raw.se ** 2  # the share of the raw variance the covariate takes out
    print(f"{label}, share of variance removed: {removed:.1%}")
    print(f"{label}, users saved for the same precision: {len(y) * removed:,.0f} of {len(y):,}")

cupac = results["CUPAC"]
print(f"CUPAC-adjusted difference: {cupac.diff:+.3f} orders per user, interval [{cupac.low:.3f}, {cupac.high:.3f}], "
      f"n = {len(y):,}")
truth = world.expected_difference("free-delivery-threshold", "orders_per_user")
print(f"true effect (simulator): {truth:+.3f} orders per user")
```

Output:

```text
history fit, share of the window-B orders explained (in sample): 50.0%
correlation of the CUPAC covariate with pre-test orders: 0.999
CUPED, share of variance removed: 39.4%
CUPED, users saved for the same precision: 19,703 of 50,000
CUPAC, share of variance removed: 39.4%
CUPAC, users saved for the same precision: 19,711 of 50,000
CUPAC-adjusted difference: +0.021 orders per user, interval [0.005, 0.037], n = 50,000
true effect (simulator): +0.024 orders per user
```

The fitted predictor explains 50.0% of the variation in the orders of the 28 days before the test, in sample. That figure describes the fit, and it says little about the test.

The test's measure is how much variance the covariate removes from the difference. [CUPED](#adjust-with-cuped) removes 39.4% and CUPAC removes 39.4%. In users, the saving is 19,703 of 50,000 for CUPED and 19,711 of 50,000 for CUPAC.

The CUPAC-adjusted difference is +0.021 orders per user, interval [0.005, 0.037], n = 50,000, against a simulator effect of +0.024 orders per user.

On this data the two covariates remove the same share to the printed digit, and CUPAC does not beat CUPED. The prediction is almost the pre-test orders themselves, with a correlation of 0.999, so the predictor's other features have little to add. This section compares the two on the test to show the method. That comparison is not how to choose one. This chapter does not claim that CUPAC is better, and it quotes no other team's CUPAC result.

**Working rule:** Choose between the pre-test value and a predictor before the test, on history alone. For example, compare the variance each removes from the difference on an A/A split of past days. Name the chosen covariate in the plan. We recommend the plain pre-test value unless the predictor removes a larger share there, because a single measured value is easier to check than a fitted one.

## Stratify by city {#stratify-by-city}

City is another measure fixed before the test, and it can be used without a regression. Post-stratification is an analysis step that splits an experiment's users into groups by a trait the change can't affect, such as country, compares treatment and control within each group, then averages the differences, weighted by group size. It makes the estimate more precise when outcomes differ between the groups. Here the groups are the cities, and each one's weight is its share of the test's users. Stratified randomisation does the splitting at assignment, which this book's hash rule doesn't.

A city is a fixed attribute of the user, and the change cannot move it, so it meets [the same condition as the covariate in the first section](#a-covariate-measured-before-the-test). Each group must hold users in both arms. A group with users in one arm only has no difference to average.

Example `post-stratify-by-city` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.2:

```python
"""Post-stratify the test by city: compare treatment and control inside each city, then average the city differences.

A city is fixed before the test, so the change cannot move it. Stratifying removes only the spread between the cities'
average orders. The share of variance it removes is the point, and CUPED's share on the same users is the comparison.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

from lib import stats, variance, world

run = world.run_experiment("free-delivery-threshold")
test = run.days >= 0
arm = (run.labels == "treatment").astype(int)  # 0 for control, 1 for treatment
y = run.observed.orders[:, test].sum(axis=1).astype(float)  # orders over the 14 test days
city = run.population.users.city  # fixed before the test, so the change cannot move it

raw = stats.difference(y[arm == 0], y[arm == 1])  # no stratum: the plain difference
strat = variance.stratified_difference(y, arm, city)
removed = 1 - strat.se ** 2 / raw.se ** 2  # the share of the raw variance that city takes out
print(f"unadjusted, diff: {raw.diff:+.3f} orders per user, interval [{raw.low:.3f}, {raw.high:.3f}], n = {len(y):,}")
print(f"post-stratified by city, diff: {strat.diff:+.3f} orders per user, "
      f"interval [{strat.low:.3f}, {strat.high:.3f}], n = {len(y):,}")
print(f"share of variance removed by city: {removed:.1%}")
truth = world.expected_difference("free-delivery-threshold", "orders_per_user")
print(f"true effect (simulator): {truth:+.3f} orders per user")
```

Output:

```text
unadjusted, diff: +0.008 orders per user, interval [-0.013, 0.028], n = 50,000
post-stratified by city, diff: +0.008 orders per user, interval [-0.013, 0.029], n = 50,000
share of variance removed by city: 0.1%
true effect (simulator): +0.024 orders per user
```

Post-stratified by city, the difference is +0.008 orders per user, interval [-0.013, 0.029], n = 50,000, against an unadjusted +0.008 orders per user, interval [-0.013, 0.028], n = 50,000. City removes 0.1% of the variance. CUPED removes 39.4% of it on the same users, so the city measure is far weaker. The example prints each estimate with its interval and n.

Stratifying removes only the spread between the cities' average orders, because `stratified_difference` adds only the within-city variances. It helps only as much as the cities differ in those averages.

**Working rule:** Choose the strata before the test, from measures the change cannot move, and check that every stratum holds users in both arms. Report the stratified estimate with its interval and n, beside the unadjusted one. When a measure's groups differ little in their average outcome on history, a pre-test covariate will do more.

## What must never be a covariate {#what-must-never-be-a-covariate}

A measurement taken during the test must never be a covariate in this adjustment, however well it predicts the outcome. The change can move it, and the [CUPED adjustment](#adjust-with-cuped) then removes part of the effect it was meant to measure. The covariate's job is to describe the users before the change, and a measure taken during the change describes the change too.

Take a measure the change does move: the orders each user places on test days 0 to 2, which this section calls the first-three-days covariate. Those days are part of the 14-day outcome window, days 0 to 13, so the covariate is a slice of the outcome itself. The adjustment compares treatment and control users who had the same number of those orders. If treatment raised those orders, the comparison holds back part of the difference that the treatment made. No primary source is cited here for the general rule.

Example `post-assignment-covariate` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.2:

```python
"""A covariate measured after assignment absorbs part of the effect it was meant to help with.

The first-three-days covariate is each user's orders on test days 0 to 2. Those days are part of the 14-day outcome, and
the treatment moves them, so adjusting for them removes part of the effect itself. The shift line is the point: it is
the change in the estimate from adding the covariate to the pre-test one.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

import numpy as np

from lib import stats, variance, world

run = world.run_experiment("free-delivery-threshold")
test, pre = run.days >= 0, run.days < 0
first_three = (run.days >= 0) & (run.days < 3)  # test days 0 to 2, measured after assignment
arm = (run.labels == "treatment").astype(int)  # 0 for control, 1 for treatment
y = run.observed.orders[:, test].sum(axis=1).astype(float)  # orders over the 14 test days
early = run.observed.orders[:, first_three].sum(axis=1).astype(float)  # the first-three-days covariate
history = run.observed.orders[:, pre].sum(axis=1).astype(float)  # the pre-test covariate: no arm can move it

covariate = stats.difference(early[arm == 0], early[arm == 1])
print(f"first-three-days orders, treatment minus control: {covariate.diff:+.3f} orders per user, "
      f"interval [{covariate.low:.3f}, {covariate.high:.3f}], n = {len(y):,}")
unadjusted = stats.difference(y[arm == 0], y[arm == 1])  # no covariate: the plain difference
proper = variance.regression_adjust(y, arm, history)  # adjusted for pre-test orders
both = variance.regression_adjust(y, arm, np.column_stack([history, early]))  # adjusted for both covariates
for label, est in (("unadjusted", unadjusted), ("adjusted for pre-test orders", proper),
                   ("adjusted for pre-test and first-three-days orders", both)):
    print(f"{label}, diff: {est.diff:+.3f} orders per user, interval [{est.low:.3f}, {est.high:.3f}], n = {len(y):,}")
shift = both.diff - proper.diff
print(f"shift from adding the first-three-days covariate: {shift:+.3f} orders per user")
truth = world.expected_difference("free-delivery-threshold", "orders_per_user")
print(f"true effect (simulator): {truth:+.3f} orders per user")
# One run: this shows the direction of the bias, not its size.
assert shift < 0
```

Output:

```text
first-three-days orders, treatment minus control: +0.003 orders per user, interval [-0.004, 0.010], n = 50,000
unadjusted, diff: +0.008 orders per user, interval [-0.013, 0.028], n = 50,000
adjusted for pre-test orders, diff: +0.020 orders per user, interval [0.004, 0.036], n = 50,000
adjusted for pre-test and first-three-days orders, diff: +0.013 orders per user, interval [-0.001, 0.026], n = 50,000
shift from adding the first-three-days covariate: -0.008 orders per user
true effect (simulator): +0.024 orders per user
```

Treatment moves the first-three-days covariate by +0.003 orders per user, interval [-0.004, 0.010], n = 50,000. Adjusting for pre-test orders alone gives +0.020 orders per user, interval [0.004, 0.036], n = 50,000, close to the simulator's effect of +0.024 orders per user.

Adding the first-three-days covariate as well moves the estimate to +0.013 orders per user, interval [-0.001, 0.026], n = 50,000, a shift of -0.008 orders per user, measured from the unrounded estimates. The unadjusted difference, for comparison, is +0.008 orders per user, interval [-0.013, 0.028], n = 50,000. One run shows the direction of the bias, not its size.

An assertion fails if adding the first-three-days covariate does not lower the estimate.

## Compute the estimate from warehouse sums {#the-warehouse-version}

Test data usually lives in a warehouse as one row per user per day, and the analyst would rather not pull every row into Python to compute a difference. The [CUPED estimate](#adjust-with-cuped) needs less than the rows. For each arm it needs the count of users, the sums of the outcome and the covariate, the sums of their squares, and the sum of their product. These per-arm sums are all that the estimate and its interval need, so they are all that has to leave the warehouse.

At the pinned version, DuckDB (2.0.1) returns a sum of squared integers as a 128-bit integer, so those sums come back exact and do not round. The query keeps the sums as whole numbers, and the code computes the pooled θ from the cross-products.

Example `cuped-in-sql` (Python 3.13.16 · duckdb 2.0.1 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.2:

```python
"""The CUPED estimate computed from per-arm sums in DuckDB SQL, beside the same estimate computed in Python.

The warehouse returns each arm's count, sums of the outcome and covariate, and their squares and cross-product; those
sums are enough to rebuild the adjusted difference and its interval exactly. The two estimates agree to the digits.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

import duckdb
import pandas as pd

from lib import stats, variance, warehouse, world

run = world.run_experiment("free-delivery-threshold")
test, pre = run.days >= 0, run.days < 0
arm = (run.labels == "treatment").astype(int)  # 0 for control, 1 for treatment
y = run.observed.orders[:, test].sum(axis=1).astype("int64")  # integer orders over the 14 test days
x = run.observed.orders[:, pre].sum(axis=1).astype("int64")  # integer orders in the 28 days before the test
table = pd.DataFrame({"arm": run.labels, "y": y, "x": x})

con = duckdb.connect()  # an in-memory DuckDB database; nothing is written to disk
sums = warehouse.arm_sums(con, table)
sql = warehouse.estimate_from_sums(sums)
print(f"treatment sum of orders in the test, exact: {int(sums.loc['treatment', 'sum_y']):,}")
print(f"SQL CUPED difference: {sql.diff:+.3f} orders per user, interval [{sql.low:.3f}, {sql.high:.3f}], "
      f"n = {sql.n_a + sql.n_b:,}")

# The same estimate from the user-level values in Python, with the within-arm theta.
theta = variance.cuped_theta(y, x, arm=arm)
adjusted = variance.cuped_adjust(y, x, theta)
python = stats.difference(adjusted[arm == 0], adjusted[arm == 1])
print(f"Python CUPED difference: {python.diff:+.3f} orders per user, interval [{python.low:.3f}, {python.high:.3f}], "
      f"n = {python.n_a + python.n_b:,}")
assert abs(sql.diff - python.diff) < 1e-9 and abs(sql.se - python.se) < 1e-9  # sums give the same numbers
```

Output:

```text
treatment sum of orders in the test, exact: 15,383
SQL CUPED difference: +0.020 orders per user, interval [0.004, 0.036], n = 50,000
Python CUPED difference: +0.020 orders per user, interval [0.004, 0.036], n = 50,000
```

The treatment arm's sum of orders in the test is 15,383, an exact integer. The estimate from the warehouse sums is +0.020 orders per user, interval [0.004, 0.036], n = 50,000, and the estimate from the user-level values in Python is +0.020 orders per user, interval [0.004, 0.036], n = 50,000. An assertion holds the two to within a billionth, so they are one estimate computed two ways.

tea-tasting can also compute these sums inside a warehouse through Ibis, a library that writes the warehouse's SQL for you; this book does not run that path.

**Working rule:** Compute the per-arm sums in the warehouse and the adjusted estimate in code, and check the two against one row-level run, as this example does. Then only the sums need to leave the warehouse.

## When a covariate goes wrong {#when-a-covariate-goes-wrong}

Every way a covariate goes wrong in production comes from when it was chosen or measured, not from the formula.

The first way is a covariate chosen after the test. A team looks at several measures after the readout, keeps the one that moves the interval most, and reports that one. That is a choice made after seeing a result, and the plan should name the covariate before the test starts, as it names the metric.

The second is a covariate measured during the test, which [the section on post-assignment covariates](#what-must-never-be-a-covariate) shows biases the estimate. The third is a history window that reaches the test. A query with the wrong end date can make a window include day 0, and then the covariate is a measure that the change may have moved. The window's last day must be the day before the first day of the test.

The fourth is a predictor fitted on the test's own outcomes. Such a predictor is not a measurement taken before the test, and the condition in [a covariate measured before the test](#a-covariate-measured-before-the-test) no longer holds.

**Working rule:** Have the analysis build the covariate from the window written in the plan, and stop with an error when that window's last day is not the day before the test's first day.

## Decisions on variance reduction {#decisions-on-variance-reduction}

[Chapter 10's readout](#the-readout) checks the free-delivery test's covariate balance and applies this adjustment as a regression on the covariates that the test's plan names, so the choices in this list carry into it. The decisions this chapter made are these:

- Use a covariate measured before the first day of assignment, and write its window into the plan.
- Keep the unadjusted estimate on the page next to every adjusted one, each with its interval and n.
- Fit the adjustment as a regression when the team already runs one, with robust standard errors, and add interactions when the no-loss result matters.
- Choose between the pre-test value and a predictor on history, before the test, and name the choice in the plan.
- Compute the per-arm sums in the warehouse and the estimate in code, and check the two against a row-level run.
- Name the strata before the test, from measures the change cannot move.

History that the change could not touch buys precision at no cost to the estimate's meaning, and the same arithmetic turns into bias as soon as the covariate is measured after the change begins.
