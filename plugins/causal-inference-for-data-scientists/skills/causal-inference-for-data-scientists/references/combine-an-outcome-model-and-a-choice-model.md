---
title: "Causal Inference for Data Scientists"
chapter: "Combine an outcome model and a choice model"
chapter_id: combine-an-outcome-model-and-a-choice-model
book: causal-inference-for-data-scientists
edition: 2027.01.1
verified: 2027-01-01
edition_code: A1BQ-CVHM
canonical: https://rollingedition.com/causal-inference-for-data-scientists/combine-an-outcome-model-and-a-choice-model
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Combine an outcome model and a choice model,” chapter 4 of Causal Inference for Data Scientists, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/causal-inference-for-data-scientists/combine-an-outcome-model-and-a-choice-model. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Combine an outcome model and a choice model

By the end of this chapter you can predict each user's orders with and without the pass, turn those predictions into an average treatment effect on the treated (ATT) and an average treatment effect (ATE), and cross-fit the machine-learning nuisance models so that no user's prediction comes from a model that saw that user. [Chapter 1](#one-adjustment-for-history) ended on a straight-line model of orders, and chapter 3 weighted users by the choice model's [propensity score](#the-choice-model-by-hand). Each of those rests on one model, and the book has already seen a single model land far from the truth ([matching](#matching-for-the-att)). This chapter combines the two models, so that one wrong model does not have to be fatal, and then tests the combination against a randomised benchmark.

## g-computation by hand {#g-computation-by-hand}

**g-computation** is a way to estimate a treatment's average effect while allowing for measured confounders. A model of the outcome, given the treatment and those confounders, predicts each person's outcome with and without the treatment, and the differences are averaged. The average is taken over the people that the question is about. Here the outcome model is a regression fitted separately to the buyers and to the other users, so each arm has its own line of orders against the covariates. Every user is then predicted twice: once on the buyers' line, which gives the outcome with the pass, and once on the others' line, which gives the outcome without it. The mean of the difference over the buyers is the ATT. The mean over all users is the ATE.

This is the regression of [chapter 1](#one-adjustment-for-history) with one change. Chapter 1 fitted one line with a shared slope for the pass, so the pass's effect was the same for every user. Two lines let the pass's effect differ between users, through the covariates. Each line is still straight in the covariates, so the straight-line assumption is loosened, not removed. [Cross-fitting](#why-fitting-and-estimating-on-the-same-users-biases) and [double machine learning](#double-machine-learning) are the sections that let the outcome model bend.

The estimates rest on the assumptions that [chapter 2](#the-assumptions-behind-an-estimate) sets out, exchangeability given covariates and positivity, and on the linear form of each arm's model, which the data cannot check. The simulator meets the first two: its graph is the one chapter 2 drew, and every user has some chance of buying. The linear form is false in this simulator: orders bend multiplicatively, so each arm's straight line is only an approximation, which is the gap that the [cross-fitted learners](#why-fitting-and-estimating-on-the-same-users-biases) close.

The script fits both lines and prints the two estimates, their bootstrap intervals and the simulator's truths.

Example `g-computation` (Python 3.13.16 · dowhy 0.14 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Predict each user's orders with the pass and without it, then average the predicted differences: g-computation.
The point the prose draws from it: the same two fitted outcome models give an ATT (over buyers) and an ATE (over all
users), and they differ, because the effect varies across users. The interval refits both models in every bootstrap
draw, which is cheap for OLS; the cross-fitted examples never refit."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, world
from lib.choice import fitted_pass_choice
from lib.doubly_robust import g_computation_ate, g_computation_att, linear_arm_predictions

pc = fitted_pass_choice()
scenario, t, y, X = pc.scenario, pc.treated, pc.outcome, pc.X   # X: intercept, pre-period orders, basket, zones...
n = len(y)

# the two outcome models: an OLS on the buyers and an OLS on the others, each predicting for every user
mu1, mu0 = linear_arm_predictions(X, y, t)
att = g_computation_att(mu1, mu0, t)     # the mean predicted difference over the buyers
ate = g_computation_ate(mu1, mu0)        # the mean predicted difference over all users

report.show("buyers (n)", report.count(int(t.sum())))
report.show("users (n)", report.count(n))
report.show("ATT, g-computation, orders per user", report.fixed(att, 2))
report.show("ATE, g-computation, orders per user", report.fixed(ate, 2))
report.show("true effect (simulator), ATT over the buyers, orders per user", report.fixed(scenario.truth["ATT"], 3))
report.show("true effect (simulator), ATE over all users, orders per user", report.fixed(scenario.truth["ATE"], 3))

# the interval: a percentile bootstrap over users (B = 500). Each draw refits both OLS models on the resample, and both
# estimates come from the same draw; the stream is this example's own
rng = world.stream("analysis/g-computation/bootstrap")
draws = np.empty((500, 2))
for b in range(500):
    idx = rng.integers(0, n, size=n)     # n users, drawn with replacement
    m1, m0 = linear_arm_predictions(X[idx], y[idx], t[idx])
    draws[b] = g_computation_att(m1, m0, t[idx]), g_computation_ate(m1, m0)
(att_lo, ate_lo), (att_hi, ate_hi) = np.quantile(draws, [0.025, 0.975], axis=0)
report.show("ATT, g-computation, interval", f"{report.fixed(att, 2)} {report.interval(att_lo, att_hi, 2)}")
report.show("ATE, g-computation, interval", f"{report.fixed(ate, 2)} {report.interval(ate_lo, ate_hi, 2)}")
report.show("interval method", "95% percentile bootstrap over users, B = 500; both outcome models refitted in each draw")
report.show("difference of unrounded estimates, ATE minus ATT, orders per user", report.fixed(ate - att, 3))
```

Output:

```text
buyers (n): 5,467
users (n): 20,000
ATT, g-computation, orders per user: 0.21
ATE, g-computation, orders per user: 0.23
true effect (simulator), ATT over the buyers, orders per user: 0.245
true effect (simulator), ATE over all users, orders per user: 0.237
ATT, g-computation, interval: 0.21 [0.12, 0.29]
ATE, g-computation, interval: 0.23 [0.14, 0.32]
interval method: 95% percentile bootstrap over users, B = 500; both outcome models refitted in each draw
difference of unrounded estimates, ATE minus ATT, orders per user: 0.025
```

On 20,000 users, 5,467 bought the pass. The ATT over the buyers is 0.21 [0.12, 0.29] orders per user, with a 95% percentile bootstrap interval over users. The true effect (simulator) over the buyers is 0.245 orders per user, and the interval contains it.

The ATE over all users is 0.23 [0.14, 0.32] orders per user, and the true effect (simulator) over all users is 0.237, which the interval also contains.

Every number in this section comes from one simulated sample, so each interval is for that sample. Two things in the output need care. The ATT and the ATE are different estimands over different groups, so the printed difference of 0.025 orders per user does not measure how much the effect varies across users. The estimated gap also points the other way from the truths: the true ATT is slightly above the true ATE, but the estimated ATE is above the estimated ATT. Both gaps are small against the intervals, so the direction of the gap is not settled here.

The interval is a percentile bootstrap that refits both arm models in each draw. That refit is cheap for an ordinary regression. It is not cheap for the machine-learning models that the later sections need, which is why those sections resample instead.

## Doubly robust estimation by hand {#doubly-robust-by-hand}

g-computation needs the outcome model to be right. The other route needs the choice model to be right: [chapter 3](#weights-for-the-ate) weighted each user by the inverse of the probability of the arm that the user was in, and inverse probability weighting (IPW) estimates the ATE from those weights alone. A **nuisance model** is a model that has to be fitted to get an estimate but isn't what the analysis is after, such as a model of who gets a treatment when the question is what the treatment does. The outcome model and the choice model are both nuisance models here. An estimator that uses both can draw on each.

**Augmented inverse probability weighting** (AIPW) is an estimator of a treatment's average effect that combines a model of the outcome with a model of who gets treated. It takes the effect that the outcome model predicts and corrects it with that model's errors, weighted by the inverse of the treatment probabilities, so that one of the two models can be wrong if the other is right. For one user, take the outcome model's predicted orders with the pass minus its predicted orders without it, then add the user's residual from the outcome model of the user's own arm, divided by the probability of the arm that the user was in, with the sign that matches that arm. The mean over all users estimates the ATE.

The protection that the second model gives has a name. A **doubly robust estimator** combines two models to estimate a treatment's effect: one of the outcome and one of who gets treated. Given the usual causal assumptions, it converges on the right answer as the data grow if either model is correct, so one wrong model isn't fatal. The causal assumptions are the identifying ones, and the propensity must also stay away from 0 and 1 ([positivity](#the-assumptions-behind-an-estimate) and [overlap](#overlap-and-trimming)). [Imbens and Xu (2025)](https://doi.org/10.1257/jep.20251440) state that the AIPW estimator is consistent, the statistical name for converging in this way, if either the propensity score model or the outcome model is correctly specified, and that when both are right it reaches the semiparametric efficiency bound, citing Bang and Robins (2005) for that claim. Doubly robust does not mean robust to anything. If both nuisance models are wrong, AIPW is biased like the others.

The run puts regression, IPW and AIPW on the same data, first with both models including pre-period orders, and then with each model leaving them out in turn. Pre-period orders are the confounder the book has been adjusting for since [chapter 1](#one-adjustment-for-history): they drive both who buys the pass and how many orders a user places. Leaving them out of one model is the planted omission. Neither model is exactly right in this world, since the outcome is a straight line where orders bend multiplicatively, and the choice logit has no term for the corner of new users with the fewest orders. So the run shows AIPW absorbing one planted omission, not the textbook case of one exactly right model.

Example `aipw-one-model-wrong` (Python 3.13.16 · dowhy 0.14 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Regression, IPW and AIPW for the ATE, with the outcome model, then the choice model, leaving out pre-period orders (the
planted confounder: heavier past orderers buy the pass and order more anyway). The point the prose draws from it: AIPW stays
near the true ATE when only one model leaves pre-period orders out, while each single-model estimator misses when its own model does."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

from lib import report
from lib.choice import fitted_pass_choice
from lib.doubly_robust import plot_three_estimators, three_ate_estimates

pc = fitted_pass_choice()
scenario, t, y, X, names = pc.scenario, pc.treated, pc.outcome, pc.X, pc.names
keep = [i for i, name in enumerate(names) if name != "pre_orders"]   # every column except pre-period orders
X_no_pre = X[:, keep]           # the planted omission: pre-period orders are left out of one model at a time
truth = scenario.truth["ATE"]

cases = [
    ("both models include pre-period orders", X, X),
    ("outcome model leaves out pre-period orders", X_no_pre, X),
    ("choice model leaves out pre-period orders", X, X_no_pre),
]
results = {}
for label, X_out, X_choice in cases:
    results[label] = three_ate_estimates(y, t, X_out, X_choice)
    for name, value in zip(["regression", "IPW", "AIPW"], results[label]):
        report.show(f"ATE, {name}, {label}, orders per user", report.fixed(value, 2))
report.show("true effect (simulator), ATE over all users, orders per user", report.fixed(truth, 3))
report.show("buyers (n)", report.count(int(t.sum())))
SHORT_TITLES = {"outcome model leaves out pre-period orders": "outcome model omits pre-period orders",
                    "choice model leaves out pre-period orders": "choice model omits pre-period orders"}   # fit the panels
plot_three_estimators([(SHORT_TITLES[label], results[label]) for label, _, _ in cases[1:]], truth,
                      ["regression", "IPW", "AIPW"], "one-model-wrong")
```

Output:

```text
ATE, regression, both models include pre-period orders, orders per user: 0.23
ATE, IPW, both models include pre-period orders, orders per user: 0.26
ATE, AIPW, both models include pre-period orders, orders per user: 0.24
ATE, regression, outcome model leaves out pre-period orders, orders per user: 0.63
ATE, IPW, outcome model leaves out pre-period orders, orders per user: 0.26
ATE, AIPW, outcome model leaves out pre-period orders, orders per user: 0.26
ATE, regression, choice model leaves out pre-period orders, orders per user: 0.23
ATE, IPW, choice model leaves out pre-period orders, orders per user: 0.66
ATE, AIPW, choice model leaves out pre-period orders, orders per user: 0.25
true effect (simulator), ATE over all users, orders per user: 0.237
buyers (n): 5,467
figure: figures/one-model-wrong.svg
```

With both models including pre-period orders, the three estimates of the ATE are 0.23 orders per user for regression, 0.26 for IPW and 0.24 for AIPW.

The true effect (simulator) over all users is 0.237 orders per user. The three agree to within a few hundredths, and the example prints no intervals.

With the outcome model leaving pre-period orders out, regression gives 0.63, far above the truth. IPW does not use the outcome model, so it is unaffected, and it gives 0.26. AIPW gives 0.26. The choice model still includes pre-period orders, and its correction removes most of the outcome model's error.

With the choice model leaving pre-period orders out, the pattern reverses. Regression, which does not use the choice model, gives 0.23. IPW gives 0.66, far above the truth. AIPW gives 0.25.

*Figure 4.1. Regression, IPW and AIPW for the ATE, one panel leaves pre-period orders out of the outcome model, the other out of the choice model.*

![Two panels, one for each omission. In each, the three estimators are rows, each with a dot at its estimate and a line from the dot to a dashed vertical line at the true effect. With the outcome model leaving pre-period orders out, the regression dot lies far from the line and the IPW and AIPW dots lie near it. With the choice model leaving them out, the IPW dot lies far from the line and the regression and AIPW dots lie near it.](https://rollingedition.ai/books/causal-inference-for-data-scientists/2027.01.1/figures/one-model-wrong.svg)

Figure 4.1 shows the chapter's one idea. Each single-model estimator misses when its own model leaves out the confounder, and AIPW stays close to the truth when either model does. The protection is an argument about consistency, and the numbers illustrate it without proving it.

## Why fitting and estimating on the same users gives a biased answer {#why-fitting-and-estimating-on-the-same-users-biases}

The nuisance models in [doubly robust estimation](#doubly-robust-by-hand) were linear, so the example could fit them on every user and predict for every user. A machine-learning nuisance model is more flexible, and that is where the trouble starts. A model fitted on some users predicts those same users better than it predicts new ones, because its fit includes some of each user's own outcome. The AIPW estimate averages over those predictions, so the in-sample advantage can reach the estimate. An outcome model that fits its own users closely leaves small residuals, so the AIPW correction shrinks toward the plug-in estimate.

**Cross-fitting** is a way to keep the overfitting of helper models out of a causal estimate: split the data into folds, fit the models on all folds but one, predict the one left out, and repeat for each fold. Each row's prediction then comes from models that never saw it. Here the rows are users and the helper models are the nuisance models, so no user's prediction draws on that user's own outcome, and the in-sample advantage is gone. [Cross-validation](https://rollingedition.com/concepts/model-evaluation/cross-validation) scores a model on held-out data; cross-fitting uses the held-out predictions as the inputs to the estimate. The book's cross-fitting examples share one set of folds, so the chapters that follow compare like with like.

The cross-fitting comparison fits the outcome models and the choice model twice, with a gradient-boosted tree learner: once on every user, and once cross-fitted. It then compares the two AIPW estimates.

Example `cross-fitting-matters` (Python 3.13.16 · dowhy 0.14 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""AIPW with machine-learning nuisances, fitted on the same users they score, then cross-fitted. The point the prose
draws from it: an in-sample nuisance predicts its own users better than users it never saw (the R-squared lines), and
here that advantage moves the AIPW estimate by only a few thousandths of an order. Both versions use the same learners,
the same covariates and the same propensity clipping."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np
from sklearn.metrics import r2_score

from lib import report
from lib.choice import fitted_pass_choice
from lib.doubly_robust import (book_folds, clip, cross_fit_predict, hgb_classifier, hgb_regressor, ml_design,
                               aipw_ate)

pc = fitted_pass_choice()
scenario, t, y = pc.scenario, pc.treated, pc.outcome
X = ml_design(pc.logs)                      # the covariates the learners read
treated_int = t.astype(int)                 # a 0/1 label for the classifier
n = len(y)

# in-sample nuisances: each learner is fitted on the users it then predicts, which is the bias this example shows
e_in = hgb_classifier().fit(X, treated_int).predict_proba(X)[:, 1]        # the propensity
g1_in = hgb_regressor().fit(X[t], y[t]).predict(X)                        # the outcome among buyers, at every user
g0_in = hgb_regressor().fit(X[~t], y[~t]).predict(X)                      # the outcome among the others, at every user

# cross-fitted nuisances: the same learners, each user predicted by a model that never saw that user (the book's folds)
folds = book_folds(n)
e_cf = cross_fit_predict(X, treated_int, folds, hgb_classifier, proba=True)
g1_cf = cross_fit_predict(X, y, folds, hgb_regressor, rows=t)
g0_cf = cross_fit_predict(X, y, folds, hgb_regressor, rows=~t)

ate_in = aipw_ate(y, t, clip(e_in), g1_in, g0_in)
ate_cf = aipw_ate(y, t, clip(e_cf), g1_cf, g0_cf)

report.show("users (n)", report.count(n))
report.show("ATE, AIPW, nuisances fitted on the users they score, orders per user", report.fixed(ate_in, 2))
report.show("ATE, AIPW, cross-fitted (5 folds), orders per user", report.fixed(ate_cf, 2))
report.show("difference, orders per user (3 decimals)", report.fixed(ate_in - ate_cf, 3))
report.show("true effect (simulator), ATE over all users, orders per user", report.fixed(scenario.truth["ATE"], 3))

# the mechanism: the outcome model among the others, scored on those same users in-sample and out of fold
r2_in = r2_score(y[~t], g0_in[~t])
r2_cf = r2_score(y[~t], g0_cf[~t])
report.show("outcome model among the others, R-squared on its own users, fitted in-sample", report.fixed(r2_in, 3))
report.show("outcome model among the others, R-squared on those users, cross-fitted", report.fixed(r2_cf, 3))
assert r2_in > r2_cf, "the in-sample fit should score its own users higher than held-out users"
report.show("in-sample fit beats the cross-fitted fit on its own users", "yes")
report.show("propensity clipped to [0.01, 0.99]", "applied to both versions")
```

Output:

```text
users (n): 20,000
ATE, AIPW, nuisances fitted on the users they score, orders per user: 0.22
ATE, AIPW, cross-fitted (5 folds), orders per user: 0.19
difference, orders per user (3 decimals): 0.030
true effect (simulator), ATE over all users, orders per user: 0.237
outcome model among the others, R-squared on its own users, fitted in-sample: 0.751
outcome model among the others, R-squared on those users, cross-fitted: 0.629
in-sample fit beats the cross-fitted fit on its own users: yes
propensity clipped to [0.01, 0.99]: applied to both versions
```

Cross-fitting moved the AIPW estimate from 0.22 to 0.19 orders per user, further from the true 0.237, and the R-squared shows why it is still the right default.

The outcome model's R-squared on its own users is 0.751 in-sample and 0.629 cross-fitted, and the in-sample fit beats the cross-fitted fit on its own users.

That is the result to read. Cross-fitting takes out the in-sample advantage on the predictions. It does not guarantee that the estimate moves toward the truth. Here it moved the estimate by 0.030 orders per user, away from the truth. The R-squared gap is the evidence the example can give: the in-sample model fits its own users more closely than it fits new ones. Whether that gap moves a particular estimate depends on the data, which is why the chapter prints both. The move is under one standard error: the cross-fitted interval in [double machine learning](#double-machine-learning) puts the standard error at about 0.07.

The learner is `HistGradientBoostingRegressor` and `HistGradientBoostingClassifier` in scikit-learn, with a fixed random seed and early stopping off, so every run fits the same trees. The code reads platform and zone as categories, not as numbers. A tree that reads zone as a number splits the zones in the order of their codes, an order with no meaning, and reading zone as a category removes that dependence. It is still a choice. A different encoding gives different trees and different estimates, and the outputs here do not show by how much.

## Double machine learning {#double-machine-learning}

**Double machine learning** (DML) is a method for estimating a treatment's effect when machine-learning models do the adjusting for covariates. The models predict the treatment and the outcome for data they weren't trained on, and both predictions go into the estimate, so that a small error in either does little harm. Two parts make that work. The first is [cross-fitting](#why-fitting-and-estimating-on-the-same-users-biases), which supplies the predictions. The second is the formula that the predictions go into.

In double machine learning, an **orthogonal score** is an estimating formula built so that small errors in the supporting models, which predict treatment and outcome, barely change the effect estimate. That lets the supporting models be flexible ones without adding much bias. Stated exactly, the score's expected value does not move to first order when the nuisance predictions are slightly wrong. A small nuisance error therefore leaves only a product of errors, and the estimate stays close to the truth when both errors are small. DML's interval needs both nuisance models learned well enough that the product of their errors shrinks faster than one over the square root of n, and it needs overlap. [Chernozhukov and colleagues (2018)](https://doi.org/10.1111/ectj.12097) give the method and its theory, and call the cross-fitted combination double or debiased machine learning. This section uses two models from that paper.

The first holds the effect fixed. A **partially linear model**, in causal inference, describes an outcome as a constant times the treatment, plus an unknown function of the covariates, often fitted by machine learning, plus noise. It gives everyone the same effect; where effects differ, it estimates a weighted average of them. Here the constant is the coefficient θ, and the unknown function is g. The estimator predicts the outcome and the treatment from the covariates, cross-fitted, subtracts those predictions to get residuals, and regresses the outcome residual on the treatment residual. The coefficient weights each user's effect by the variance of the pass given the covariates, e(1 − e), where e is the propensity, so users whose chance of buying is near one half count most. It equals the ATE only when effects are constant or do not vary with that variance, so it is not the ATE in general. That is the point [chapter 1](#one-adjustment-for-history) made about the regression's pass coefficient.

The second lets the effect vary. An **interactive model**, or interactive regression model, in causal inference, predicts the outcome separately for treated and untreated units, so the treatment's effect can differ from unit to unit. The simpler partially linear model adds the same effect for everyone. The [AIPW estimator](#doubly-robust-by-hand) treats the outcome in the same way, arm by arm, and the interactive estimate is the AIPW estimate computed on cross-fitted nuisance predictions. It targets the ATE.

The hand computation covers both, on [the book's shared folds](#why-fitting-and-estimating-on-the-same-users-biases), with intervals from the per-user scores.

Example `dml-by-hand` (Python 3.13.16 · dowhy 0.14 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Double machine learning by hand: the partially linear coefficient and the interactive ATE, both from one set of
cross-fitted predictions on the book's folds. The point the prose draws from it: the partially linear coefficient is a
weighted average of effects, not the ATE; the intervals resample the per-user scores and hold the predictions fixed."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, world
from lib.bootstrap import bootstrap_interval
from lib.choice import fitted_pass_choice
from lib.doubly_robust import book_folds, clipped_users, cross_fit_predict, hgb_classifier, hgb_regressor, ml_design, ratio_bootstrap
from lib.dml import irm_ate, irm_scores, plr_residuals, plr_theta, variance_weighted_effect

pc = fitted_pass_choice()
scenario, t, y = pc.scenario, pc.treated, pc.outcome
D = t.astype(float)                          # the treatment as 0/1, for the regressions
X = ml_design(pc.logs)                       # the covariates the learners read
n = len(y)

# one cross-fit serves both estimators; every prediction comes from a fold it did not train on
folds = book_folds(n)
ly = cross_fit_predict(X, y, folds, hgb_regressor)                 # E[Y|X]
md = cross_fit_predict(X, D, folds, hgb_regressor)                 # E[D|X], as a regression on the 0/1 pass
e = cross_fit_predict(X, t.astype(int), folds, hgb_classifier, proba=True)   # the propensity P(pass | X)
g1 = cross_fit_predict(X, y, folds, hgb_regressor, rows=t)         # E[Y|X, pass = 1], at every user
g0 = cross_fit_predict(X, y, folds, hgb_regressor, rows=~t)        # E[Y|X, pass = 0], at every user

# the partially linear coefficient: the slope of the residualised outcome on the residualised pass
yt, dt = plr_residuals(y, D, ly, md)
theta = plr_theta(yt, dt)
lo_plr, hi_plr = bootstrap_interval(lambda idx: plr_theta(yt, dt, idx), n, world.stream("analysis/dml-by-hand/bootstrap-plr"), B=500)

# the interactive estimate: the AIPW mean of the per-user scores, on the same cross-fitted predictions
ate = irm_ate(y, D, g0, g1, e)
lo_irm, hi_irm = ratio_bootstrap(irm_scores(y, D, g0, g1, e), np.ones(n), world.stream("analysis/dml-by-hand/bootstrap-irm"), B=500)

report.show("users (n)", report.count(n))
report.show("partially linear coefficient (a weighted average of effects, not the ATE), orders per user",
            f"{report.fixed(theta, 2)} {report.interval(lo_plr, hi_plr, 2)}")
report.show("interactive estimate of the ATE, cross-fitted, orders per user",
            f"{report.fixed(ate, 2)} {report.interval(lo_irm, hi_irm, 2)}")
report.show("interactive estimate of the ATE, propensity not clipped, orders per user", report.fixed(irm_ate(y, D, g0, g1, e, trim=False), 2))
report.show("users with propensity clipped (n)", report.count(clipped_users(e)))
report.show("true effect (simulator), ATE over all users, orders per user", report.fixed(scenario.truth["ATE"], 3))
report.show("true effect (simulator), ATT over the buyers, orders per user", report.fixed(scenario.truth["ATT"], 3))
report.show("true effect (simulator), variance-weighted average of effects, orders per user",
            report.fixed(variance_weighted_effect(scenario.planted), 3))
report.show("interactive interval contains the true ATE (simulator)", "yes" if lo_irm <= scenario.truth["ATE"] <= hi_irm else "no")
report.show("interval method", "95% percentile bootstrap over users, B = 500; cross-fitted per-user scores resampled, "
            "nuisances not refitted")
report.show("folds", "5, the book's shared folds; propensity clipped to [0.01, 0.99]")
```

Output:

```text
users (n): 20,000
partially linear coefficient (a weighted average of effects, not the ATE), orders per user: 0.20 [0.12, 0.28]
interactive estimate of the ATE, cross-fitted, orders per user: 0.19 [0.06, 0.32]
interactive estimate of the ATE, propensity not clipped, orders per user: 0.16
users with propensity clipped (n): 247
true effect (simulator), ATE over all users, orders per user: 0.237
true effect (simulator), ATT over the buyers, orders per user: 0.245
true effect (simulator), variance-weighted average of effects, orders per user: 0.244
interactive interval contains the true ATE (simulator): yes
interval method: 95% percentile bootstrap over users, B = 500; cross-fitted per-user scores resampled, nuisances not refitted
folds: 5, the book's shared folds; propensity clipped to [0.01, 0.99]
```

By hand, with a bootstrap interval, the partially linear coefficient is 0.20 [0.12, 0.28] orders per user, a weighted average of effects and not an ATE. Weighted the same way, the simulator's truth is 0.244 orders per user, so the coefficient has its own truth.

The interactive estimate of the ATE is 0.19 [0.06, 0.32] orders per user. The true effect (simulator) is 0.237 orders per user for the ATE and 0.245 orders per user for the ATT, and the interactive interval contains the true ATE. It is the wider of the two intervals, and the interactive score divides by the propensity: the clipped users sit in [chapter 3's overlap corner](#overlap-and-trimming), and the partially linear coefficient gives them almost no weight, which is the usual reason the interactive interval is the wider.

The interval is a [percentile bootstrap](#intervals-by-bootstrap) that resamples each user's cross-fitted scores and holds the nuisance predictions fixed. It does not refit the learners in each draw, which would take far longer. With an orthogonal score and cross-fitting, the variance of the per-user scores is the estimator's first-order variance, which is why the bootstrap matches DoubleML's analytic interval. It leaves out the one random fold split and the finite-sample error in the nuisance models, so it is an approximation.

Two libraries fit the same partially linear model. EconML's `LinearDML` and DoubleML's `DoubleMLPLR` are run on the book's folds and learners, and the example checks that they match each other.

Example `dml-libraries-agree` (Python 3.13.16 · doubleml 0.11.5 · dowhy 0.14 · econml 0.17.1 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""The partially linear estimator from two libraries, on the book's folds and learners: EconML's LinearDML and
DoubleML's DoubleMLPLR. The point the prose draws from it: with the same folds and the same nuisance learners, the
libraries reproduce the same partially linear coefficient. DoubleMLIRM is in interactive-ate-from-doubleml. The
intervals printed here are the libraries' own analytic ones, not the book's bootstrap."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import doubleml as dml
import numpy as np
import pandas as pd
from econml.dml import LinearDML

from lib import report
from lib.choice import fitted_pass_choice
from lib.doubly_robust import book_folds, hgb_regressor, ml_design

pc = fitted_pass_choice()
scenario, t, y = pc.scenario, pc.treated, pc.outcome
D = t.astype(float)
X = ml_design(pc.logs)
n = len(y)
folds = book_folds(n)                        # the same five (train, test) pairs dml-by-hand cross-fits over

# EconML: the partially linear model with the book's folds through cv= (a list of index pairs); no n_jobs argument
# exists for LinearDML, so its cross-fitting runs at the example's two threads
ldml = LinearDML(model_y=hgb_regressor(), model_t=hgb_regressor(), discrete_treatment=False, cv=folds,
                 random_state=lib.SEED)
ldml.fit(y, D, X=None, W=X)                  # a constant effect: no effect modifiers in X
econml_theta = float(ldml.const_marginal_ate())
econml_lo, econml_hi = ldml.const_marginal_ate_interval(alpha=0.05)
econml_lo, econml_hi = float(np.ravel(econml_lo)[0]), float(np.ravel(econml_hi)[0])

# DoubleML: the same data in its container; the folds are passed in, so draw_sample_splitting is off (T-1)
columns = [f"x{i}" for i in range(X.shape[1])]
frame = pd.DataFrame(np.column_stack([y, D, X]), columns=["orders", "pass"] + columns)
data = dml.DoubleMLData(frame, "orders", "pass", columns)

plr = dml.DoubleMLPLR(data, ml_l=hgb_regressor(), ml_m=hgb_regressor(), n_folds=5, draw_sample_splitting=False)
plr.set_sample_splitting(folds)
plr.fit(n_jobs_cv=1)                         # one cross-fitting job at a time, as the thread limit asks
plr_theta = float(plr.coef[0])
plr_lo, plr_hi = plr.confint(level=0.95).to_numpy()[0]

report.show("users (n)", report.count(n))
report.show("partially linear coefficient, LinearDML (EconML), orders per user",
            f"{report.fixed(econml_theta, 2)} {report.interval(econml_lo, econml_hi, 2)}")
report.show("partially linear coefficient, DoubleMLPLR (DoubleML), orders per user",
            f"{report.fixed(plr_theta, 2)} {report.interval(plr_lo, plr_hi, 2)}")
report.show("difference, LinearDML minus DoubleMLPLR (6 decimals)", f"{econml_theta - plr_theta:.6f}")
report.show("true effect (simulator), ATE over all users, orders per user", report.fixed(scenario.truth["ATE"], 3))
report.show("interval method", "analytic intervals from each library's own standard errors (95%); "
            "the book's bootstrap is in dml-by-hand")
report.show("folds and learners", "the book's five folds; HistGradientBoosting, random_state fixed, early stopping off")
assert abs(econml_theta - plr_theta) < 1e-6, "LinearDML and DoubleMLPLR should agree on the same folds and learners"
```

Output:

```text
users (n): 20,000
partially linear coefficient, LinearDML (EconML), orders per user: 0.20 [0.12, 0.29]
partially linear coefficient, DoubleMLPLR (DoubleML), orders per user: 0.20 [0.12, 0.29]
difference, LinearDML minus DoubleMLPLR (6 decimals): 0.000000
true effect (simulator), ATE over all users, orders per user: 0.237
interval method: analytic intervals from each library's own standard errors (95%); the book's bootstrap is in dml-by-hand
folds and learners: the book's five folds; HistGradientBoosting, random_state fixed, early stopping off
```

`LinearDML` gives 0.20 [0.12, 0.29] orders per user, and `DoubleMLPLR` gives 0.20 [0.12, 0.29], with analytic intervals from each library's own standard error, so its upper end can differ a little from the bootstrap interval by hand. The code asserts that the two coefficients agree to within a millionth. That checks the code, since the models, folds and learners are the same. It says nothing about whether the model is right.

The interactive model is run in its own example, with DoubleML's `DoubleMLIRM`.

Example `interactive-ate-from-doubleml` (Python 3.13.16 · doubleml 0.11.5 · dowhy 0.14 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""DoubleML's interactive estimator, DoubleMLIRM, on the book's folds and learners: the ATE without the partially
linear model's constant-effect assumption, set beside the truth. Split from dml-libraries-agree so each example runs
inside the time budget; the folds, learners and design are the same. The interval is DoubleML's own analytic one."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import doubleml as dml
import numpy as np
import pandas as pd

from lib import report
from lib.choice import fitted_pass_choice
from lib.doubly_robust import book_folds, hgb_classifier, hgb_regressor, ml_design

pc = fitted_pass_choice()
scenario, t, y = pc.scenario, pc.treated, pc.outcome
D = t.astype(float)
X = ml_design(pc.logs)
n = len(y)
folds = book_folds(n)                        # the same five (train, test) pairs dml-by-hand cross-fits over

columns = [f"x{i}" for i in range(X.shape[1])]
frame = pd.DataFrame(np.column_stack([y, D, X]), columns=["orders", "pass"] + columns)
data = dml.DoubleMLData(frame, "orders", "pass", columns)

irm = dml.DoubleMLIRM(data, ml_g=hgb_regressor(), ml_m=hgb_classifier(), n_folds=5, score="ATE",
                      trimming_threshold=0.01, draw_sample_splitting=False)  # clips to [0.01, 0.99]
irm.set_sample_splitting(folds)
irm.fit(n_jobs_cv=1)
irm_ate = float(irm.coef[0])
irm_lo, irm_hi = irm.confint(level=0.95).to_numpy()[0]

report.show("users (n)", report.count(n))
report.show("interactive ATE, DoubleMLIRM (DoubleML), orders per user",
            f"{report.fixed(irm_ate, 2)} {report.interval(irm_lo, irm_hi, 2)}")
report.show("true effect (simulator), ATE over all users, orders per user", report.fixed(scenario.truth["ATE"], 3))
report.show("interval method", "analytic interval from DoubleML's own standard error (95%); "
            "the book's bootstrap is in dml-by-hand")
report.show("folds and learners", "the book's five folds; HistGradientBoosting, random_state fixed, early stopping off; "
            "propensity clipped to [0.01, 0.99]")
```

Output:

```text
users (n): 20,000
interactive ATE, DoubleMLIRM (DoubleML), orders per user: 0.19 [0.06, 0.33]
true effect (simulator), ATE over all users, orders per user: 0.237
interval method: analytic interval from DoubleML's own standard error (95%); the book's bootstrap is in dml-by-hand
folds and learners: the book's five folds; HistGradientBoosting, random_state fixed, early stopping off; propensity clipped to [0.01, 0.99]
```

`DoubleMLIRM` gives an interactive ATE of 0.19 [0.06, 0.33] orders per user, against the hand computation in [double machine learning](#double-machine-learning), which gave 0.19 [0.06, 0.32]. The point estimates agree to two decimals. The intervals differ at the upper end, because the two methods compute them differently: DoubleML's is analytic, and the hand computation's is a bootstrap. The difference is in the interval, not in the estimate.

## Hold the methods to a randomised benchmark {#hold-the-methods-to-a-randomised-benchmark}

Regression, IPW and AIPW are checked against the truth, which only a simulator has. A real analysis has no truth, so this section uses the nearest check that a real analysis can get: a randomised experiment on the same product. The design follows LaLonde (1986), as Dehejia and Wahba (1999) describe it. The discount offer in the app was tested at random. 30,000 test users were offered it, and the rest of the test users were held out. A second group, 60,000 users, never entered the test: they signed up after it began, so they are newer than the test users and are not a random comparison. The observational methods compare the offer's redeemers with those outside users, as a real analysis must. The randomised comparison uses the test users only.

A randomised test gives two clean numbers, and the benchmark is their ratio. The **intention-to-treat effect** (ITT) is the average effect of being assigned to a treatment, such as being sent an offer, whether or not people take it up. When some don't, it's usually smaller than the effect on those who do. For the offer, that average runs over all test users, offered and held out, and it is estimated by the mean orders among offered test users minus the mean among held-out ones. **Take-up** is the share of the people offered something, such as a discount or a treatment, who accept it. The lower it is, the more the offer's average effect is diluted by people who didn't accept.

Here the offered users who did not redeem dilute the ITT, so it is not the effect on those who did. Dividing it by take-up gives the effect on the redeemers, the ATT among redeemers, under two assumptions. The first is about who can be treated. **One-sided non-compliance**, in an experiment, is when people offered a treatment may decline it, but nobody else can get it. Everyone treated is then someone who took up the offer, so the effect on the treated can be estimated if the offer works only through the treatment. Here users who weren't offered the discount can't redeem it. The second is the [exclusion restriction](#compliers-always-takers-and-never-takers), the assumption that the offer acts on orders only through redeeming; [chapter 7](#the-four-assumptions) takes it up. Under both assumptions, and given random assignment and take-up above zero, the ITT divided by take-up estimates the ATT among redeemers. The randomised benchmark is therefore an estimate of that ATT, with its own interval, and so is each observational estimate. This section does not generalise the ratio beyond one-sided non-compliance. [Chapter 7](#wald-and-the-late) does that.

The chapter's observational estimates target the same ATT among redeemers, so the comparison is between estimates of one estimand. The comparison that would be wrong is the whole offer arm against the outside users, which would target that ITT and, against the outside users, would be confounded as well. The simulator's truth for the offer's effect over the offered users is 0.049 orders per user, far smaller than the effect on the redeemers. Because the offer went to a random half of the test, that mean over the offered users is, in expectation, the ITT over all test users.

The output sets each observational estimate beside the benchmark and the true ATT among redeemers.

Example `lalonde-on-the-app` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""The observational methods against a randomised benchmark, on the discount offer. The point the prose draws from it: the
observational estimates and the benchmark target the same ATT among redeemers, and the benchmark's interval is the wider one."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, world
from lib.bootstrap import bootstrap_interval
from lib.doubly_robust import ratio_bootstrap, redeemer_comparison

sc = world.scenario("pass-discount-offer")
obs = sc.observed
c = redeemer_comparison(obs)                 # redeemers against every outside user, as each method sees them
t, terms = c["t"], c["terms"]
lo_aipw, hi_aipw = ratio_bootstrap(terms, t.astype(float), world.stream("analysis/lalonde-on-the-app/bootstrap-aipw"), B=500)

# the randomised benchmark: within the test only, offered against held out, over take-up
test_idx = np.flatnonzero(obs["group"] == "test")
off_t = obs["offered"].astype(bool)[test_idx]
y_t = obs["orders"].astype(float)[test_idx]
red_t = obs["redeemed"].astype(bool)[test_idx]
itt, take_up = y_t[off_t].mean() - y_t[~off_t].mean(), red_t[off_t].mean()
benchmark = itt / take_up

def benchmark_on(idx):
    """The benchmark re-computed on a resample of the test users (positions into test_idx)."""
    o, yy, rr = off_t[idx], y_t[idx], red_t[idx]
    return (yy[o].mean() - yy[~o].mean()) / rr[o].mean()

lo_b, hi_b = bootstrap_interval(benchmark_on, len(test_idx), world.stream("analysis/lalonde-on-the-app/bootstrap-benchmark"), B=500)

report.show("outside users (n)", report.count(int((~t).sum())))
report.show("test users offered (n)", report.count(int(off_t.sum())))
report.show("naive difference, redeemers minus outside users (not an ATT), orders per user", report.fixed(c["naive"], 3))
report.show("ATT among redeemers, regression, orders per user", report.fixed(c["regression"], 2))
report.show("ATT among redeemers, IPW, orders per user", report.fixed(c["ipw"], 2))
report.show("ATT among redeemers, AIPW (cross-fitted), orders per user",
            f"{report.fixed(c['aipw'], 2)} {report.interval(lo_aipw, hi_aipw, 2)}")
report.show("take-up among offered test users", report.percent(take_up))
report.show("randomised benchmark, ITT over take-up (ATT among redeemers), orders per user",
            f"{report.fixed(benchmark, 2)} {report.interval(lo_b, hi_b, 2)}")
report.show("benchmark interval width over AIPW interval width", report.fixed((hi_b - lo_b) / (hi_aipw - lo_aipw), 1))
report.show("true effect (simulator), ATT among redeemers, orders per user", report.fixed(sc.truth["ATT redeemers"], 3))
report.show("true effect (simulator), ITT of the offer over all offered users, orders per user",
            report.fixed(sc.truth["ITT offered (orders)"], 3))
report.show("interval method", "95% percentile bootstrap over users, B = 500; AIPW resamples cross-fitted scores; "
            "the benchmark resamples test users")
report.show("benchmark assumptions", "one-sided (no one redeems without an offer); the offer acts on orders only through "
            "redeeming")
```

Output:

```text
outside users (n): 60,000
test users offered (n): 30,000
naive difference, redeemers minus outside users (not an ATT), orders per user: -0.003
ATT among redeemers, regression, orders per user: 0.19
ATT among redeemers, IPW, orders per user: 0.15
ATT among redeemers, AIPW (cross-fitted), orders per user: 0.15 [0.10, 0.19]
take-up among offered test users: 31.0%
randomised benchmark, ITT over take-up (ATT among redeemers), orders per user: 0.25 [0.04, 0.43]
benchmark interval width over AIPW interval width: 4.3
true effect (simulator), ATT among redeemers, orders per user: 0.153
true effect (simulator), ITT of the offer over all offered users, orders per user: 0.049
interval method: 95% percentile bootstrap over users, B = 500; AIPW resamples cross-fitted scores; the benchmark resamples test users
benchmark assumptions: one-sided (no one redeems without an offer); the offer acts on orders only through redeeming
```

Against the outside users, the naive difference is -0.003 orders per user, which is not an ATT, against a true ATT among redeemers of 0.153 orders per user.

Adjusted for the covariates, regression gives 0.19 orders per user and IPW gives 0.15. Cross-fitted AIPW gives 0.15 [0.10, 0.19] orders per user, and its interval contains the truth.

The randomised benchmark, the ITT over take-up, is 0.25 [0.04, 0.43] orders per user, and its interval also contains the truth.

The benchmark lands above the truth and the AIPW estimate near it, but the benchmark's interval is far wider, so one sample cannot rank them. Take-up is 31.0% of the offered users, so the benchmark divides the ITT by that share, and any sampling error in the ITT is scaled up by the same factor. The benchmark's interval is 4.3 times as wide as the AIPW interval, and the two overlap.

The benchmark does not confirm the AIPW estimate. It is a different estimate of the same estimand, under assumptions that the observational comparison does not share. [Dehejia and Wahba (1999)](https://doi.org/10.1080/01621459.1999.10473858) describe the same kind of design: they pair the experimental treated with non-experimental comparison units, and compare the result with the experimental benchmark. [Imbens and Xu (2025)](https://doi.org/10.1257/jep.20251440) conclude that nonexperimental methods sometimes replicate experimental benchmarks, and that better tools now help assess when they are likely to succeed. Both conclusions are the authors' own. On this product, the benchmark and one observational estimate both contain the truth, and that is all this comparison shows.

## Decisions on the outcome model {#decisions-on-the-outcome-model}

This chapter fixed several choices that the next chapters inherit. Each is a working rule, and each is a choice a reader could make differently.

**Every estimate names its estimand on its line.** The ATT is over the buyers or the redeemers, and the ATE over all users. The partially linear coefficient is a weighted average of effects, and it is labelled as one. An ATE with an ATT's label, or the reverse, is an error.

**The folds and the learners are fixed here.** The cross-fitting examples print their folds and settings: 5, the book's shared folds; propensity clipped to [0.01, 0.99]. The learner is gradient-boosted trees with a fixed seed, early stopping off, and platform and zone read as categories. [Chapter 5](#meta-learners-by-hand) and [chapter 6](#a-household-nobody-logged) use the same folds and learners, so their results are comparable with these.

**The propensity is clipped, not trimmed.** The cross-fitted estimators keep the fitted propensity inside the band [0.01, 0.99], which DoubleML calls its `trimming_threshold`. Clipping trades a bias for a smaller variance: it changes the weights on the 247 users whose fitted propensity falls outside the band, and it drops none. Without clipping, the interactive estimate is 0.16 orders per user, against 0.19 [0.06, 0.32] with it. This is not the trimming of [chapter 3](#overlap-and-trimming), which changes the population an estimate describes.

**Intervals hold the learners fixed.** The bootstrap for the cross-fitted estimators resamples the scores and leaves the nuisance predictions as they are. The g-computation interval refits its linear models, because refitting is cheap for them. Neither interval carries the variation of fitting the learners, and neither is a full uncertainty.

**No data can check the assumptions.** Exchangeability given covariates, positivity, the form of each nuisance model and, for the benchmark, one-sided non-compliance and exclusion are all assumed. The first two are built into the simulator, as [g-computation](#g-computation-by-hand) says, and in this simulator the linear form is false. The randomised benchmark is the closest thing to a check, and it checks one product and one test.

**What is still open.** The chapter does not establish how much the encoding of zone and platform matters, and it does not establish that cross-fitting moves an estimate toward the truth; on this sample it did not. The next chapters take up what these nuisance models are for. [Chapter 5](#why-one-average-hides-who-gains) is about who gains from the pass, and [chapter 6](#bound-the-bias-from-what-was-not-logged) measures how much a missed confounder would have to change the answer.
