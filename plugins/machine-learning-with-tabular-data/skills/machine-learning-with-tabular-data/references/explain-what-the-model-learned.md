---
title: "Machine Learning with Tabular Data"
chapter: "Explain what the model learned"
chapter_id: explain-what-the-model-learned
book: machine-learning-with-tabular-data
edition: 2027.01.1
verified: 2027-01-01
edition_code: QJTE-BQA5
canonical: https://rollingedition.com/machine-learning-with-tabular-data/explain-what-the-model-learned
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Explain what the model learned,” chapter 9 of Machine Learning with Tabular Data, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/machine-learning-with-tabular-data/explain-what-the-model-learned. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Explain what the model learned

By the end of this chapter you can measure which columns a model relies on, see how that reliance changes on the later calls, say what one call's score is made of, and say what an explanation cannot tell you. You need the forward score, the within-month ROC AUC on the forward folds (9,249 calls), from the chapters before, and the logistic regression from [chapter 5](#a-linear-model-you-can-read), whose weights you already know how to read.

[Chapter 1](#rank-calls-what-goes-wrong) left one question open. The campaign team asks why the model put one call above another, and a reason that sounds right can still be wrong. A ranking gives the team the order of the calls and nothing about the reasons for it. This chapter measures which columns a ranking uses, on calls the model has not seen, and it reads each measurement as a statement about the model.

We explain two models. The first is the carried logistic regression, the model that [chapter 7's rule](#tune-what-goes-wrong) carried forward, which we build with `make_final_logistic()`. The second is `make_hgb()` on native categories, the first row of [chapter 6's library table](#four-libraries-same-folds), the boosting model whose parts cannot be read one by one. Explaining the readable model first lets us check each method against weights we already know, and then the same methods go onto the boosting model. Both models are uncalibrated. Their scores rank calls. [Chapter 8](#base-rate-moves) found that a calibrator fitted on earlier months failed on the later calls, so this chapter reads their probabilities as an order, not as rates.

## Permutation importance by hand {#permutation-importance-by-hand}

The ranking scores in the earlier chapters say how well a model orders the calls. They say nothing about which columns the order depends on, and the simplest way to ask is to break one column and see what the ranking loses.

**Permutation importance is a measure of how much a model relies on one column: shuffle that column's values across the rows and see how far the model's score drops.** A bigger drop means that the score depends more on that column. Here the rows are calls that the fitted model has not learned from. In the shuffle each call receives another call's value for that column, while every other column stays where it was. If the score falls, the model was using that column to rank. If it barely moves, the fitted model's ranking of these calls does not depend on the column. The same steps work for any model that scores calls.

In this chapter the drop is averaged over five shuffles. [Breiman's 2001 paper on random forests](https://www.stat.berkeley.edu/~breiman/randomforest2001.pdf) describes the idea for the held-out rows of each tree. This chapter uses it on a model that is already fitted, and the held-out calls must be ones the fit never saw. [scikit-learn's guide to permutation importance](https://scikit-learn.org/1.10/modules/permutation_importance.html) makes the same point: a column that matters on the training rows and not on held-out rows may mean the model has overfitted. The same guide explains why the importance that tree libraries compute from their own splits on the training rows can mislead, and this book does not use it.

Example `permutation-by-hand` (Python 3.13.16 · interpret-core 0.7.8 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Shuffle each column of two fitted models and measure the drop in ROC AUC on June 2009, and check the drops against scikit-learn.

The models are trained on the development calls before June 2009. June 2009 is one month, so the ROC AUC here is within
month. The check is the largest difference between these drops and scikit-learn's permutation_importance.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib import report
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.explain import competition_ranks, permutation_by_hand, ranked, sklearn_permutation, within_month_with_interval
from lib.linear import make_final_logistic
from lib.models import make_hgb

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
features = NUMERIC + CATEGORICAL
X = dev[features]
y = dev[TARGET].to_numpy()
months = dev["call_month"].astype(str).to_numpy()
before = months < "2009-06"
june = months == "2009-06"
X_june, y_june = X[june], y[june]

models = {"carried logistic regression": make_final_logistic(), "HistGradientBoostingClassifier": make_hgb()}
for label, model in models.items():
    model.fit(X[before], y[before])
    june_text, june_interval = within_month_with_interval(y_june, model.predict_proba(X_june)[:, 1], months[june])
    report.show(f"{label}, ROC AUC on June 2009 ({report.count(len(y_june))} calls, one month)", june_text)
    report.show(f"{label}, ROC AUC on June 2009, 95% interval", june_interval)
    drops = permutation_by_hand(lambda frame: model.predict_proba(frame)[:, 1], X_june, y_june, features)
    ranks = competition_ranks(drops)
    for name, drop in ranked(drops, 5):
        report.show(f"{label}, rank {ranks[name]}, drop for {name}", report.score(drop))
    reference = sklearn_permutation(model, X_june, y_june)
    gap = max(abs(drops[name] - reference[name]) for name in features)
    report.show(f"{label}, largest difference from scikit-learn's permutation_importance", report.score(gap))
```

Output:

```text
carried logistic regression, ROC AUC on June 2009 (715 calls, one month): 0.588
carried logistic regression, ROC AUC on June 2009, 95% interval: 0.543 to 0.632
carried logistic regression, rank 1, drop for pdays: 0.061
carried logistic regression, rank 2, drop for contact: 0.025
carried logistic regression, rank 3, drop for previous: 0.024
carried logistic regression, rank 4, drop for poutcome: 0.008
carried logistic regression, rank 5, drop for marital: 0.008
carried logistic regression, largest difference from scikit-learn's permutation_importance: 0.000
HistGradientBoostingClassifier, ROC AUC on June 2009 (715 calls, one month): 0.573
HistGradientBoostingClassifier, ROC AUC on June 2009, 95% interval: 0.528 to 0.614
HistGradientBoostingClassifier, rank 1, drop for euribor3m: 0.023
HistGradientBoostingClassifier, rank 2, drop for pdays: 0.022
HistGradientBoostingClassifier, rank 3, drop for job: 0.019
HistGradientBoostingClassifier, rank 4, drop for contact: 0.016
HistGradientBoostingClassifier, rank 5, drop for poutcome: 0.014
HistGradientBoostingClassifier, largest difference from scikit-learn's permutation_importance: 0.000
```

Both models are fitted on the development calls before June 2009, and then scored on the 715 calls of June 2009 alone. Because June is one month, its ROC AUC is a within-month score, and every shuffle stays inside the month's calls. The first printed line for each model is the score with nothing shuffled. The carried logistic regression scores 0.588 (95% interval 0.543 to 0.632), and the boosting model scores 0.573 (95% interval 0.528 to 0.614).

The two lists of drops are not the same. The logistic regression's list starts with `pdays`, the column that holds the days since a client was last contacted, with 999 for a client never contacted, as [chapter 5](#unknown-and-the-sentinel) showed. The boosting model's list starts with `euribor3m`. The table gives the five largest drops of each model, largest first, and each drop is how far the score falls when that column is shuffled.

| Logistic regression, June 2009 | Boosting model, June 2009 |
| --- | --- |
| `pdays`, drop 0.061 | `euribor3m`, drop 0.023 |
| `contact`, drop 0.025 | `pdays`, drop 0.022 |
| `previous`, drop 0.024 | `job`, drop 0.019 |
| `poutcome`, drop 0.008 | `contact`, drop 0.016 |
| `marital`, drop 0.008 | `poutcome`, drop 0.014 |

The two lists describe two models' uses of their columns. They do not show that one model is right and the other wrong.

The hand-written drops match the library's. The code also runs scikit-learn's `permutation_importance` with the same repeats and seed, and the largest difference between the two is 0.000 for the logistic regression and 0.000 for the boosting model, as it should be when the hand-written shuffle draws the library's permutations in the same order.

**Working rule:** Measure importance on calls that no step of the fit saw, and print the model and the month beside every list. A list from the training rows says what the model fitted, and a list from a month the team uses says what the model does in that month.

## Importance on the later months {#importance-on-the-later-months}

[June 2009](#permutation-importance-by-hand) gives one month of calls to rank the columns on, and it is one of the months the forward folds and the search used. The later calls, from July 2009 to November 2010, are 4,249 calls that no fit or choice touched, so they test the same question again.

On June 2009 every shuffle stayed inside one month because the calls were one month. The later calls span many months, so the code keeps each shuffle inside its month. A shuffle across months would hand a call another month's economic values, a combination that no single month of the team's calls contains. Each model is fitted on all the development calls, and the score is within month because the team ranks calls inside a month. scikit-learn's permutation importance shuffles across all rows, so this chapter writes the within-month variant of the definition by hand.

Example `importance-later-months` (Python 3.13.16 · interpret-core 0.7.8 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Compare the permutation ranking on June 2009 with the ranking on the later calls, for both models.

The June ranking comes from the models trained before June 2009. The later calls (July 2009 to November 2010) are scored
by the models trained on all development calls. On the later calls each shuffle stays inside its month, and the score is
the within-month ROC AUC.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib import report
from lib.data import CATEGORICAL, ECONOMIC, MONTH, NUMERIC, TARGET, development_mask, later_mask, load_calls
from lib.explain import (competition_ranks, constant_within_month, permutation_by_hand, ranked,
                         within_month_with_interval)
from lib.linear import make_final_logistic
from lib.models import make_hgb

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
later = df[later_mask(df)].reset_index(drop=True)
features = NUMERIC + CATEGORICAL
X = dev[features]
y = dev[TARGET].to_numpy()
months = dev["call_month"].astype(str).to_numpy()
before = months < "2009-06"
june = months == "2009-06"
X_later, y_later = later[features], later[TARGET].to_numpy()
later_months = later[MONTH].astype(str).to_numpy()

report.show("economic columns that take one value in every month", ", ".join(constant_within_month(df, ECONOMIC, MONTH)))

for label, make_model in [("carried logistic regression", make_final_logistic),
                          ("HistGradientBoostingClassifier", make_hgb)]:
    june_model = make_model().fit(X[before], y[before])
    all_model = make_model().fit(X, y)
    june_drops = permutation_by_hand(lambda frame: june_model.predict_proba(frame)[:, 1], X[june], y[june], features)
    later_drops = permutation_by_hand(lambda frame: all_model.predict_proba(frame)[:, 1], X_later, y_later, features,
                                      month=later_months)
    later_ranks = competition_ranks(later_drops)
    june_ranks = competition_ranks(june_drops)
    later_scores = all_model.predict_proba(X_later)[:, 1]
    later_text, later_interval = within_month_with_interval(y_later, later_scores, later_months)
    report.show(f"{label}, later calls, within-month ROC AUC", later_text)
    report.show(f"{label}, later calls, within-month ROC AUC, 95% interval", later_interval)
    for name, drop in ranked(june_drops, 5):
        report.show(f"{label}, June 2009, rank {june_ranks[name]}", f"{name}, drop {report.score(drop)}")
    for name, drop in ranked(later_drops, 5):
        report.show(f"{label}, later calls, rank {later_ranks[name]}", f"{name}, drop {report.score(drop)}")
    for name in ECONOMIC:
        report.show(f"{label}, June 2009, drop for {name}", f"{report.score(june_drops[name])} (rank {june_ranks[name]})")
    for name in ECONOMIC:
        report.show(f"{label}, later calls, drop for {name}", f"{report.score(later_drops[name])} (rank {later_ranks[name]})")
```

Output:

```text
economic columns that take one value in every month: cons_conf_idx, cons_price_idx, emp_var_rate, nr_employed
carried logistic regression, later calls, within-month ROC AUC: 0.666
carried logistic regression, later calls, within-month ROC AUC, 95% interval: 0.650 to 0.683
carried logistic regression, June 2009, rank 1: pdays, drop 0.061
carried logistic regression, June 2009, rank 2: contact, drop 0.025
carried logistic regression, June 2009, rank 3: previous, drop 0.024
carried logistic regression, June 2009, rank 4: poutcome, drop 0.008
carried logistic regression, June 2009, rank 5: marital, drop 0.008
carried logistic regression, later calls, rank 1: pdays, drop 0.125
carried logistic regression, later calls, rank 2: contact, drop 0.026
carried logistic regression, later calls, rank 3: previous, drop 0.008
carried logistic regression, later calls, rank 4: poutcome, drop 0.005
carried logistic regression, later calls, rank 5: campaign, drop 0.004
carried logistic regression, June 2009, drop for emp_var_rate: 0.000 (rank 9)
carried logistic regression, June 2009, drop for cons_price_idx: 0.000 (rank 9)
carried logistic regression, June 2009, drop for cons_conf_idx: 0.000 (rank 9)
carried logistic regression, June 2009, drop for euribor3m: -0.001 (rank 16)
carried logistic regression, June 2009, drop for nr_employed: 0.000 (rank 9)
carried logistic regression, later calls, drop for emp_var_rate: 0.000 (rank 10)
carried logistic regression, later calls, drop for cons_price_idx: 0.000 (rank 10)
carried logistic regression, later calls, drop for cons_conf_idx: 0.000 (rank 10)
carried logistic regression, later calls, drop for euribor3m: -0.000 (rank 16)
carried logistic regression, later calls, drop for nr_employed: 0.000 (rank 10)
HistGradientBoostingClassifier, later calls, within-month ROC AUC: 0.637
HistGradientBoostingClassifier, later calls, within-month ROC AUC, 95% interval: 0.620 to 0.654
HistGradientBoostingClassifier, June 2009, rank 1: euribor3m, drop 0.023
HistGradientBoostingClassifier, June 2009, rank 2: pdays, drop 0.022
HistGradientBoostingClassifier, June 2009, rank 3: job, drop 0.019
HistGradientBoostingClassifier, June 2009, rank 4: contact, drop 0.016
HistGradientBoostingClassifier, June 2009, rank 5: poutcome, drop 0.014
HistGradientBoostingClassifier, later calls, rank 1: pdays, drop 0.069
HistGradientBoostingClassifier, later calls, rank 2: contact, drop 0.024
HistGradientBoostingClassifier, later calls, rank 3: poutcome, drop 0.018
HistGradientBoostingClassifier, later calls, rank 4: education, drop 0.005
HistGradientBoostingClassifier, later calls, rank 5: day_of_week, drop 0.004
HistGradientBoostingClassifier, June 2009, drop for emp_var_rate: 0.000 (rank 9)
HistGradientBoostingClassifier, June 2009, drop for cons_price_idx: 0.000 (rank 9)
HistGradientBoostingClassifier, June 2009, drop for cons_conf_idx: 0.000 (rank 9)
HistGradientBoostingClassifier, June 2009, drop for euribor3m: 0.023 (rank 1)
HistGradientBoostingClassifier, June 2009, drop for nr_employed: 0.000 (rank 9)
HistGradientBoostingClassifier, later calls, drop for emp_var_rate: 0.000 (rank 9)
HistGradientBoostingClassifier, later calls, drop for cons_price_idx: 0.000 (rank 9)
HistGradientBoostingClassifier, later calls, drop for cons_conf_idx: 0.000 (rank 9)
HistGradientBoostingClassifier, later calls, drop for euribor3m: 0.000 (rank 9)
HistGradientBoostingClassifier, later calls, drop for nr_employed: 0.000 (rank 9)
```

Four economic columns take one value in every month: cons_conf_idx, cons_price_idx, emp_var_rate, nr_employed. A shuffle inside a month that holds only one value of a column returns the same values, so the within-month score cannot move. The drop for each of these columns is therefore zero on both models and in both rankings, whatever weight the model gives it. That is arithmetic, and it sets how to read the printed lines. A zero here does not show that the model ignores the column. It shows only that a within-month score cannot see a column that is fixed within each month.

`euribor3m` takes different values on different calls in the same month, so it can show a drop. For the boosting model on June 2009 it leads the list, at 0.023, as the June table shows. On the later calls the economic columns' drops are in the table below. Every one prints as zero to three decimals on both models, `euribor3m` included, so on the later calls no economic column moves the score by a printed amount.

| Economic column | Logistic regression, later calls | Boosting model, later calls |
| --- | --- | --- |
| `emp_var_rate` | 0.000 (rank 10) | 0.000 (rank 9) |
| `cons_price_idx` | 0.000 (rank 10) | 0.000 (rank 9) |
| `cons_conf_idx` | 0.000 (rank 10) | 0.000 (rank 9) |
| `nr_employed` | 0.000 (rank 10) | 0.000 (rank 9) |
| `euribor3m` | -0.000 (rank 16) | 0.000 (rank 9) |

On the later calls `pdays` and `contact` lead both lists, as the table below shows. The scores that these drops are taken from are 0.666 (95% interval 0.650 to 0.683) for the logistic regression and 0.637 (95% interval 0.620 to 0.654) for the boosting model. The drops are read against these scores, and the chapter draws no verdict from the order of the two lists.

| Logistic regression, later calls | Boosting model, later calls |
| --- | --- |
| pdays, drop 0.125 | pdays, drop 0.069 |
| contact, drop 0.026 | contact, drop 0.024 |
| previous, drop 0.008 | poutcome, drop 0.018 |
| poutcome, drop 0.005 | education, drop 0.005 |
| campaign, drop 0.004 | day_of_week, drop 0.004 |

## Partial dependence curves {#partial-dependence-curves}

A drop says how much a ranking leans on a column, but not in which direction, and not whether the lean holds across the column's whole range. A partial dependence curve answers both.

**Partial dependence is a model's average prediction when one input is set to a given value in every row and the other inputs are left as they are.** Plotted over many values, it shows how the model responds to that input on average. For `age`, we set every development call's age to one value, average the model's predictions over the calls, and repeat for the next value in a grid. The curve assumes that the column is independent of the others. [scikit-learn's guide to partial dependence](https://scikit-learn.org/1.10/modules/partial_dependence.html) says that assumption is often violated in practice, and [the last section](#explain-what-goes-wrong) comes back to it.

Both models use scikit-learn's `brute` method here, which averages the model's predictions directly. The default, `auto`, picks a faster method, `recursion`, for the boosting model, and this chapter prints no curve from that run; the `brute` averages below are not flat.

Example `partial-dependence` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Average and individual partial dependence of age and campaign for both models, fitted on all development calls.

The averages move `age` or `campaign` on every development call and average the predictions. The individual curves
move `age` on the first three calls of the forward folds. The log-odds gap between two calls at each grid point shows
whether their curves are parallel on the log-odds scale. Partial dependence uses scikit-learn's brute method for both
models, which averages the predictions directly: with the default method, the boosting model's curve came out flat
across age, as the shared pipeline orders this model's columns.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
import numpy as np
from sklearn.inspection import partial_dependence

from lib import report
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.linear import make_final_logistic
from lib.models import make_hgb
from lib.splits import FORWARD_MONTHS

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
features = NUMERIC + CATEGORICAL
X = dev[features].copy()
X["age"] = X["age"].astype(float)
X["campaign"] = X["campaign"].astype(float)
y = dev[TARGET].to_numpy()
months = dev["call_month"].astype(str).to_numpy()
first_three = np.flatnonzero(np.isin(months, FORWARD_MONTHS))[:3]


def log_odds(p):
    """Return the log odds of probabilities `p`."""
    return np.log(p / (1 - p))


for label, make_model in [("carried logistic regression", make_final_logistic),
                          ("HistGradientBoostingClassifier", make_hgb)]:
    model = make_model().fit(X, y)
    for feature in ["age", "campaign"]:
        result = partial_dependence(model, X, features=[feature], kind="average", grid_resolution=5, method="brute")
        grid = result["grid_values"][0]
        average = result["average"][0]
        report.show(f"{label}, average prediction by {feature}",
                    "; ".join(f"{g:.1f}: {report.rate(a)}" for g, a in zip(grid, average)))
    result = partial_dependence(model, X, features=["age"], kind="individual", grid_resolution=5, method="brute")
    grid = result["grid_values"][0]
    curves = log_odds(result["individual"][0][first_three])
    report.show(f"{label}, age grid", ", ".join(f"{g:.1f}" for g in grid))
    for row, curve in zip(first_three[1:], curves[1:]):
        report.show(f"{label}, row {row} minus row {first_three[0]}, log odds at each age",
                    ", ".join(f"{d:.3f}" for d in curve - curves[0]))
```

Output:

```text
carried logistic regression, average prediction by age: 26.0: 0.074; 33.8: 0.073; 41.5: 0.073; 49.2: 0.073; 57.0: 0.073
carried logistic regression, average prediction by campaign: 1.0: 0.074; 2.5: 0.073; 4.0: 0.072; 5.5: 0.071; 7.0: 0.071
carried logistic regression, age grid: 26.0, 33.8, 41.5, 49.2, 57.0
carried logistic regression, row 27691 minus row 27690, log odds at each age: 0.037, 0.037, 0.037, 0.037, 0.037
carried logistic regression, row 27692 minus row 27690, log odds at each age: -0.000, -0.000, -0.000, -0.000, -0.000
HistGradientBoostingClassifier, average prediction by age: 26.0: 0.081; 33.8: 0.071; 41.5: 0.066; 49.2: 0.064; 57.0: 0.073
HistGradientBoostingClassifier, average prediction by campaign: 1.0: 0.074; 2.5: 0.075; 4.0: 0.074; 5.5: 0.065; 7.0: 0.061
HistGradientBoostingClassifier, age grid: 26.0, 33.8, 41.5, 49.2, 57.0
HistGradientBoostingClassifier, row 27691 minus row 27690, log odds at each age: -0.169, -0.008, -0.207, -0.082, 0.027
HistGradientBoostingClassifier, row 27692 minus row 27690, log odds at each age: -0.103, -0.103, 0.000, 0.000, 0.000
```

Both models are fitted on all the development calls, and the code takes `age` and `campaign` as floats, because partial dependence fails on integer columns at the pinned version of scikit-learn. For the logistic regression, the average prediction at five ages is 26.0: 0.074; 33.8: 0.073; 41.5: 0.073; 49.2: 0.073; 57.0: 0.073, and it stays close to flat over the grid. For the boosting model, the same five averages are 26.0: 0.081; 33.8: 0.071; 41.5: 0.066; 49.2: 0.064; 57.0: 0.073. The boosting curve falls across the first four ages and rises again at the last.

Averages hide individual calls, so the code also follows the first three forward-fold calls in the development file, moves `age` for each of them, and prints the log-odds gap between the second and third calls and the first one at each age.

The logistic regression's curves run parallel, and the boosting model's cross. For a model whose log-odds add up column by column, as the logistic regression's do, the gap between two calls does not depend on age: its age effect bends only through the spline that [chapter 5](#age-without-a-straight-line) fitted, and it bends the same way for every call. The logistic regression's gap between the second call and the first is 0.037, 0.037, 0.037, 0.037, 0.037 at the five ages. The boosting model's gaps for the same two calls are -0.169, -0.008, -0.207, -0.082, 0.027. They change sign along the grid, so the second call's curve crosses the first's, and an average curve would hide that crossing. [Goldstein and colleagues (2015)](https://arxiv.org/abs/1309.6392) call such a line an individual conditional expectation curve, and the crossing is the reason to print one per call.

**Working rule:** Print the individual curves for a few calls next to the average, and read a crossing as a sign that the average describes no single call well. Do not report the average alone for a model that is not additive.

## SHAP values for one call {#shap-values-for-one-call}

The team's question concerns one call, and the lists and curves so far average over calls. Here the question is what makes up one call's score.

**SHAP values explain one prediction by splitting it into contributions, one from each input.** Added to a base value, the model's average output, they give the model's output for that case. Each contribution is that input's average effect on the output, over every order in which the inputs could be added. Here the output is a call's score on the log-odds scale, and the inputs are its columns. The base value is the model's average log-odds over a reference set of calls, and each contribution says how far one column moves this call's score from that base. A positive contribution raises the log-odds and a negative one lowers them.

For the logistic regression the split needs no search. With the columns treated as independent, each column's contribution is the sum of its weights times how far the call's encoded values sit from their averages, and the base is the log-odds of an average call. [Chapter 5](#read-odds-ratios) read those weights as odds ratios. A boosting model has no such weight per column. Its score is a sum of 100 trees, and each tree splits the calls on several columns. [Lundberg and colleagues' 2020 paper in *Nature Machine Intelligence*](https://arxiv.org/abs/1905.04610) (the link is its open copy) describes an algorithm that computes SHAP values for tree ensembles exactly and in polynomial time, and the [shap library's TreeExplainer](https://shap.readthedocs.io/en/latest/generated/shap.TreeExplainer.html) implements it. This book uses shap 0.54.1. SHAP itself is not built from scratch in this chapter; the code calls the library.

The boosting model from [chapter 6](#four-libraries-same-folds) is not explained as it stands. That model splits on categories. The tree explainer cannot read its category columns, and the same model fitted with category splits on ordinal codes failed the additivity check in our tests. So the code fits a numeric-only version: the same settings, the 19 columns as ordinal codes, and no category splits, all on the 2008 calls. The additive check runs on this version, and the statement that the sum adds up applies to this model alone.

Example `shap-one-call` (Python 3.13.16 · catboost 1.2.10 · lightgbm 4.7.0 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · shap 0.54.1 · threadpoolctl 3.8.0 · xgboost-cpu 3.5.0), passing in Edition 2027.01.1:

```python
"""Explain one call's log-odds with SHAP values from TreeExplainer, on a boosting model that uses only numeric codes.

The model is trained on the 2008 calls, with the 19 columns as ordinal codes and no categorical splits, because
TreeExplainer does not reproduce the categorical splits of HistGradientBoostingClassifier. The additivity check runs on
every call of the next-months test: the base value plus the contributions must equal the model's log-odds.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
import numpy as np
import shap

from lib import report
from lib.data import TARGET, load_calls, next_months_masks
from lib.models import make_hgb
from lib.trees import tree_columns

df = load_calls()
train, test = next_months_masks(df)
X = tree_columns(df)
y = df[TARGET].to_numpy()
X_test = X[test]

model = make_hgb(categorical_features=None).fit(X[train], y[train])
scores = model.predict_proba(X_test)[:, 1]
best = int(np.argmax(scores))
explainer = shap.TreeExplainer(model)
values = explainer.shap_values(X_test)
base = float(np.ravel(explainer.expected_value)[0])
log_odds = model.decision_function(X_test)
report.show("largest additivity error over the next-months test calls",
            report.score(float(np.max(np.abs(base + values.sum(axis=1) - log_odds)))))

call = values[best]
report.show("subscription probability of the highest-scoring call", report.rate(scores[best]))
report.show("base value (log odds)", f"{base:.3f}")
largest = sorted(range(len(call)), key=lambda i: (-abs(call[i]), i))[:5]
for i in largest:
    report.show(f"  contribution of {X_test.columns[i]}", f"{call[i]:.3f}")
total = base + float(call.sum())
report.show("base plus all contributions", f"{total:.3f}")
report.show("model log odds for the call", f"{float(log_odds[best]):.3f}")
```

Output:

```text
largest additivity error over the next-months test calls: 0.000
subscription probability of the highest-scoring call: 0.447
base value (log odds): -3.203
  contribution of age: 0.587
  contribution of cons_conf_idx: 0.501
  contribution of emp_var_rate: 0.464
  contribution of euribor3m: 0.463
  contribution of pdays: 0.324
base plus all contributions: -0.214
model log odds for the call: -0.214
```

The code picks the highest-scoring call among the next-months test calls, the 9,249 calls from March to June 2009 that [chapter 1](#score-the-next-months) scored. Its first printed line is the largest gap between the base value plus the contributions and the model's own log-odds, taken over all 9,249 calls. That gap is 0.000 at three decimals, which is the value a correct split should print. The highest-scoring call has a probability of 0.447.

The base value is -3.203 in log-odds, the model's average log-odds over the 2008 calls that it was fitted on. The explainer runs in its path-dependent mode, the default when no background calls are given, which weights each tree's branches by the training calls that went down them. The five largest contributions to this call are in the table, sorted by their size.

| Column | Contribution to the log-odds | Takes one value in every month |
| --- | --- | --- |
| `age` | 0.587 | no |
| `cons_conf_idx` | 0.501 | yes |
| `emp_var_rate` | 0.464 | yes |
| `euribor3m` | 0.463 | no |
| `pdays` | 0.324 | no |

The table holds a result worth stopping on. Two of the five largest contributions come from `cons_conf_idx` and `emp_var_rate`, which take one value in every month. Both are columns that a within-month shuffle cannot move, and yet they move this call's score a long way. The reason is the base value. A contribution is measured from the base value, an average over the 2008 calls, and a column that tells one month from another can move a call far from that base value while ranking no call inside its month. [The later-months ranking](#importance-on-the-later-months) and this table therefore do not disagree. How the month-level effect is split among the economic columns depends on which of them each tree split on, so read their contributions together, not one against another.

The printed sum adds the base value to all 19 contributions, not only the five shown, and the sum is -0.214. The model's own log-odds for the call are -0.214. The two agree at three decimals, and that agreement is what the additive form means: a score is a base value plus one contribution per column.

**Working rule:** Explain one call only with a method whose parts add up to that call's score, and print the check beside the explanation. Read a large contribution as how the model used a column for this call, measured from its base value.

## A glass-box model {#a-glass-box-model}

A logistic regression reads as a sum of weights, so its explanation is the model itself. The other readable model in this chapter is the Explainable Boosting Machine, or EBM, from the `interpret-core` library, version 0.7.8. Its prediction is a sum of one curve per column, plus a few pairwise terms, a form that [Lou and colleagues (2013)](https://www.cs.cornell.edu/~yinlou/papers/lou-kdd13.pdf) call GA2M. The library's [documentation for the EBM](https://interpret.ml/docs/ebm.html) describes it as a glass-box model designed to be about as accurate as random forests and boosted trees.

**A glass-box model is one whose workings a person can read directly, such as a sum with one weight for each input.** No second method is then needed to estimate how it reached a prediction. The two in this chapter are additive: each prediction is a sum of parts, one per column or pair of columns. The logistic regression is one. The EBM is another, and it differs in a way that matters here: each of its curves is fitted to its own column, so it can bend where the data bends. The logistic regression's numeric columns enter as straight lines on the log-odds scale, apart from the spline on `age`, and its categories as one step per level.

Example `ebm-against-boosting` (Python 3.13.16 · interpret-core 0.7.8 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Compare a glass-box model (an explainable boosting machine) with the logistic regression and HistGradientBoosting on the
forward folds, within month, and list the largest terms of the glass-box model.

Each model is fitted on the training months of each forward fold and scored on its validation month. The scores are
within-month ROC AUCs on the 9,249 forward calls, with paired intervals for the differences. The glass-box model's terms
are read from the model of the last fold, fitted on the development calls before June 2009.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib import report
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.explain import ebm_terms, make_ebm
from lib.linear import forward_scores, make_final_logistic, print_difference, print_score
from lib.splits import fit_hgb, forward_predictions

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
features = NUMERIC + CATEGORICAL
X = dev[features]
y = dev[TARGET].to_numpy()
months = dev["call_month"].astype(str).to_numpy()

kept = []


def fit_and_keep(X_train, y_train, X_valid):
    """Fit an EBM on a fold, keep it, and return its scores for the validation rows."""
    model = make_ebm().fit(X_train, y_train)
    kept.append(model)
    return model.predict_proba(X_valid)[:, 1]


ebm_scores = forward_predictions(fit_and_keep, X, y, months)
hgb_scores = forward_predictions(fit_hgb, X, y, months)
logistic_scores = forward_scores(make_final_logistic, X, y, months)
print_score("glass-box model (EBM), within-month ROC AUC on the forward folds", y, months, ebm_scores)
print_score("HistGradientBoostingClassifier, within-month ROC AUC on the forward folds", y, months, hgb_scores)
print_score("carried logistic regression, within-month ROC AUC on the forward folds", y, months, logistic_scores)
print_difference("EBM minus carried logistic regression", y, months, ebm_scores, logistic_scores)

for rank, (name, importance) in enumerate(ebm_terms(kept[-1], 5), start=1):
    report.show(f"EBM term, fitted before June 2009, rank {rank}, {name}", f"{float(importance):.3f}")
```

Output:

```text
glass-box model (EBM), within-month ROC AUC on the forward folds: 0.592 (95% interval 0.574 to 0.610; 9,249 calls)
HistGradientBoostingClassifier, within-month ROC AUC on the forward folds: 0.546 (95% interval 0.528 to 0.563; 9,249 calls)
carried logistic regression, within-month ROC AUC on the forward folds: 0.636 (95% interval 0.618 to 0.653; 9,249 calls)
EBM minus carried logistic regression: -0.044 (95% interval -0.058 to -0.030; 9,249 calls)
verdict: established: the paired interval excludes 0
EBM term, fitted before June 2009, rank 1, euribor3m: 0.282
EBM term, fitted before June 2009, rank 2, contact: 0.269
EBM term, fitted before June 2009, rank 3, month: 0.247
EBM term, fitted before June 2009, rank 4, age: 0.121
EBM term, fitted before June 2009, rank 5, day_of_week: 0.108
```

Each model is scored on the four forward folds, with intervals that resample calls inside each month, as the forward score does. The EBM here runs with three pairwise terms and one outer bag, against the library's defaults of three times as many pairs as there are columns and 14 bags, so that its four fits finish within the example's time; every comparison below is of this configuration. The EBM scores 0.592 (95% interval 0.574 to 0.610; 9,249 calls), the boosting model 0.546 (95% interval 0.528 to 0.563; 9,249 calls), and the logistic regression 0.636 (95% interval 0.618 to 0.653; 9,249 calls).

The paired difference is the figure to read, because both models are scored on the same resampled calls. EBM minus the logistic regression is -0.044 (95% interval -0.058 to -0.030; 9,249 calls), and that difference is established, since its interval lies wholly below zero. On these calls the logistic regression ranks above this EBM. The printed lines hold no paired difference between the boosting model and either readable model, so those scores stand with their intervals and the chapter draws no verdict from them.

The EBM's terms can be read one by one. The code takes them from the model fitted before June 2009, the last of the four folds, so the terms and the scores come from models fitted in the same way. The table gives its five largest terms in order of importance. Each importance is the term's average absolute contribution to the log-odds over the calls that it was fitted on. A reader can open any of those terms and see its curve, which the boosting model's trees do not give.

| Term | Importance |
| --- | --- |
| `euribor3m` | 0.282 |
| `contact` | 0.269 |
| `month` | 0.247 |
| `age` | 0.121 |
| `day_of_week` | 0.108 |

This comparison is not an argument that readability costs accuracy. It shows one case: on these calls, with the EBM at the settings above, the readable logistic regression scored above the readable EBM, the one difference that the printed lines establish. Whether the same holds on another case is a question for that case's own calls.

## What an explanation is not {#what-an-explanation-is-not}

Every number in this chapter is a statement about a model. A drop, a contribution and a term each say how the score moves when the model's inputs move. None of them says what moves the subscriptions. A column with a large drop is one the model uses, and a column with a large contribution is one the model used for that call. Neither is a cause, and an explanation of a model cannot show which change in the world would change an outcome.

That is why changing `age` in a call's record and watching the score move is not a lever the team has. The model shows how it scores a call. A change to a record is a change that the model was not built to test, and the calls it learned from hold no record of what would have happened after such a change. A question about cause needs a different design. Estimating what a change would do, from data that a team logged rather than a test that it ran, is the subject of another book: [Causal Inference for Data Scientists](https://rollingedition.com/causal-inference-for-data-scientists/draw-the-graph-before-the-data#what-the-potential-outcomes-are).

Which columns a team may use to make a call is a question for its own law and policy. This book does not give legal advice on it.

An explanation does not make a model fair or unfair, either. A fairness claim needs a measure computed for groups the team defines, and this chapter computes none. The lists here say nothing about whether the model treats any group differently.

**Working rule:** Give every sentence about an explanation the model as its subject, and when the team asks what to change, say that the explanation cannot answer it. Write that the boosting model's average prediction falls across the first four ages of the grid, not that older clients subscribe less.

## What goes wrong, and the decisions made {#explain-what-goes-wrong}

Each method here answers a narrower question than its name suggests, and the narrowness is where the errors come from.

The first is dependence on the model and its data. Every list in this chapter belongs to one model, fitted on one set of calls and scored on one month or one stretch of months. Fit the model on other calls and the ranking can change. The two lists in the first section already differ, because the two models use their columns differently. A list without its model and its month is not a fact about the case.

The second is that correlated columns can hide one another. scikit-learn's guide notes that when two columns are correlated, shuffling one leaves the model access to it through the other, so both can show lower importance than they deserve. [Chapter 4](#leaks-what-goes-wrong) warned that the economic columns move together. On a within-month score that warning appears differently: the four economic columns show no drop at all, instead of splitting one drop between them. The chapter does not claim that the economic columns share a single importance, because the within-month shuffle measures no such share.

The third is that partial dependence assumes independence. A curve sets `age` to each value for every call, including calls whose other columns would never go with that age. Where the columns are correlated, some of the calls the curve averages over are unlike any call the team has made, and the curve then describes the model at points that the data does not contain.

The fourth is that a single call's explanation depends on its base value. A contribution is measured from the base value, so an explainer given a set of background calls (its interventional mode) has a different base, and every contribution in the table can change. A reader who compares two calls should compare them on the same base.

We made three decisions in this chapter. The first two are choices of how to measure. We rank columns within month, on June 2009 and on the later calls, and never on the training rows. We explain the logistic regression by its weights, and the boosting model by a method that adds up, in its numeric-only form. The third is our reading, not a measurement: no claim about fairness or cause follows from these numbers without a measure, or a design that the calls cannot supply.
