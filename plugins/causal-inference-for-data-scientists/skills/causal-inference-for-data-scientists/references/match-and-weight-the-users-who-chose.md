---
title: "Causal Inference for Data Scientists"
chapter: "Match and weight the users who chose"
chapter_id: match-and-weight-the-users-who-chose
book: causal-inference-for-data-scientists
edition: 2027.01.1
verified: 2027-01-01
edition_code: A1BQ-CVHM
canonical: https://rollingedition.com/causal-inference-for-data-scientists/match-and-weight-the-users-who-chose
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Match and weight the users who chose,” chapter 3 of Causal Inference for Data Scientists, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/causal-inference-for-data-scientists/match-and-weight-the-users-who-chose. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Match and weight the users who chose

By the end of this chapter you can check whether buyers and other users overlap, and whether weighting makes them alike, then estimate the average treatment effect on the treated (ATT) and the average treatment effect (ATE) by matching or weighting, each with a bootstrap interval. The problem is the one the [naive difference](#the-naive-difference) showed, and that [the gap before the pass](#the-gap-before-the-pass) measured: the buyers were not like the rest before week 0. So this chapter does not compare the buyers with everyone. It compares each buyer with users who had a similar chance of buying the pass.

## The choice model by hand {#the-choice-model-by-hand}

A **propensity score** is the probability that a person gets the treatment, given what's known about them beforehand. Matching or weighting people by it can balance the treated and untreated groups on those known characteristics, though not on anything unmeasured. Here it is the probability that a user buys the pass, given the covariates. [Matching](#matching-for-the-att) pairs each buyer with the non-buyer whose score is nearest, and weighting counts each user by a function of the score. So the score comes first, and this section fits it by hand.

The choice model uses all seven covariates of the adjustment set that [chapter 2](#the-backdoor-criterion) sets out: pre-period orders, log basket, new, office, the two platform indicators, and zone. City is in the set too, but it enters through the zones, since each zone lies in one city and city indicators would be collinear with the zone indicators. [Chapter 1](#one-adjustment-for-history) adjusted for three of them, pre-period orders, city and platform, and left four out. The model holds one indicator for each zone except a reference zone. The zone terms are fixed effects, one coefficient per zone, not a random effect with a fitted variance.

Reading the score as a probability of choice relies on exchangeability given covariates, as [chapter 2](#the-assumptions-behind-an-estimate) sets out.

The model is logistic regression, and the example fits it by Newton's method: a few steps of an update that moves the coefficients toward the maximum of the likelihood, stopping when the change is negligible. It converges in 8 steps. The same model fitted by scikit-learn 1.9.1, with `solver="newton-cholesky"` and no penalty, gives the same coefficients. The largest difference between the two sets of coefficients is 0.000, so the score is one thing that two fits agree on, not a property of one library.

Example `propensity-by-hand` (Python 3.13.16 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""The choice model fitted by hand, Newton's method in numpy, then by scikit-learn with no penalty. The point the prose
draws from it: the two fits give the same coefficients (the printed ones agree to three decimals), so the propensity
score is one well-defined object, not a property of the library that fits it."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np
from sklearn.linear_model import LogisticRegression

from lib import report, world
from lib.propensity import choice_design, logit_newton, propensity_scores

logs = world.scenario("delivery-pass").observed
X, names = choice_design(logs)            # intercept, the pre-period covariates, platform, then zone indicators
t = logs["pass"].astype(bool)             # the pass bought at week 0

# by hand: Newton's method on the log-likelihood, from zero
beta, steps = logit_newton(X, t.astype(float))
score, _ = propensity_scores(X, t)

# scikit-learn with no penalty (its default is an L2 penalty, which would shrink the coefficients); fit on the same X
# with no intercept added, since X already has one
# its Newton solver (solver="newton-cholesky") is the same method, so the two fits agree to rounding error
sk = LogisticRegression(penalty=None, fit_intercept=False, solver="newton-cholesky", tol=1e-10,
                        max_iter=100).fit(X, t)
assert np.allclose(beta, sk.coef_[0], rtol=0, atol=1e-8), "by-hand coefficients differ from scikit-learn's"
assert np.allclose(score, sk.predict_proba(X)[:, 1], rtol=0, atol=1e-8), "by-hand scores differ from scikit-learn's"

report.show("covariates in the choice model", f"{len(names) - 1} plus an intercept (zone indicators stand in for city)")
report.show("users, buyers and others", f"{report.count(len(t))}, {report.count(t.sum())}, {report.count((~t).sum())}")
report.show("Newton steps to converge", str(steps))
for j in range(7):                         # the intercept and the six covariates before the zone indicators
    report.show(f"coefficient, {names[j]}: by hand | scikit-learn",
                f"{report.fixed(beta[j], 3)} | {report.fixed(sk.coef_[0][j], 3)}")
report.show("largest absolute difference, all coefficients",
            report.fixed(np.max(np.abs(beta - sk.coef_[0])), 3))
report.show("score, 1st, 50th and 99th percentile of users",
            " | ".join(report.fixed(q, 3) for q in np.quantile(score, [0.01, 0.5, 0.99])))
```

Output:

```text
covariates in the choice model: 53 plus an intercept (zone indicators stand in for city)
users, buyers and others: 20,000, 5,467, 14,533
Newton steps to converge: 8
coefficient, intercept: by hand | scikit-learn: -12.662 | -12.662
coefficient, pre_orders: by hand | scikit-learn: 0.031 | 0.031
coefficient, log_basket: by hand | scikit-learn: 1.681 | 1.681
coefficient, new: by hand | scikit-learn: -1.113 | -1.113
coefficient, office: by hand | scikit-learn: -3.150 | -3.150
coefficient, Android: by hand | scikit-learn: -0.332 | -0.332
coefficient, web: by hand | scikit-learn: -0.851 | -0.851
largest absolute difference, all coefficients: 0.000
score, 1st, 50th and 99th percentile of users: 0.013 | 0.215 | 0.815
```

The score is a probability. A weight built from it needs a calibrated score: among users given a score of p, about a share p should buy. [Machine Learning with Tabular Data](https://rollingedition.com/concepts/model-evaluation/calibrated) defines that property. Calibration is needed but not enough: a constant score at the buyers' share is calibrated and useless as a weight. If the score is miscalibrated, each weight is one over the wrong probability, and the weighted groups stand for the wrong population. This chapter's examples do not print a calibration table, so the checks below test the weights through balance, not through calibration.

## Overlap and trimming {#overlap-and-trimming}

**Overlap**, in causal inference, is the presence of both treated and untreated units with the same measured characteristics. Where it's missing there is no one comparable, so an estimate of the effect there has to extrapolate from units that differ. Here it is measured as the range of scores where buyers and other users both occur. The check takes that range over the scores, because the score summarises the covariates, and it is coarse: a gap inside the range does not show. Positivity, which [chapter 2](#the-assumptions-behind-an-estimate) sets out, is an assumption that this section checks on the scores. The data hold only the choices that were made, so positivity cannot be proved from them.

The two groups overlap between 0.008 to 0.880. Outside that range, 27 buyers have a score higher than any non-buyer's, and 68 non-buyers have a score lower than any buyer's. A buyer above the overlap has no comparable non-buyer, and a non-buyer below it has no comparable buyer. Every buyer inside the range has non-buyers with similar scores. The estimates still keep every buyer: the buyers above the overlap are matched to the highest-scoring non-buyer, and so lean on it.

The ATE needs more. It needs a buyer like each user, including the users with low scores, and no buyer is like some of them. The ATT needs a non-buyer like each buyer; the ATE needs a buyer like each user. So the corner of low-score users hurts the ATE and barely touches the ATT. In this simulated world that corner is new users with few orders before week 0. The usual remedy is trimming: drop the users whose scores fall outside a range. [Imbens and Xu (2025)](https://doi.org/10.1257/jep.20251440) describe the rule that Crump, Hotz, Imbens and Mitnik (2009) proposed. It selects the subsample that minimises the variance of the average effect over the users kept, and it trims the users with scores outside 0.1 to 0.9. The chapter uses that rule.

Example `overlap` (Python 3.13.16 · dowhy 0.14 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Overlap of the propensity scores, the users with no counterpart in the other group, and what trimming to [0.1, 0.9]
keeps. The point the prose draws from it: the corner of low scores (new users who rarely buy) has buyers' counterparts
only thinly, so trimming it is the cost the ATE pays: the true ATE over the users kept is 0.244, against 0.237 over all
users, while the ATT over the buyers kept barely moves."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

from lib import report
from lib.choice import fitted_pass_choice
from lib.figures import save
from lib.propensity import overlap_summary, plot_overlap

TRIM_LO, TRIM_HI = 0.1, 0.9   # the rule Crump, Hotz, Imbens and Mitnik (2009) propose, as Imbens and Xu (2025) state it

pc = fitted_pass_choice()
t = pc.treated
effect = pc.scenario.planted["effect"]        # the simulator's per-user effect: read for the truth lines only
s = overlap_summary(pc.score, t, TRIM_LO, TRIM_HI)   # who has a counterpart, and who trimming drops
assert s["buyers_above"] > 0 and s["others_below"] > 0, "expected some users outside the overlap"

report.show("overlap of the scores, both groups", f"{report.fixed(s['lo'], 3)} to {report.fixed(s['hi'], 3)}")
report.show("buyers above the overlap (no control with a score that high)", report.count(s["buyers_above"]))
report.show("others below the overlap (no buyer with a score that low)", report.count(s["others_below"]))
report.show(f"trimmed to scores in [{TRIM_LO}, {TRIM_HI}]: users dropped",
            f"{report.count(s['dropped'])} ({report.percent(s['dropped_share'])} of users)")
report.show("buyers dropped by the trim", report.count(s["buyers_dropped"]))
report.show("others dropped by the trim", report.count(s["others_dropped"]))
report.show(f"buyers with a score below {TRIM_LO}", report.count(s["buyers_low"]))
report.show(f"others with a score below {TRIM_LO}", report.count(s["others_low"]))
kept = s["kept"]
report.show("true effect (simulator), ATE over all users, orders per user", report.fixed(effect.mean(), 3))
report.show("true effect (simulator), ATE over the users kept after trimming, orders per user",
            report.fixed(effect[kept].mean(), 3))
report.show("true effect (simulator), ATT over the buyers kept after trimming, orders per user",
            report.fixed(effect[kept & t].mean(), 3))
report.show("true effect (simulator), ATT over all buyers, orders per user",
            report.fixed(pc.scenario.truth["ATT"], 3))

save(plot_overlap(pc.score, t, TRIM_LO, TRIM_HI), "overlap-of-scores")
```

Output:

```text
overlap of the scores, both groups: 0.008 to 0.880
buyers above the overlap (no control with a score that high): 27
others below the overlap (no buyer with a score that low): 68
trimmed to scores in [0.1, 0.9]: users dropped: 4,957 (24.8% of users)
buyers dropped by the trim: 279
others dropped by the trim: 4,678
buyers with a score below 0.1: 272
others with a score below 0.1: 4,678
true effect (simulator), ATE over all users, orders per user: 0.237
true effect (simulator), ATE over the users kept after trimming, orders per user: 0.244
true effect (simulator), ATT over the buyers kept after trimming, orders per user: 0.243
true effect (simulator), ATT over all buyers, orders per user: 0.245
figure: figures/overlap-of-scores.svg
```

Trimming changes the population that the estimate describes, and the estimand has to say so. The ATE over the users kept is a new estimand, which this chapter calls the trimmed ATE. Its simulator truth is 0.244 orders per user, against 0.237 for every user. The trimmed ATT, over the buyers kept, is a different question again, and it needs its own truth.

In this world the two untrimmed truths are close: the ATT over the buyers is 0.245, and the ATE over every user is 0.237. The closeness is the simulator's design: buying barely follows each user's effect, although the effect varies a great deal across users. A gap that small is smaller than any interval that this chapter prints, so no estimate here can order the two reliably. The two averages still differ in principle, because they cover different groups of users, and the simulator gives those groups different effects.

*Figure 3.1. The propensity score for buyers and other users, with the trimming bounds at 0.1 and 0.9.*

![Two overlaid histograms of the propensity score, one for users who bought the pass and one for those who did not, with dashed vertical lines at 0.1 and 0.9 marking the trimming bounds](https://rollingedition.ai/books/causal-inference-for-data-scientists/2027.01.1/figures/overlap-of-scores.svg)

Figure 3.1 overlays the two groups' score histograms, buyers in the accent colour and other users in grey. The dashed lines mark the trimming bounds at 0.1 and 0.9, and the users outside them are the ones the trim drops. Almost all of the low-score users are non-buyers: 4,678 non-buyers have a score below 0.1, against 272 buyers. The trim drops 4,678 non-buyers and 279 buyers, so nearly all of the dropped users are non-buyers in the low-score corner.

## Balance before and after {#balance-before-and-after}

Overlap says whether comparable users exist. Balance says whether, once weighted, the groups are alike on each covariate. Two sets of weights are checked here: the ATT weights make the non-buyers look like the buyers, and the ATE weights make both groups look like all users. [The weights section](#weights-for-the-ate) defines both.

The check gives each covariate one number before weighting and one after. The **standardised mean difference** is the gap between two groups' averages on a variable, divided by the variable's standard deviation, pooled over the two groups. Having no units, it can be compared across variables, and it's used to check whether groups are alike. After weighting, the averages are weighted ones, but the standard deviation stays the one without weights, so the values before and after share one scale. A difference of zero means the groups have the same mean. No threshold is agreed, but a standardised difference below 0.1 has been taken to indicate a negligible difference (Austin 2011, [in the *Multivariate Behavioral Research* paper](https://doi.org/10.1080/00273171.2011.568786), citing Normand et al. 2001). This chapter prints the values and does not judge them against that line.

Weighting removes the covariate gaps, but the ATE weights leave the zones less balanced than the ATT weights do. Before weighting, the log basket is furthest from balance, at 0.420. After the ATT weights, the largest difference over the zone indicators is 0.018; after the ATE weights it is 0.069. The ATE weights give large weight to the users with low scores, which the ATT weights give little, so they can leave a zone less balanced.

Example `balance-table` (Python 3.13.16 · dowhy 0.14 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Standardised mean differences of the adjustment set before weighting, after the ATT weights and after the ATE weights.
The point the prose draws from it: weighting by the score removes the covariate gaps (every value is inside 0.1 after
weighting, against a basket gap of 0.42 before), and it does so for all 48 zones, not only the cities."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report
from lib.choice import fitted_pass_choice
from lib.propensity import ate_weights, att_weights, standardised_mean_difference

pc = fitted_pass_choice()
logs, t, score = pc.logs, pc.treated, pc.score
w_att = att_weights(score, t)              # the controls reweighted to look like the buyers
w_ate = ate_weights(score, t)              # stabilised: buyers and others both reweighted toward everyone

# the covariates by name: continuous, then the indicators (city and zone are read from the same columns)
covariates = {
    "pre-period orders": logs["pre_orders"].astype(float),
    "log basket": logs["log_basket"].astype(float),
    "new": logs["new"].astype(float),
    "office": logs["office"].astype(float),
    "city Harbour": (logs["city"] == 1).astype(float),
    "city Hill": (logs["city"] == 2).astype(float),
    "platform Android": (logs["platform"] == 1).astype(float),
    "platform web": (logs["platform"] == 2).astype(float),
}
report.show("standardised mean difference: before | after ATT weights | after ATE weights", "")
def row(x):
    """The three standardised differences for one covariate: before, after ATT weights, after ATE weights."""
    return (standardised_mean_difference(x, t), standardised_mean_difference(x, t, weights=w_att),
            standardised_mean_difference(x, t, weights=w_ate))

rows = {name: row(x) for name, x in covariates.items()}
for name in sorted(rows):                                  # sorted by name, so the table is stable
    report.show(f"  {name}", " | ".join(report.fixed(v, 3) for v in rows[name]))

# the 48 zone indicators, summarised by the largest absolute difference (48 rows would hide the point)
zones, zone_code = np.unique(logs["zone"], return_inverse=True)
zone_rows = [row((zone_code == k).astype(float)) for k in range(len(zones))]
zone_before, zone_att, zone_ate = ([abs(r[j]) for r in zone_rows] for j in range(3))
report.show("zones", report.count(len(zones)))
report.show("log basket, standardised difference before weighting", report.fixed(rows["log basket"][0], 3))
report.show("largest absolute difference over zone indicators, before weighting", report.fixed(max(zone_before), 3))
report.show("largest absolute difference over zone indicators, after ATT weights", report.fixed(max(zone_att), 3))
report.show("largest absolute difference over zone indicators, after ATE weights", report.fixed(max(zone_ate), 3))

# the 0.1 convention (Austin 2011, citing Normand et al. 2001): no agreed threshold, so the count is printed, not judged
after_att = [abs(r[1]) for r in rows.values()] + zone_att
report.show("covariates and zone indicators with an absolute difference under 0.1, after ATT weights",
            f"{sum(v < 0.1 for v in after_att)} of {len(after_att)}")
assert max(after_att) < 0.1, "after the ATT weights, balance should be inside 0.1"
```

Output:

```text
standardised mean difference: before | after ATT weights | after ATE weights:
  city Harbour: -0.057 | 0.012 | -0.002
  city Hill: 0.078 | -0.003 | -0.005
  log basket: 0.420 | 0.012 | -0.013
  new: -0.319 | 0.001 | -0.002
  office: 0.018 | 0.013 | -0.003
  platform Android: -0.080 | 0.002 | -0.019
  platform web: -0.154 | 0.007 | 0.007
  pre-period orders: 0.174 | -0.016 | 0.004
zones: 48
log basket, standardised difference before weighting: 0.420
largest absolute difference over zone indicators, before weighting: 0.254
largest absolute difference over zone indicators, after ATT weights: 0.018
largest absolute difference over zone indicators, after ATE weights: 0.069
covariates and zone indicators with an absolute difference under 0.1, after ATT weights: 56 of 56
```

The example counts the covariates and zone indicators under 0.1 after the ATT weights: 56 of 56, and it asserts that every one is under 0.1.

**Working rule:** Before you read a weighted estimate, print the standardised difference of each covariate and each zone indicator, before and after weighting. A value above 0.1 after weighting is a reason to look at the weights. A value under 0.1 is not a pass.

## Matching for the ATT {#matching-for-the-att}

Nearest-neighbour matching is a way to estimate a treatment's effect without an experiment. Each treated person is paired with the most similar untreated one, often by propensity score (the estimated chance of being treated), and their outcomes are compared. Differences between them that weren't measured can still bias the result. Here each buyer is paired with the non-buyer whose score is closest. The estimate of the ATT is the mean of the buyers' orders minus the mean of their matched non-buyers' orders. Matching can be done with replacement, so a non-buyer can serve more than one buyer, or without it, so each non-buyer is used once. Without replacement, the buyers are matched in the order in which they are listed, and each takes the nearest non-buyer still free. The two give different answers on the same sample, and the example prints both.

Before you run it, predict: if each buyer is matched to the nearest non-buyer on the score, will the matched ATT land near the true ATT?

Example `match-for-att` (Python 3.13.16 · dowhy 0.14 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Nearest-neighbour matching on the estimated score, one control per buyer, with and without replacement, for the ATT.
The points the prose draws from it: on this sample the matched ATT with replacement lands far below the true ATT, and a
few controls serve many buyers. Matching without replacement, in the order the buyers are listed, leaves the buyers with
the highest scores far from any free non-buyer."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, world
from lib.bootstrap import bootstrap_interval
from lib.choice import fitted_pass_choice
from lib.propensity import match_with_replacement, match_without_replacement, matched_att

pc = fitted_pass_choice()
scenario, t, y, score = pc.scenario, pc.treated, pc.outcome, pc.score

# the matched estimates, on the book's score
att_with = matched_att(y, t, score, replace=True)        # a control may be the match of many buyers
att_without = matched_att(y, t, score, replace=False)   # each control matched at most once, in population order
report.show("matched ATT, nearest neighbour with replacement, orders per user", report.fixed(att_with, 3))
report.show("matched ATT, nearest neighbour without replacement, orders per user", report.fixed(att_without, 3))
report.show("buyers (n)", report.count(t.sum()))
report.show("true effect (simulator), ATT over the buyers, orders per user", report.fixed(scenario.truth["ATT"], 3))

# the interval: a percentile bootstrap over users (B = 500), reusing the fitted scores (not refitted in each draw), with
# matching redone within each resample; the stream is this example's own
def att_on(idx):
    return matched_att(y[idx], t[idx], score[idx], replace=True)

lo, hi = bootstrap_interval(att_on, len(y), world.stream("analysis/match-for-att/bootstrap"), B=500)
report.show("matched ATT, with replacement, interval", f"{report.fixed(att_with, 3)} {report.interval(lo, hi, 3)}")
report.show("interval method", "95% percentile bootstrap over users, B = 500; the scores are not refitted in each draw")
report.show("interval contains the true ATT (simulator)", "yes" if lo <= scenario.truth["ATT"] <= hi else "no")
report.show("distance from the true ATT, orders per user", report.fixed(att_with - scenario.truth["ATT"], 3))

# how concentrated the matches are: the most buyers that one control is matched to
pos = match_with_replacement(score[t], score[~t])
report.show("controls used as a match", report.count(len(np.unique(pos))))
report.show("most buyers matched to one control", report.count(np.bincount(pos).max()))

# why the two versions differ: how far each buyer's match lies in score, for all buyers and for the highest-scoring tenth
ctl = score[~t]
pos_without = match_without_replacement(score[t], ctl)    # buyers in list order, each control used once
gap_with = np.abs(score[t] - ctl[pos])
gap_without = np.abs(score[t] - ctl[pos_without])
assert np.isclose(y[t].mean() - y[~t][pos_without].mean(), att_without), "the gap calculation differs from matched_att"
top = score[t] >= np.quantile(score[t], 0.9)
report.show("buyers matched more than 0.05 away in score, with replacement", report.percent((gap_with > 0.05).mean()))
report.show("buyers matched more than 0.05 away in score, without replacement", report.percent((gap_without > 0.05).mean()))
report.show("mean score gap, highest tenth of buyers, with replacement", report.fixed(gap_with[top].mean(), 3))
report.show("mean score gap, highest tenth of buyers, without replacement", report.fixed(gap_without[top].mean(), 3))
report.show("distance from the true ATT without replacement, orders per user",
            report.fixed(att_without - scenario.truth["ATT"], 3))
```

Output:

```text
matched ATT, nearest neighbour with replacement, orders per user: 0.005
matched ATT, nearest neighbour without replacement, orders per user: 0.329
buyers (n): 5,467
true effect (simulator), ATT over the buyers, orders per user: 0.245
matched ATT, with replacement, interval: 0.005 [-0.162, 0.301]
interval method: 95% percentile bootstrap over users, B = 500; the scores are not refitted in each draw
interval contains the true ATT (simulator): yes
distance from the true ATT, orders per user: -0.240
controls used as a match: 3,335
most buyers matched to one control: 27
buyers matched more than 0.05 away in score, with replacement: 0.1%
buyers matched more than 0.05 away in score, without replacement: 26.8%
mean score gap, highest tenth of buyers, with replacement: 0.002
mean score gap, highest tenth of buyers, without replacement: 0.241
distance from the true ATT without replacement, orders per user: 0.084
```

On this sample it does not. The matched ATT with replacement is 0.005 orders per user, against a truth of 0.245 over the 5,467 buyers: a difference of -0.240 orders per user. One sample cannot say whether a miss of that size is bias or chance, because an estimator can land that far off and still be unbiased.

Without replacement, the matched ATT is 0.329, which sits 0.084 above the truth on this sample. The next paragraph shows where the matches go wrong.

Without replacement, the matches are poor where non-buyers are scarce. The buyers are matched in list order, and each takes the nearest non-buyer still free, so the buyers with the highest scores, which have few non-buyers near them, end up with matches far away. 26.8% of buyers are matched more than 0.05 away in score, against 0.1% with replacement. For the highest-scoring tenth of buyers the mean gap is 0.241, against 0.002.

The matching leans on few non-buyers. 3,335 non-buyers were used as a match, and the most-used one serves 27 buyers. An estimate that depends on so few matches moves a lot from sample to sample.

The matched ATT with replacement comes with a 95% percentile bootstrap over users, as [intervals by bootstrap](#intervals-by-bootstrap) sets out: 0.005 [-0.162, 0.301] orders per user. That interval contains the truth on this sample, and the example prints that too. But it is not a guarantee. The bootstrap is not valid for nearest-neighbour matching with a fixed number of matches, as [Abadie and Imbens (2008)](https://doi.org/10.3982/ECTA6474), on the failure of the bootstrap for matching estimators, show: the bootstrap variance diverges from the true variance. So this interval has no guaranteed coverage, and that it contains the truth here is one sample's result.

The weights below answer the same ATT question without matching, and on this sample they do not agree with the matches.

## Weights for the ATE {#weights-for-the-ate}

Inverse probability weighting (IPW) is a way to estimate a treatment's effect without an experiment. Each person is weighted by one over the probability of the treatment they got, given their measured characteristics, so that the treated and untreated groups become comparable on those characteristics. Here the probability comes from the score. For the ATE, a buyer gets the weight one over the score, and a non-buyer gets one over one minus the score, so each group stands for the whole population. For the ATT, buyers keep weight one, and non-buyers get the score over one minus the score, so the non-buyers stand for the buyers.

The code applies one refinement and one rescaling from [Hernán and Robins](https://miguelhernan.org/whatifbook), in their book *Causal Inference: What If*. The refinement is stabilisation, in section 12.3: the numerator of each weight is the overall share of the group, so the weights have mean one and a narrower range. The rescaling is normalisation, the Hájek form: the estimate divides the weighted sum of outcomes by the sum of the weights. Stabilisation changes the weights but not this estimate. The Hájek form divides by each group's weight sum, so a factor that is constant within a group cancels. Stabilisation still matters for an unnormalised estimator, and for reading the size of the weights.

Example `weight-for-ate` (Python 3.13.16 · dowhy 0.14 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Inverse probability weights for the ATE, stabilised and normalised, with a bootstrap interval, the largest weights of
each kind, what clipping at 0.05 and 0.95 costs, and the ATE and ATT over the users kept after trimming to [0.1, 0.9].
The point the prose draws from it: the ATE weights are large where buyers are rare, so the ATE is the estimate the
corner of low scores pushes around. Its largest weight (on a buyer with a score near zero) is several times the ATT's
largest (on a control with a score near one); the two truths are close (0.237 and 0.245), so the gap between the
estimates is noise and overlap, not the difference between the estimands."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, world
from lib.bootstrap import bootstrap_interval
from lib.choice import fitted_pass_choice
from lib.propensity import ate_weights, att_weights, clip_scores, trim_mask, weighted_difference

pc = fitted_pass_choice()
scenario, t, y, score = pc.scenario, pc.treated, pc.outcome, pc.score
effect = scenario.planted["effect"]        # the simulator's per-user effect: read for the truth lines only

# the ATE: stabilised, normalised weights over every user
w_ate = ate_weights(score, t)
ate = weighted_difference(y, t, w_ate)
lo, hi = bootstrap_interval(lambda idx: weighted_difference(y[idx], t[idx], ate_weights(score[idx], t[idx])),
                            len(y), world.stream("analysis/weight-for-ate/bootstrap"), B=500)
report.show("IPW ATE, stabilised and normalised, orders per user", f"{report.fixed(ate, 3)} {report.interval(lo, hi, 3)}")
report.show("interval method", "95% percentile bootstrap over users, B = 500; the scores are not refitted in each draw")
report.show("true effect (simulator), ATE over all users, orders per user",
            report.fixed(scenario.truth["ATE"], 3))

# the largest weight of each kind, with the score it sits at
w_att = att_weights(score, t)
i_ate = int(np.argmax(w_ate))
i_att = int(np.argmax(np.where(t, 0.0, w_att)))   # the largest ATT weight, on a control (the buyers all weigh 1)
report.show("largest ATE weight (a buyer)", f"{report.fixed(w_ate[i_ate], 2)} at score {report.fixed(score[i_ate], 3)}")
report.show("largest ATT weight (a control)", f"{report.fixed(w_att[i_att], 2)} at score {report.fixed(score[i_att], 3)}")
assert t[i_ate] and not t[i_att], "the largest ATE weight should sit on a buyer, the largest ATT weight on a control"

# the ATT by weighting, for comparison: buyers keep weight 1, controls take score / (1 - score)
att_w = weighted_difference(y, t, w_att)
report.show("IPW ATT, controls weighted by score / (1 - score), orders per user", report.fixed(att_w, 3))
report.show("true effect (simulator), ATT over the buyers, orders per user", report.fixed(scenario.truth["ATT"], 3))

# what clipping costs: the score pulled into [0.05, 0.95] (DoWhy's default), every user kept
clipped = weighted_difference(y, t, ate_weights(clip_scores(score, 0.05, 0.95), t))
report.show("IPW ATE with scores clipped to [0.05, 0.95], orders per user", report.fixed(clipped, 3))
report.show("change from clipping, orders per user", report.fixed(clipped - ate, 3))

# trimming instead: drop users outside [0.1, 0.9], then the same ATE over the users kept
kept = trim_mask(score, 0.1, 0.9)
trimmed = weighted_difference(y[kept], t[kept], ate_weights(score[kept], t[kept]))
report.show("IPW ATE after trimming to [0.1, 0.9], users kept", report.count(kept.sum()))
report.show("IPW ATE after trimming, orders per user", report.fixed(trimmed, 3))
report.show("true effect (simulator), ATE over the users kept after trimming, orders per user",
            report.fixed(effect[kept].mean(), 3))
report.show("largest ATE weight after trimming", report.fixed(ate_weights(score[kept], t[kept]).max(), 2))
```

Output:

```text
IPW ATE, stabilised and normalised, orders per user: 0.260 [0.091, 0.432]
interval method: 95% percentile bootstrap over users, B = 500; the scores are not refitted in each draw
true effect (simulator), ATE over all users, orders per user: 0.237
largest ATE weight (a buyer): 34.83 at score 0.008
largest ATT weight (a control): 7.37 at score 0.880
IPW ATT, controls weighted by score / (1 - score), orders per user: 0.137
true effect (simulator), ATT over the buyers, orders per user: 0.245
IPW ATE with scores clipped to [0.05, 0.95], orders per user: 0.306
change from clipping, orders per user: 0.046
IPW ATE after trimming to [0.1, 0.9], users kept: 15,043
IPW ATE after trimming, orders per user: 0.149
true effect (simulator), ATE over the users kept after trimming, orders per user: 0.244
largest ATE weight after trimming: 5.48
```

The stabilised, normalised IPW estimate of the ATE is 0.260 [0.091, 0.432] orders per user, with its interval, against a truth of 0.237. The weights are large for a few users. The printed weights are stabilised: a buyer's ATE weight is the buyers' share of users over its score, not one over its score. So the buyers with the lowest scores carry the largest weights. They must stand for the low-score users, and few buyers have such scores. The largest ATE weight is 34.83 at score 0.008. The largest ATT weight, on a non-buyer, is 7.37 at score 0.880.

The ATT by IPW is 0.137 orders per user, against the ATT truth of 0.245. Matching and weighting give different ATT estimates on this sample. We do not pick the closer one, since one sample cannot show which estimator is closer in general.

Clipping caps each score at 0.05 and 0.95 before the weights are formed. No user is dropped, and the largest weights are limited. But clipping changes the weights of the users it caps, so the estimate is no longer the IPW estimate with the unclipped weights. Its output shows the cost on this sample. The clipped ATE is 0.306 orders per user, a change of 0.046 from the unclipped estimate. Against the ATE truth, the clipped estimate lies further away than the unclipped one, on this sample.

Trimming to 0.1 to 0.9 ([the rule](#overlap-and-trimming)) changes what is estimated. It keeps 15,043 users, and the estimand it targets, the trimmed ATE, has the truth 0.244 orders per user, against 0.237 for the untrimmed ATE. The estimand moves only a little.

The estimate moves further than that. The IPW ATE over the users kept is 0.149 orders per user, and it sits further from its own truth than the untrimmed estimate sits from its truth. That is sampling, not the change of estimand. The largest ATE weight falls to 5.48. Each estimate is read against the truth for the population that it targets.

Clipping and trimming move the ATE estimate by more than the two truths differ, so the choice between them matters as much as the estimator. The headline is the IPW ATE with no clipping and no trimming. The other two ATE estimates are the clipped and the trimmed ones, and each is read against its own truth.

## Intervals by bootstrap {#intervals-by-bootstrap}

Each interval in this chapter is a percentile bootstrap over users. Each draw takes users with replacement from a seeded generator, so each resample has as many users as the sample. It runs the estimator on the resample and records the estimate. It repeats this 500 times and takes the middle 95% of the 500 estimates as the interval. The seed is fixed, so the same sample gives the same interval on every run. The example prints the method on its own line, with the number of resamples and the note that the scores are not refitted.

The matching and weighting intervals hold the score fixed. Each draw re-matches or re-weights the resampled users, using the score fitted once on the full sample, so the interval treats the score as known. [Chapter 4](#double-machine-learning) reuses this bootstrap for its own estimates and says what that costs there.

We claim no coverage for the weighting intervals either, and the examples do not test coverage over repeated samples.

## Check the estimates with DoWhy {#check-the-estimates-with-dowhy}

DoWhy 0.14 has its own propensity score matching and propensity score weighting estimators. This check puts the book's score in DoWhy's `propensity_score` column, so DoWhy estimates the same quantities with its own code. It asserts agreement to 1e-9 for the four estimates that the two share.

Example `dowhy-agrees` (Python 3.13.16 · dowhy 0.14 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""DoWhy's propensity-score matching and weighting estimators, fed the book's own scores, beside the book's estimates.
The point the prose draws from it: the two libraries agree to the printed decimals once they are given the same score
and the same target. DoWhy's matching ATE matches each buyer to a non-buyer and each non-buyer to a buyer, so it is a
nearest-neighbour estimate of the ATE, and it differs from the book's IPW ATE because the estimator differs."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

from lib import report
from lib.choice import dowhy_model, fitted_pass_choice
from lib.propensity import att_weights, ate_weights, clip_scores, matched_att, weighted_difference

pc = fitted_pass_choice()
scenario, t, y, score = pc.scenario, pc.treated, pc.outcome, pc.score

# the book's estimates on the same score
book_match_att = matched_att(y, t, score, replace=True)
book_w_att = weighted_difference(y, t, att_weights(score, t))
book_w_ate = weighted_difference(y, t, ate_weights(score, t))
book_clipped = weighted_difference(y, t, ate_weights(clip_scores(score, 0.05, 0.95), t))

# DoWhy over the same rows, with the book's score in the column DoWhy reads
model, estimand = dowhy_model(pc)

def dowhy(method, target, **extra):
    """DoWhy's estimate for one method and target: target_units is an argument of estimate_effect, not of the method."""
    params = dict(propensity_score_column="propensity_score", **extra)
    return float(model.estimate_effect(estimand, method_name=method, target_units=target, method_params=params).value)

dw_match_att = dowhy("backdoor.propensity_score_matching", "att")
dw_match_ate = dowhy("backdoor.propensity_score_matching", "ate")
dw_w_att = dowhy("backdoor.propensity_score_weighting", "att", min_ps_score=0.0, max_ps_score=1.0)
dw_w_ate = dowhy("backdoor.propensity_score_weighting", "ate", min_ps_score=0.0, max_ps_score=1.0)
dw_clipped = dowhy("backdoor.propensity_score_weighting", "ate")   # DoWhy's own default: clip to [0.05, 0.95]

report.show("matching, ATT: book | DoWhy", f"{report.fixed(book_match_att, 3)} | {report.fixed(dw_match_att, 3)}")
report.show("weighting, ATT (unclipped): book | DoWhy", f"{report.fixed(book_w_att, 3)} | {report.fixed(dw_w_att, 3)}")
report.show("weighting, ATE (unclipped): book | DoWhy", f"{report.fixed(book_w_ate, 3)} | {report.fixed(dw_w_ate, 3)}")
report.show("weighting, ATE clipped to [0.05, 0.95]: book | DoWhy default",
            f"{report.fixed(book_clipped, 3)} | {report.fixed(dw_clipped, 3)}")
report.show("matching, DoWhy's ATE (the size-weighted ATT and ATC matches)",
            report.fixed(dw_match_ate, 3))
report.show("true effect (simulator), ATT over the buyers, orders per user", report.fixed(scenario.truth["ATT"], 3))
report.show("true effect (simulator), ATE over all users, orders per user", report.fixed(scenario.truth["ATE"], 3))

# agreement: the same definitions give the same numbers, to the precision of floating point
assert abs(book_match_att - dw_match_att) < 1e-9, "matching ATT differs from DoWhy's"
assert abs(book_w_att - dw_w_att) < 1e-9, "weighting ATT differs from DoWhy's"
assert abs(book_w_ate - dw_w_ate) < 1e-9, "weighting ATE differs from DoWhy's"
assert abs(book_clipped - dw_clipped) < 1e-9, "clipped weighting ATE differs from DoWhy's"
report.show("agreement, matching ATT and weighting ATT and ATE, to 1e-9", "yes")
```

Output:

```text
matching, ATT: book | DoWhy: 0.005 | 0.005
weighting, ATT (unclipped): book | DoWhy: 0.137 | 0.137
weighting, ATE (unclipped): book | DoWhy: 0.260 | 0.260
weighting, ATE clipped to [0.05, 0.95]: book | DoWhy default: 0.306 | 0.306
matching, DoWhy's ATE (the size-weighted ATT and ATC matches): 0.240
true effect (simulator), ATT over the buyers, orders per user: 0.245
true effect (simulator), ATE over all users, orders per user: 0.237
agreement, matching ATT and weighting ATT and ATE, to 1e-9: yes
```

The four estimates agree to 1e-9, and the example asserts it.

Two details matter when the estimates are compared. DoWhy's matching also returns an ATE, which it builds from two averages. It matches each buyer to a non-buyer, for the ATT, and each non-buyer to a buyer, for the ATC. The **ATC**, the average treatment effect on the untreated (the controls), is the mean effect that a treatment would have had on the units that didn't get it. It helps answer whether to extend the treatment to them. Here those units are the non-buyers. DoWhy then averages the two, weighted by group size. So its ATE is a nearest-neighbour matching estimate of the ATE. Set beside the ATE truth of 0.237, it gives 0.240. It differs from the book's IPW ATE of 0.260 [0.091, 0.432] because the estimator differs, not because the libraries disagree. The second detail is the target. DoWhy takes the target as the `target_units` argument of `estimate_effect`, not as a key of `method_params`. Given inside `method_params`, the argument is ignored, and matching returns DoWhy's default ATE, which looks like a disagreement with the book and is not one. Check the target before you read a mismatch.

## Decisions on overlap {#decisions-on-overlap}

- **Each estimand has its headline.** The ATE's headline is the stabilised, normalised IPW estimate. For the ATT the chapter prints a matched estimate and a weighted one, and it names neither as the headline.
- **The score is the choice model fitted to the adjustment set,** with zones as fixed effects, fitted by Newton's method and checked against scikit-learn.
- **Trimming uses 0.1 to 0.9,** the rule Imbens and Xu (2025) describe. The estimand after trimming is named the trimmed ATE or the trimmed ATT, with its own truth.
- **Clipping is reported, not used as the headline.** The ATE here is the stabilised, normalised IPW estimate with no clipping, and the clipped number sits beside it.
- **Every interval is a percentile bootstrap over users with 500 resamples, and the score is not refitted in each draw.**

Overlap settles which estimates can be made at all. Balance shows whether a weighted comparison has earned its estimate. The weights and the trim set the population that an estimate describes, and the printed truth for that population is the only fair reference.
