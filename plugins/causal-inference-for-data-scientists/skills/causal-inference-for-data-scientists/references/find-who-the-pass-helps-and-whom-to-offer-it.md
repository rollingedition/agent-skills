---
title: "Causal Inference for Data Scientists"
chapter: "Find who the pass helps and whom to offer it"
chapter_id: find-who-the-pass-helps-and-whom-to-offer-it
book: causal-inference-for-data-scientists
edition: 2027.01.1
verified: 2027-01-01
edition_code: A1BQ-CVHM
canonical: https://rollingedition.com/causal-inference-for-data-scientists/find-who-the-pass-helps-and-whom-to-offer-it
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Find who the pass helps and whom to offer it,” chapter 5 of Causal Inference for Data Scientists, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/causal-inference-for-data-scientists/find-who-the-pass-helps-and-whom-to-offer-it. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Find who the pass helps and whom to offer it

By the end of this chapter you can estimate how much the pass helps each user, with several learners, and check those estimates without a truth. You can read a ranking by its gain at a budget and by its Qini curve, with the errors each carries. [Chapter 1](#what-is-still-rough) left one average standing, and this chapter splits it by user. The learners reuse the cross-fitting and folds of [chapter 4](#why-fitting-and-estimating-on-the-same-users-biases).

The pass adds 0.237 orders per user on average, and that average says nothing about whom to offer the discount to. The decision is whom to give the discount to at a budget of a fifth of the users. Here is the whole result, in words. The learners recover each user's effect only in part, and the per-user errors are large. On this sample the test cannot separate any learner's ranking from offering the discount to a random fifth.

## Why one average hides the users who gain {#why-one-average-hides-who-gains}

This chapter uses two kinds of data, and each number says which. The first is the pass's effect in the observational logs of 20,000 users, from [chapter 1](#the-naive-difference). Its **average treatment effect** (ATE) is 0.237 orders per user, and its **average treatment effect on the treated** (ATT), over the buyers, is 0.245. Both are simulator truths. The two averages are close, and close averages do not make the effect one number: the effect can differ from user to user while the averages over two groups agree. The bands below show why these two agree.

One average can be split by what the logs record about each user. A **conditional average treatment effect** (CATE) is a treatment's average effect among people who share the same measured characteristics, such as new customers in one city. Comparing several shows how the effect differs between groups, though not what it is for any one person. The companion's [section on effects in segments](https://rollingedition.com/experimentation-and-ab-testing/s/effects-in-segments) narrows the idea to segments chosen by hand. Here a model chooses the groups, from the covariates that the logs record. The simulator holds each user's planted effect, so we can check those groups against it. No learner can recover what the covariates do not show.

The bands of pre-period orders show the spread. Among users with no pre-period orders the true effect is 0.055 orders per user. For users with one to six pre-period orders it is 0.262, and for users with more than six it is 0.950. One average hides a difference of many times over.

Buying moves far less than the effect across the bands. The buy rate is 23.9% for users with no pre-period orders and 35.6% for users with more than six. Because buying barely follows the effect, the ATT and the ATE sit close, as [chapter 3](#overlap-and-trimming) found.

If you work with real logs, there is no per-user effect column, and the rest of this chapter is about what can be read without one.

## Meta-learners by hand {#meta-learners-by-hand}

A **meta-learner**, in causal inference, is a recipe for using ordinary prediction models to estimate how a treatment's effect differs between people. The recipe is fixed, and any prediction model can be put into it, such as a linear regression or boosted trees. What the recipe estimates is the CATE, and this chapter puts boosted trees into it. Five meta-learners appear here, and each turns predictions into a per-user effect in a different way.

The first two read the effect off outcome predictions alone. The **S-learner** is a way to estimate, with a single prediction model, how a treatment's effect varies between people. The treatment is one of the model's inputs, and a person's estimated effect is the model's prediction with the treatment switched on minus its prediction with it switched off. Here the model is fitted to all users, with the pass as an ordinary feature. [Künzel and colleagues (2019)](https://doi.org/10.1073/pnas.1804597116) describe this construction and the two that follow.

The **T-learner** fits two prediction models, one to the treated and one to the untreated, to estimate how a treatment's effect varies between people. A person's estimated effect is the difference between the two models' predictions for them. Here the two groups are the buyers and the others.

The other three go on to fit a model to the effect itself. The **X-learner** estimates how a treatment's effect varies between people by filling in the outcomes that nobody observed. It predicts what each group would have had under the other treatment, fits a model to the resulting effects in each group, and combines the two models. It suits groups of unequal size. Here the buyers are the smaller group, and the filled-in effects are called imputed effects below.

The **R-learner** is a method for estimating how a treatment's effect varies from person to person. It first predicts the outcome and the treatment from each person's traits, then fits the effect to what those predictions leave unexplained. The two steps are from [Nie and Wager (2021)](https://doi.org/10.1093/biomet/asaa076), and the treatment that the first one predicts is the pass choice, as in [chapter 3](#the-choice-model-by-hand).

The **DR-learner**, short for doubly robust learner, is a method for estimating how a treatment's effect varies between people. It models both the outcome and the chance of treatment, combines them into an effect score for each person, then fits a model to those scores. The score applies the idea of [chapter 4](#doubly-robust-by-hand) to each user. [Kennedy (2020, revised 2023)](https://arxiv.org/abs/2004.14497), a preprint, gives this two-stage estimator a model-free error bound.

Two of the formulas are short enough to write out. The DR-learner's pseudo-outcome for a user is (T − e)(Y − μ_T)/(e(1 − e)) + μ1 − μ0, where T is the pass, Y the orders, e the pass probability and μ_T the outcome model for the arm the user is in. It is chapter 4's AIPW score for that user, and the DR-learner regresses it on the covariates. The X-learner combines its two arm effects as τ = e·τ0 + (1 − e)·τ1, where τ0 and τ1 are the models fitted to the imputed effects in each arm. The functions `dr_scores` and `two_stage_learners` in `examples/lib/metalearners.py` compute them.

The five learners read the same covariates: pre-period orders, log basket, new, office, platform and zone. That is the adjustment set that [chapter 2](#the-backdoor-criterion) names and chapters 3 to 5 use. Their [nuisance models](#doubly-robust-by-hand) are fitted on the same folds as [chapter 4](#why-fitting-and-estimating-on-the-same-users-biases), `book_folds`. The two-stage learners (X, DR and R) fit their first-step models inside each fold's training users, so no user's outcome reaches its own score, which is the independence that Kennedy's bound assumes. Their inner folds number three, not five, to keep the run short.

These learners rest on the assumptions of [chapter 2](#the-assumptions-behind-an-estimate): the covariates block every backdoor path, and no interference holds. No data can check those assumptions. The simulator meets them by design, and it keeps each user's true effect, which is the only reason the per-user errors below can be printed.

Example `five-learners` (Python 3.13.16 · dowhy 0.14 · econml 0.17.1 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Five meta-learners by hand on the delivery pass: each learner's effect for every user, set against the simulator's true
effect for that user. The point the prose draws from it rests on the per-user error (RMSE) lines: a learner can match the
average and still miss the users one by one. The band lines print the true effect by pre-period orders, the variation the
learners are trying to find, beside the share of users and the buy rate in each band: the effect varies a great deal
while buying barely follows it."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import metalearners as ml, report, world
from lib.choice import fitted_pass_choice
from lib.doubly_robust import book_folds, ml_design

pc = fitted_pass_choice()
ids, true_effect = world.cate_truth("delivery-pass")
assert np.array_equal(ids, pc.logs["user_id"])     # the truth is read user by user, in the logs' order
X = ml_design(pc.logs)                             # the covariates the learners read
t = pc.treated.astype(bool)
y = pc.outcome
estimates = ml.five_learners(X, y, t, book_folds(len(y)))   # the book's shared folds, so these numbers move with chapter 4's

report.show("users (n)", report.count(len(y)))
report.show("true effect (simulator), ATE over all users, orders per user", report.fixed(pc.scenario.truth["ATE"], 3))
report.show("true effect (simulator), ATT over the buyers, orders per user", report.fixed(pc.scenario.truth["ATT"], 3))
report.show("true effect (simulator), mean of each user's own effect, orders per user", report.fixed(true_effect.mean(), 3))

pre = pc.logs["pre_orders"].astype(float)          # the pre-period orders: the band a user falls in
for band, rows in ml.pre_period_bands(pre):
    report.show(f"pre-period orders {band}, share of users", report.percent(rows.mean()))
    report.show(f"pre-period orders {band}, buy rate (share who bought the pass)",
                report.percent(t[rows].mean()))
    report.show(f"true effect (simulator), pre-period orders {band}, orders per user",
                report.fixed(true_effect[rows].mean(), 3))

for name, tau in estimates.items():
    rmse, corr = ml.error_and_correlation(tau, true_effect)   # error per user, averaged over users
    report.show(f"{name}, mean estimated effect, orders per user", report.fixed(tau.mean(), 3))
    report.show(f"{name}, error per user (RMSE against the true effect, simulator), orders", report.fixed(rmse, 3))
    report.show(f"{name}, correlation with each user's true effect (simulator)", report.fixed(corr, 3))
```

Output:

```text
users (n): 20,000
true effect (simulator), ATE over all users, orders per user: 0.237
true effect (simulator), ATT over the buyers, orders per user: 0.245
true effect (simulator), mean of each user's own effect, orders per user: 0.237
pre-period orders none, share of users: 46.0%
pre-period orders none, buy rate (share who bought the pass): 23.9%
true effect (simulator), pre-period orders none, orders per user: 0.055
pre-period orders 1 to 6, share of users: 43.8%
pre-period orders 1 to 6, buy rate (share who bought the pass): 29.0%
true effect (simulator), pre-period orders 1 to 6, orders per user: 0.262
pre-period orders more than 6, share of users: 10.2%
pre-period orders more than 6, buy rate (share who bought the pass): 35.6%
true effect (simulator), pre-period orders more than 6, orders per user: 0.950
S-learner, mean estimated effect, orders per user: 0.170
S-learner, error per user (RMSE against the true effect, simulator), orders: 0.441
S-learner, correlation with each user's true effect (simulator): 0.431
T-learner, mean estimated effect, orders per user: 0.231
T-learner, error per user (RMSE against the true effect, simulator), orders: 1.137
T-learner, correlation with each user's true effect (simulator): 0.235
X-learner, mean estimated effect, orders per user: 0.218
X-learner, error per user (RMSE against the true effect, simulator), orders: 0.895
X-learner, correlation with each user's true effect (simulator): 0.267
DR-learner, mean estimated effect, orders per user: 0.221
DR-learner, error per user (RMSE against the true effect, simulator), orders: 2.743
DR-learner, correlation with each user's true effect (simulator): 0.122
R-learner, mean estimated effect, orders per user: 0.189
R-learner, error per user (RMSE against the true effect, simulator), orders: 1.419
R-learner, correlation with each user's true effect (simulator): 0.136
```

Each learner's mean estimate lies within about a third of the ATE, which is 0.237. The S-learner's mean, 0.170, and the R-learner's, 0.189, run lowest.

In this book, the **error per user** is how far a model's estimates of each person's treatment effect are from the true effects, summarised as a root mean squared error. It needs simulated data, because real data never shows both outcomes for one person. Here the simulator supplies each user's true effect. The square of this error, taken over a whole population and not a sample, is what [Shalit, Johansson and Sontag (2017)](https://arxiv.org/abs/1606.03976) call the expected precision in estimation of heterogeneous effect (PEHE), after Hill (2011).

The DR-learner's error per user is 2.743 orders, more than ten times the ATE it averages to. The S-learner's is 0.441 orders.

The correlation with each user's true effect orders the learners in the same way the error does. The S-learner's is 0.431, the highest of the five, and the DR-learner's is 0.122, the lowest. The S-learner has both the lowest error per user and the highest correlation on this sample. This is one sample from one simulated world, so we do not rank the learners on it. The lesson is that a learner can match the average and still get each user wrong.

## Causal forests {#causal-forests}

A **causal forest** is a random forest adapted to estimate treatment effects. Its trees split people into groups whose effects differ, and together they estimate how the effect varies with a person's characteristics. The estimator here is `CausalForestDML` from EconML, which cross-fits its nuisance models as [chapter 4](#double-machine-learning) does and grows its trees honestly. [Wager and Athey (2018)](https://doi.org/10.1080/01621459.2017.1319839) write that "an example of an honest tree is one where the tree is grown using one subsample, while the predictions at the leaves of the tree are estimated using a different subsample." That is an **honest split**. It removes one source of bias from the leaf values.

Example `causal-forest` (Python 3.13.16 · dowhy 0.14 · econml 0.17.1 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""A causal forest on the delivery pass: the average effect, doubly robust, with its standard error and 95% interval, and
each user's effect set against the simulator's truth. The main line is the doubly robust ATE (`ate_`, with `ate_stderr_`).
The conservative bound from `ate_inference(X).conf_int_mean()` is printed for comparison only: it is built from the per-user
standard errors, is wider than the ATE's interval, and does not shrink as users are added."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, world
from lib.choice import fitted_pass_choice
from lib.doubly_robust import ml_design
from lib.metalearners import causal_forest, error_and_correlation

pc = fitted_pass_choice()
ids, true_effect = world.cate_truth("delivery-pass")
assert np.array_equal(ids, pc.logs["user_id"])     # the truth is read user by user, in the logs' order
X = ml_design(pc.logs)
y = pc.outcome
forest = causal_forest(X, y, pc.treated)           # the pass is 0 or 1: the treatment model is a classifier

tau = forest.effect(X)                              # each user's estimated effect
ate, se = float(np.ravel(forest.ate_)[0]), float(np.ravel(forest.ate_stderr_)[0])   # the doubly robust ATE and its SE
lo, hi = ate - 1.96 * se, ate + 1.96 * se           # the ATE's own 95% interval
bound = forest.ate_inference(X=X).conf_int_mean()   # a conservative bound from the per-user standard errors, not the ATE's
rmse, corr = error_and_correlation(tau, true_effect)

report.show("users (n)", report.count(len(y)))
report.show("true effect (simulator), ATE over all users, orders per user", report.fixed(pc.scenario.truth["ATE"], 3))
report.show("causal forest, doubly robust ATE, orders per user", report.fixed(ate, 3))
report.show("causal forest, doubly robust ATE, standard error, orders per user", report.fixed(se, 3))
report.show("causal forest, doubly robust ATE, interval (95%), orders per user", report.interval(lo, hi, 3))
report.show("causal forest, doubly robust ATE, interval contains the true ATE (simulator)",
            "yes" if lo <= pc.scenario.truth["ATE"] <= hi else "no")
report.show("causal forest, doubly robust ATE, interval excludes zero", "yes" if lo > 0 or hi < 0 else "no")
report.show("causal forest, mean of the per-user predictions, orders per user", report.fixed(tau.mean(), 3))
report.show("causal forest, conservative bound from the per-user standard errors, not the ATE's interval, orders per user",
            report.interval(*bound, 3))
report.show("causal forest, error per user (RMSE against the true effect, simulator), orders", report.fixed(rmse, 3))
report.show("causal forest, correlation with each user's true effect (simulator)", report.fixed(corr, 3))
```

Output:

```text
users (n): 20,000
true effect (simulator), ATE over all users, orders per user: 0.237
causal forest, doubly robust ATE, orders per user: 0.160
causal forest, doubly robust ATE, standard error, orders per user: 0.061
causal forest, doubly robust ATE, interval (95%), orders per user: [0.041, 0.279]
causal forest, doubly robust ATE, interval contains the true ATE (simulator): yes
causal forest, doubly robust ATE, interval excludes zero: yes
causal forest, mean of the per-user predictions, orders per user: 0.196
causal forest, conservative bound from the per-user standard errors, not the ATE's interval, orders per user: [-0.351, 0.743]
causal forest, error per user (RMSE against the true effect, simulator), orders: 0.325
causal forest, correlation with each user's true effect (simulator): 0.584
```

The forest's main result is its doubly robust ATE: 0.160 orders per user, with a standard error of 0.061. Its 95% interval is [0.041, 0.279]. The simulator's ATE lies inside that interval, and the interval excludes zero, so on this sample the forest finds a positive average effect.

The forest's API also prints a conservative bound, [-0.351, 0.743], which is built from the per-user standard errors, is wider than the ATE's interval, and does not shrink as users are added.

The forest's per-user numbers are better than any of the five learners: its error per user is 0.325 orders, and its correlation with each user's true effect is 0.584.

## Checking effects without the truth {#checking-effects-without-the-truth}

Without a truth, you can still group users by a model's predicted effect and estimate each group's effect from the data. The model here is the [causal forest](#causal-forests) above.

Example `quintile-effects` (Python 3.13.16 · dowhy 0.14 · econml 0.17.1 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Effects by quintile of a forest's predicted effect, from doubly robust scores. The forest is fitted on one half of the
users and ranks the other half, so no user's outcome sets the rank it is scored in. Each quintile's estimated effect is the
mean of its users' doubly robust scores, with its standard error, beside the mean of the simulator's true effects. The point
the prose draws from it rests on the standard-error lines: with 2,000 users a quintile's estimate is good to about 0.1 to
0.3 orders, so the estimated gap between the top and bottom quintiles is much smaller than the true gap."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import metalearners as ml, report, world
from lib.choice import fitted_pass_choice
from lib.doubly_robust import book_folds, ml_design

pc = fitted_pass_choice()
ids, true_effect = world.cate_truth("delivery-pass")
assert np.array_equal(ids, pc.logs["user_id"])
X = ml_design(pc.logs)
t = pc.treated.astype(bool)
y = pc.outcome
n = len(y)

split = world.stream("analysis/quintile-effects/split").permutation(n)   # a fixed random half, drawn from a named stream
fit_rows, rank_rows = np.sort(split[: n // 2]), np.sort(split[n // 2:])
forest = ml.causal_forest(X[fit_rows], y[fit_rows], t[fit_rows])        # the forest never sees the users it ranks
predicted = forest.effect(X[rank_rows])

_, mu0, mu1, e = ml.nuisances(X, y, t, book_folds(n))                   # the book's shared cross-fitted nuisances
score = ml.dr_scores(y, t, mu0, mu1, e)[rank_rows]                      # each ranked user's doubly robust score
truth = true_effect[rank_rows]
quintile = ml.quintile_codes(predicted)                                  # 0 lowest predicted effect, 4 highest

report.show("users ranked (n), the other half of the sample", report.count(len(rank_rows)))
se_of = {}
for q in range(5):
    rows = quintile == q
    est, se = ml.quintile_mean_se(score, rows)
    se_of[q] = se
    report.show(f"quintile {q + 1}, users (n)", report.count(rows.sum()))
    report.show(f"quintile {q + 1}, predicted effect (mean), orders per user", report.fixed(predicted[rows].mean(), 3))
    report.show(f"quintile {q + 1}, estimated effect (doubly robust mean), orders per user",
                f"{report.fixed(est, 3)} (standard error {report.fixed(se, 3)})")
    report.show(f"quintile {q + 1}, true effect (simulator), orders per user", report.fixed(truth[rows].mean(), 3))
# the quintiles are disjoint users, so the gap's variance is the sum of the two quintiles' variances
gap_se = np.sqrt(se_of[4] ** 2 + se_of[0] ** 2)
report.show("top minus bottom quintile, estimated effect, orders per user",
            f"{report.fixed(score[quintile == 4].mean() - score[quintile == 0].mean(), 3)} "
            f"(standard error {report.fixed(gap_se, 3)})")
report.show("top minus bottom quintile, true effect (simulator), orders per user",
            report.fixed(truth[quintile == 4].mean() - truth[quintile == 0].mean(), 3))
```

Output:

```text
users ranked (n), the other half of the sample: 10,000
quintile 1, users (n): 2,000
quintile 1, predicted effect (mean), orders per user: -0.119
quintile 1, estimated effect (doubly robust mean), orders per user: 0.060 (standard error 0.091)
quintile 1, true effect (simulator), orders per user: 0.072
quintile 2, users (n): 2,000
quintile 2, predicted effect (mean), orders per user: 0.005
quintile 2, estimated effect (doubly robust mean), orders per user: -0.105 (standard error 0.188)
quintile 2, true effect (simulator), orders per user: 0.096
quintile 3, users (n): 2,000
quintile 3, predicted effect (mean), orders per user: 0.112
quintile 3, estimated effect (doubly robust mean), orders per user: 0.367 (standard error 0.308)
quintile 3, true effect (simulator), orders per user: 0.150
quintile 4, users (n): 2,000
quintile 4, predicted effect (mean), orders per user: 0.289
quintile 4, estimated effect (doubly robust mean), orders per user: 0.288 (standard error 0.166)
quintile 4, true effect (simulator), orders per user: 0.246
quintile 5, users (n): 2,000
quintile 5, predicted effect (mean), orders per user: 0.796
quintile 5, estimated effect (doubly robust mean), orders per user: 0.247 (standard error 0.327)
quintile 5, true effect (simulator), orders per user: 0.625
top minus bottom quintile, estimated effect, orders per user: 0.188 (standard error 0.340)
top minus bottom quintile, true effect (simulator), orders per user: 0.553
```

The example fits a forest on one random half of the sample, ranks the other half's 10,000 users, and splits them into quintiles of 2,000 users. In each quintile it takes a doubly robust mean of the effect, with its standard error. [Chernozhukov and colleagues (2017)](https://arxiv.org/abs/1712.04802) call such groups "sorted group average treatment effects." Their setting is a randomised experiment, and the pass's logs are not one, so these estimates rest on the assumptions of [chapter 2](#the-assumptions-behind-an-estimate): the covariates block every backdoor path, and no interference holds.

The table sets the three spreads side by side, in orders per user.

| Quintile | Predicted effect | Estimated effect (doubly robust) | True effect (simulator) |
| --- | --- | --- | --- |
| 1 (bottom) | -0.119 | 0.060 (standard error 0.091) | 0.072 |
| 2 | 0.005 | -0.105 (standard error 0.188) | 0.096 |
| 3 | 0.112 | 0.367 (standard error 0.308) | 0.150 |
| 4 | 0.289 | 0.288 (standard error 0.166) | 0.246 |
| 5 (top) | 0.796 | 0.247 (standard error 0.327) | 0.625 |

The predictions spread far wider than the estimates. The estimates spread least, and not because the forest overshoots: each quintile's estimate is noisy, as its standard error in the table shows.

The estimated gap between the top and bottom quintiles is 0.188 (standard error 0.340) orders per user, against a true gap of 0.553. On these numbers the gap is not distinguishable from zero: the estimate is about half its standard error from zero, yet the true gap sits about one standard error above the estimate.

The quintiles do not track the truth one by one. The second quintile's estimate is negative, and its standard error is larger than its size. You can read the sign and rough size of a gap from errors like these, but not its exact size, which needs more than 2,000 users per quintile.

## Uplift on the discount offer {#uplift-on-the-discount-offer}

The discount offer is the randomised test of [chapter 4](#hold-the-methods-to-a-randomised-benchmark), so its arms can be compared without a model. Here the five learners are refitted on its users, from four covariates: pre-period orders, new, platform and city. None of the pass's learners is reused, so the X-learner in this section is a different model from the one above.

The mean effect of being offered, over all 60,000 test users, is the offer's true ITT, the [intention-to-treat effect](#hold-the-methods-to-a-randomised-benchmark) that chapter 4 defines. It is 0.049 orders per user. That is the offer's truth, not the pass's, whose ATE is 0.237 in the logs above.

**Uplift** is the change in an outcome that a treatment causes, usually estimated for people with the same characteristics, such as the extra orders that a discount brings. Ranking people by their predicted uplift is a way to choose whom to treat when the budget can't cover everyone. The learners estimate it, and a ranking orders users by its score, highest first.

A **Qini curve** is a chart for judging uplift models, which rank people by how much a treatment is predicted to change their outcome. It plots the extra outcomes gained against the share of people treated, highest predicted effect first; a better ranking's curve tends to climb faster at the start. Here the outcome is orders, and the treatment is the offer. The value at share k is the orders gained if the top k of the test users were offered, counted over all test users: the offered-minus-held-out difference in means among those users, times their number. So the curve ends at the gain from offering everyone, and the gain at a budget is its value at that budget's share. The figure, the table and the budget section all use this one scale.

One number can sum up a whole curve. The **Qini area** is a score for how well a model ranks people by how much a treatment will change their outcome. It's the area between the Qini curve, which plots the extra outcomes gained by treating people in that order, and the line for treating them in random order. We use the raw area, in orders, not the normalised ratio that scikit-uplift returns.

That library, at version 0.8.0, takes a binary outcome and returns the ratio of the areas. Its normaliser is an unattainable oracle, so the ratio is small for any real ranking. The check uses the library's own scale, on a binary outcome: a user ordered at least once in the 8 weeks, which holds for a share of 0.583 of users. On that outcome the hand version matches the library to six decimals.

*Figure 5.1. Orders gained against the share of all test users offered, highest score first, one curve per ranking.*

![Each ranking's curve starts at zero and climbs with the share of test users offered, highest score first. The true-effect curve is dashed. A dotted line from zero shows a random order. Every curve ends at the same total, the gain from offering everyone.](https://rollingedition.ai/books/causal-inference-for-data-scientists/2027.01.1/figures/qini-curves.svg)

Example `qini-by-hand` (Python 3.13.16 · dowhy 0.14 · econml 0.17.1 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scikit-uplift 0.8.0 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Qini curves by hand on the discount offer's test users, for five learners and the pre-period ranking, with the simulator's
true effect as a reference. Each curve counts the orders gained by offering to the top share of all test users, on the
scale of offer-budget: the value at the budget (20%) is that ranking's gain at the budget, checked by an assert. The Qini
area is the area between a curve and the random-ranking line. The truth lines show the simulator's planted effect, read
here and nowhere else in the library. The binary lines show scikit-uplift's ratio on its own scale, with the same binary
outcome, and an assert that the hand curve matches it; the ratio is near zero for any real ranking, because its normaliser
is an oracle no ranking can reach."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, uplift, world
from lib.figures import save

d = uplift.offer_test()
t, y = d["treated"], d["y"]
w_sc = world.scenario("pass-discount-offer")
eff = w_sc.planted["effect"][w_sc.observed["group"] == "test"]   # the simulator's per-user effect: a reference, not an estimate
n = len(y)
budget = int(round(0.20 * n))
report.show("test users (n)", report.count(n))
report.show("offered share of the test", report.fixed(t.mean(), 3))

rankings = dict(d["scores"], **{"true effect (simulator)": eff})
curves = {}
for name, score in rankings.items():
    share, gain = uplift.qini_curve(score, t, y)       # the orders curve, by hand, on the all-users scale
    curves[name] = (share, gain)
    report.show(f"Qini area, {name}, orders", report.fixed(uplift.qini_area(share, gain), 1))

for name, score in d["scores"].items():                # the curve at the budget is the budget's gain
    gain_at, _, _ = uplift.budget_gain(score, t, y, budget)
    assert abs(curves[name][1][budget] - gain_at) < 1e-6, name
report.show("ranking by the true effect (simulator), Qini curve at the budget, orders gained on the test's outcomes",
            report.fixed(curves["true effect (simulator)"][1][budget], 0))

# scikit-uplift takes a binary outcome only: a user ordered at least once in the 8 weeks. uplift.binary_qini checks the
# hand curve against scikit-uplift's ratio, on its scale and tie convention.
yb = (y > 0).astype(float)
report.show("binary outcome, ordered at least once in the 8 weeks, share of users", report.fixed(yb.mean(), 3))
for name in ("DR-learner", "pre-period orders"):
    hand, library = uplift.binary_qini(d["scores"][name], t, yb)
    report.show(f"binary Qini ratio by hand, {name}", f"{hand:.2g}")        # two significant figures: a ratio near zero
    report.show(f"binary Qini ratio, scikit-uplift qini_auc_score, {name}", f"{library:.2g}")

save(uplift.plot_qini(curves), "qini-curves")
```

Output:

```text
test users (n): 60,000
offered share of the test: 0.500
Qini area, S-learner, orders: 779.1
Qini area, T-learner, orders: 317.2
Qini area, X-learner, orders: 633.8
Qini area, DR-learner, orders: 616.0
Qini area, R-learner, orders: 481.9
Qini area, pre-period orders, orders: 202.3
Qini area, true effect (simulator), orders: 500.2
ranking by the true effect (simulator), Qini curve at the budget, orders gained on the test's outcomes: 1905
binary outcome, ordered at least once in the 8 weeks, share of users: 0.583
binary Qini ratio by hand, DR-learner: 0.0013
binary Qini ratio, scikit-uplift qini_auc_score, DR-learner: 0.0013
binary Qini ratio by hand, pre-period orders: -0.0031
binary Qini ratio, scikit-uplift qini_auc_score, pre-period orders: -0.0031
figure: figures/qini-curves.svg
```

Figure 5.1 draws the curves, one line style per ranking, with the true-effect curve dashed as the reference. The value at 20% on each curve is that ranking's [gain at the budget](#offering-to-twenty-percent), which the budget section below computes. On the test's outcomes, the true-effect ranking reaches 1905 orders at 20%. The simulator's noiseless value for the same ranking is 1793 orders, in the budget section. The Qini areas, in orders, are in the table below.

| Ranking | Qini area (orders) |
| --- | --- |
| X-learner | 633.8 |
| R-learner | 481.9 |
| S-learner | 779.1 |
| DR-learner | 616.0 |
| T-learner | 317.2 |
| Pre-period orders | 202.3 |
| True effect (simulator) | 500.2 |

Every ranking's area is above the random line's, which is zero by definition. The true-effect ranking's area falls among the learners' areas, so the figure does not separate them. No ranking chosen independently of the test's outcomes can, in expectation, have a larger area than the true-effect ranking. Three learners' areas exceed the truth's: S, X and DR. The output prints no sampling error for an area, so this sample cannot say how much of each excess is noise. The normalised ratio on the binary outcome is near zero for the DR-learner, at 0.0013, and for the pre-period rule, at -0.0031. Neither is a measure of quality, and we do not quote them as one.

## Offering to twenty percent {#offering-to-twenty-percent}

The Qini curve of [the uplift section](#uplift-on-the-discount-offer) gives each ranking a value at every share. This section turns one of those values into a decision.

A budget turns a ranking into a decision. The budget here is the top 20% of the test users, 12,000 users. In this book, the **gain at the budget** is the total extra outcome from treating only as many people as the budget allows, those that a ranking puts first, compared with treating none of them. The test estimates it as the budget times the difference in mean orders between the offered and held-out users among the users that the ranking picks, and that estimate is the curve's value at 20% on the scale above. Its standard error comes from the two groups' sample variances. Its estimand is the mean effect among the users the ranking offers to, scaled by the budget. The gap between that mean and the offer's ITT is what a targeting rule can gain over offering to everyone, so the tables below set the two side by side.

Example `offer-budget` (Python 3.13.16 · dowhy 0.14 · econml 0.17.1 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Orders gained by offering the discount to 20% of the test users, under each ranking, under a random fifth and under the
simulator's true effect. A ranking's gain is the budget times the offered-minus-held-out difference among the users it
picks, with its standard error. The baseline is a random fifth of the test, which needs no model. Each ranking's gain is
also set against the baseline's and the pre-period rule's with a paired bootstrap over test users (B = 500, the book's
draws, from one named stream): every draw recomputes all the gains in one resample, so the differences share their users.
The lines show the picks' true gains beside the estimates; the paired lines show which differences the test can separate
from zero."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, uplift, world

B = 500
w_sc = world.scenario("pass-discount-offer")
d = uplift.offer_test()
t, y = d["treated"], d["y"]
eff = w_sc.planted["effect"][w_sc.observed["group"] == "test"]   # the simulator's per-user effect: printed beside the estimates only
budget = int(round(0.20 * len(y)))                  # 20% of the test users: 12,000 of 60,000
report.show("users in the test (n)", report.count(len(y)))
report.show("users the budget offers to (n)", report.count(budget))
report.show("true effect (simulator), ATE of the offer over all test users, orders per user", report.fixed(eff.mean(), 3))

rand_gain, rand_se = uplift.random_fifth_gain(t, y, budget)
report.show("offering to a random 20%, orders gained at the budget, estimated", uplift.gain_text(rand_gain, rand_se))
report.show("offering to a random 20%, orders gained at the budget, true effect (simulator)",
            report.fixed(budget * eff.mean(), 0))

truth_pick = np.argsort(-eff, kind="stable")[:budget]
report.show("true effect (simulator), orders gained at the budget under the truth",
            report.fixed(eff[truth_pick].sum(), 0))
orders = {name: np.argsort(-np.asarray(s, dtype=float), kind="stable") for name, s in d["scores"].items()}
for name, score in d["scores"].items():
    gain, se, pick = uplift.budget_gain(score, t, y, budget)
    report.show(f"{name}, orders gained at the budget under this ranking, estimated", uplift.gain_text(gain, se))
    report.show(f"{name}, true effect (simulator), orders gained at the budget under this ranking",
                report.fixed(budget * eff[pick].mean(), 0))
    report.show(f"{name}, true effect (simulator) among the users it offers to, orders per user",
                report.fixed(eff[pick].mean(), 3))
    report.show(f"{name}, overlap with the users the truth offers to (share of the budget)",
                report.percent(np.isin(pick, truth_pick).mean()))

point, draws = uplift.paired_bootstrap(orders, t, y, budget, B, world.stream("analysis/offer-budget/bootstrap"))
for name in orders:
    if name != "pre-period orders":                 # the rule is one candidate, so it is set against the baseline and the rule's own line is 0
        report.show(f"{name}, estimated gain minus the pre-period rule's, orders",
                    uplift.paired_text(point, draws, name, "pre-period orders"))
    report.show(f"{name}, estimated gain minus random 20%'s, orders", uplift.paired_text(point, draws, name, "random 20%"))
```

Output:

```text
users in the test (n): 60,000
users the budget offers to (n): 12,000
true effect (simulator), ATE of the offer over all test users, orders per user: 0.049
offering to a random 20%, orders gained at the budget, estimated: 926 (standard error 379)
offering to a random 20%, orders gained at the budget, true effect (simulator): 585
true effect (simulator), orders gained at the budget under the truth: 1793
S-learner, orders gained at the budget under this ranking, estimated: 1116 (standard error 971)
S-learner, true effect (simulator), orders gained at the budget under this ranking: 815
S-learner, true effect (simulator) among the users it offers to, orders per user: 0.068
S-learner, overlap with the users the truth offers to (share of the budget): 29.1%
T-learner, orders gained at the budget under this ranking, estimated: 769 (standard error 1027)
T-learner, true effect (simulator), orders gained at the budget under this ranking: 799
T-learner, true effect (simulator) among the users it offers to, orders per user: 0.067
T-learner, overlap with the users the truth offers to (share of the budget): 29.2%
X-learner, orders gained at the budget under this ranking, estimated: 1945 (standard error 1012)
X-learner, true effect (simulator), orders gained at the budget under this ranking: 798
X-learner, true effect (simulator) among the users it offers to, orders per user: 0.066
X-learner, overlap with the users the truth offers to (share of the budget): 28.8%
DR-learner, orders gained at the budget under this ranking, estimated: 2128 (standard error 1031)
DR-learner, true effect (simulator), orders gained at the budget under this ranking: 790
DR-learner, true effect (simulator) among the users it offers to, orders per user: 0.066
DR-learner, overlap with the users the truth offers to (share of the budget): 28.8%
R-learner, orders gained at the budget under this ranking, estimated: 2175 (standard error 1021)
R-learner, true effect (simulator), orders gained at the budget under this ranking: 788
R-learner, true effect (simulator) among the users it offers to, orders per user: 0.066
R-learner, overlap with the users the truth offers to (share of the budget): 28.4%
pre-period orders, orders gained at the budget under this ranking, estimated: 1433 (standard error 1220)
pre-period orders, true effect (simulator), orders gained at the budget under this ranking: 567
pre-period orders, true effect (simulator) among the users it offers to, orders per user: 0.047
pre-period orders, overlap with the users the truth offers to (share of the budget): 23.6%
S-learner, estimated gain minus the pre-period rule's, orders: -317 (paired standard error 1225)
S-learner, estimated gain minus random 20%'s, orders: 190 (paired standard error 791)
T-learner, estimated gain minus the pre-period rule's, orders: -664 (paired standard error 1173)
T-learner, estimated gain minus random 20%'s, orders: -157 (paired standard error 877)
X-learner, estimated gain minus the pre-period rule's, orders: 511 (paired standard error 1218)
X-learner, estimated gain minus random 20%'s, orders: 1019 (paired standard error 869)
DR-learner, estimated gain minus the pre-period rule's, orders: 695 (paired standard error 1162)
DR-learner, estimated gain minus random 20%'s, orders: 1202 (paired standard error 822)
R-learner, estimated gain minus the pre-period rule's, orders: 741 (paired standard error 1179)
R-learner, estimated gain minus random 20%'s, orders: 1249 (paired standard error 830)
pre-period orders, estimated gain minus random 20%'s, orders: 507 (paired standard error 1013)
```

The simulator gives the gain at the budget under the truth as 1793 orders. The table sets each ranking's estimated gain beside its true gain, and its paired difference from the baseline. The baseline is a random 20% of the test users, whose gain the test estimates with no model. A paired difference is the ranking's gain minus the baseline's, with both recomputed on each resample of the test users, so the users they share cancel out of the error.

| Ranking | Estimated gain (SE) | True gain at the budget | Over random 20% (paired SE) |
| --- | --- | --- | --- |
| Random 20% (baseline) | 926 (standard error 379) | 585 | — |
| S-learner | 1116 (standard error 971) | 815 | 190 (paired standard error 791) |
| T-learner | 769 (standard error 1027) | 799 | -157 (paired standard error 877) |
| X-learner | 1945 (standard error 1012) | 798 | 1019 (paired standard error 869) |
| DR-learner | 2128 (standard error 1031) | 790 | 1202 (paired standard error 822) |
| R-learner | 2175 (standard error 1021) | 788 | 1249 (paired standard error 830) |
| Pre-period orders | 1433 (standard error 1220) | 567 | 507 (paired standard error 1013) |
| True effect (simulator) | — | 1793 | — |

No learner beats the baseline by two paired standard errors. The largest differences, for the DR-learner and the R-learner, fall short of that. The pre-period rule's difference is smaller still. Each estimate also lies within about a standard error of its own true gain, the largest deviations for the DR- and R-learners. That is what an unbiased but noisy test looks like on one sample.

The learners' picks have a true mean effect between 0.066 and 0.068 orders per user, a little above the offer's ITT of 0.049. The pre-period picks sit at 0.047, which is no better than offering at random. On this sample the gap between the picks and the ITT is narrow.

On the truth, the learners' picks gain between 788 and 815 orders, against 1793 for the truth's own picks. So the learners capture under half of what the truth could.

Every ranking overlaps the truth's picks more than chance would give, and chance is 20%. The S-learner's picks overlap by 29.1%, the DR-learner's by 28.8%, and the pre-period rule's by 23.6%.

## Decisions on who gets it {#decisions-on-who-gets-it}

Without a truth, you can do three things with [the gains at 20%](#offering-to-twenty-percent). First, read each ranking's gain with its standard error, and never rank learners on one estimate. Second, compare each ranking with the baseline, a random fifth, using the paired difference, and ask whether that difference is larger than its error. Third, check a ranking on a fresh randomised group before acting on it, because each gain is only an estimate.

The baseline is a random fifth, because the test estimates its gain with no model. The pre-period rule is one more candidate, and it is not a safe default. Its picks' true mean sits at the offer's ITT, so in the simulator, history targets no better than random.

A test sized for the average effect is rarely sized to rank learners. The DR-learner's gain over random is 1202 (paired standard error 822), a difference the test cannot separate from zero, while the simulator puts the five learners' true gains between 788 and 815 orders. A planner who wants a ranking should size the test for the gain at the budget, and for the difference between two rankings, not for the average.

We recommend a random fifth as the baseline, and treating each learner's ranking, and the pre-period rule, as a candidate. The offer should switch only when a fresh randomised test, sized for the difference, shows a gain above the baseline's by more than its error. This test does not show that for any candidate, so it does not justify switching the offer to any of them. What else could change the answer is the question for [chapter 6](#a-household-nobody-logged).
