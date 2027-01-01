---
title: "Machine Learning with Tabular Data"
chapter: "Turn probabilities into decisions"
chapter_id: probabilities-into-decisions
book: machine-learning-with-tabular-data
edition: 2027.01.1
verified: 2027-01-01
edition_code: QJTE-BQA5
canonical: https://rollingedition.com/machine-learning-with-tabular-data/probabilities-into-decisions
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Turn probabilities into decisions,” chapter 8 of Machine Learning with Tabular Data, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/machine-learning-with-tabular-data/probabilities-into-decisions. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Turn probabilities into decisions

By the end of this chapter you can check whether a model's probabilities match what happened, recalibrate them and check the correction on a later month, and choose a threshold or a call budget that the value of a call supports. You need the forward folds, the probability scores and the ranking measures from the chapters before, and nothing else.

[Chapter 1](#predicted-and-observed-rate) printed a gap between the average probability its model gave and the share of calls that subscribed, and labelled the cause a guess to test here. A score of 0.2 is not a one-in-five chance until someone has checked that calls scored 0.2 subscribe about one time in five. Here that check has to be made month by month, because the base rate, the share of calls that subscribe in a month, changes from one month to the next.

So this chapter builds one check: whether the carried model's probabilities match outcomes in each month it is used, and what a team does when they do not. The threshold and the call budget come after it, because both depend on that check.

## Are the probabilities right {#are-the-probabilities-right}

Do the carried model's probabilities match the outcomes they predict, month by month?

A **calibrated** model is one whose stated probabilities match what happens: of the cases it gives a 70% chance, about 70% turn out true. A model can rank cases well and still be badly calibrated. Calibration is about the level of the probabilities, not their order: each one can be too high or too low while the order is right. Here the carried model is calibrated when, among the calls that it gives a probability p, the share that subscribe is close to p. The [log loss and the Brier score](#precision-log-loss-brier) score the probabilities themselves, level included, which the ranking measures do not.

The model this chapter checks is the one that [chapter 7's rule](#tune-what-goes-wrong) carried forward: chapter 5's final logistic regression. The rule kept it because the tuned boosting model did not beat it on the unused months, March and April 2009. A logistic regression is not calibrated by construction. It is fitted to the months it sees, and its penalty, set by the `alpha` value of [chapter 5](#regularisation-and-scaling), pulls its weights toward zero. Whether its probabilities hold on a later month is a question for the examples.

The check uses the [forward folds](#forward-folds-by-month): each month from March to June 2009 is predicted by a model fitted only on the months before it. Pooled, those predictions cover the forward calls, and the check compares them with what happened.

Example `calibration-by-hand` (Python 3.13.16 · imbalanced-learn 0.14.2 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Bin the carried model's forward probabilities and compare each bin's mean prediction with the rate that subscribed.

The carried model is chapter 5's final logistic regression, fitted on each forward fold's earlier months. Its forward
predictions are pooled over the 9,249 calls from March to June 2009, and the probability scores are pooled too: they
measure the level of the probabilities, not the order inside a month. Each bin groups the calls whose probability
falls in one tenth of the range; a calibrated model has a mean prediction close to the observed rate in every bin.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib import report
from lib.calibration import bins_by_hand
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.linear import forward_rows, forward_scores, make_final_logistic
from lib.metrics import brier_by_hand, log_loss_by_hand

HONEST = list(NUMERIC) + list(CATEGORICAL)
df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()

pooled = forward_scores(make_final_logistic, dev[HONEST], y, months)
y_fwd, _ = forward_rows(y, months)

report.show("forward calls, pooled over the four months", report.count(len(y_fwd)))
report.show("observed rate, forward calls", report.rate(y_fwd.mean()))
report.show("mean predicted probability, forward calls", report.rate(pooled.mean()))
report.show("log loss, pooled forward calls", report.score(log_loss_by_hand(y_fwd, pooled)))
report.show("Brier score, pooled forward calls", report.score(brier_by_hand(y_fwd, pooled)))
for lower, upper, calls, mean_pred, observed in bins_by_hand(pooled, y_fwd):
    report.show(f"bin {lower:.1f} to {upper:.1f}",
                f"{report.count(calls)} calls; mean predicted {report.rate(mean_pred)}; "
                f"observed {report.rate(observed)}")

# The bins that hold calls, in order: the first is the lowest range of probabilities, the second the next tenth.
lowest, middle = bins_by_hand(pooled, y_fwd)[:2]
report.show("calls with probability below 0.1", report.count(lowest[2]))
report.show("mean predicted, probability below 0.1", report.rate(lowest[3]))
report.show("observed rate, probability below 0.1", report.rate(lowest[4]))
report.show("calls with probability from 0.1 to 0.2", report.count(middle[2]))
report.show("mean predicted, probability from 0.1 to 0.2", report.rate(middle[3]))
report.show("observed rate, probability from 0.1 to 0.2", report.rate(middle[4]))
```

Output:

```text
forward calls, pooled over the four months: 9,249
observed rate, forward calls: 0.147
mean predicted probability, forward calls: 0.119
log loss, pooled forward calls: 0.430
Brier score, pooled forward calls: 0.127
bin 0.0 to 0.1: 922 calls; mean predicted 0.082; observed 0.374
bin 0.1 to 0.2: 8,225 calls; mean predicted 0.122; observed 0.119
bin 0.2 to 0.3: 102 calls; mean predicted 0.204; observed 0.324
calls with probability below 0.1: 922
mean predicted, probability below 0.1: 0.082
observed rate, probability below 0.1: 0.374
calls with probability from 0.1 to 0.2: 8,225
mean predicted, probability from 0.1 to 0.2: 0.122
observed rate, probability from 0.1 to 0.2: 0.119
```

On the forward calls, the probabilities sit below the rate on average, and the average hides where. The mean predicted probability is 0.119, against an observed rate of 0.147. Over the 9,249 calls, the Brier score is 0.127 and the log loss is 0.430. Both score the probabilities themselves, so they pool the months on purpose.

The bins show where the gap sits. The bin from 0.1 to 0.2 holds 8,225 calls, and there the mean prediction, 0.122, sits close to the rate that subscribed, 0.119. The lowest bin, below 0.1, holds 922 calls. The model put them at 0.082 on average, and 0.374 of them subscribed. The highest bin printed is 0.2 to 0.3, so no call on these months got a probability of 0.3 or more.

The probabilities are squeezed into a narrow range, and we read that as the penalty pulling every prediction toward the training months' average rate. That reading is judgement. This example does not vary the penalty, so it does not show the cause.

The middle bin looks calibrated and the lowest bin does not, and a pooled score can hide that difference. The four forward months also have different base rates, which the later sections take up. The point to keep is that a probability check which pools several months can look right in the middle and still be wrong at both ends, and it cannot say which month caused the error.

## Calibrators on the development months {#calibrators-on-development}

Which way of correcting the carried model's probabilities does best on a month that the correction did not see?

A **calibrator** is a small second model that takes another model's score or probability and returns a corrected probability, with the aim that events given a 70% chance happen about 70% of the time. It is fitted on data that the first model was not trained on. That way its corrections reflect how the first model errs on calls it has not seen. scikit-learn's `CalibratedClassifierCV` offers three methods, and they differ in the shape of the correction.

The sigmoid method, or Platt scaling, is a way to correct a classifier's probabilities: it fits a logistic curve from the model's scores to how often the outcome happened. With only two parameters, it needs little data. One parameter stretches or squeezes the scores, and the other shifts them. [scikit-learn's calibration guide](https://scikit-learn.org/1.10/modules/calibration.html), which traces the method to Platt, counts small samples among the cases where it is most effective.

The isotonic method, or isotonic regression, is a way to correct a model's probabilities: it fits a step function that never falls, from the model's scores to how often the outcome happened. It assumes no other shape, so it needs more data than a simple curve. It is the more flexible of the two, and the guide says it does as well as or better than the sigmoid once there are about 1,000 samples or more. [Niculescu-Mizil and Caruana (2005)](https://www.cs.cornell.edu/~alexn/papers/calibration.icml05.crc.rev3.pdf) found isotonic regression more prone to overfitting than Platt scaling when data is scarce.

The third method has a single parameter. Temperature scaling is a way to correct a classifier's overconfident or underconfident probabilities: divide its raw scores by one number, fitted on data kept out of training, before turning them into probabilities. The class it finds likeliest does not change. Here the raw score is the model's logit, its log-odds. The method has no shift term: it only stretches or squeezes the log-odds around even odds, so it moves the average only as a side effect of changing the spread. [Guo and colleagues (2017)](https://arxiv.org/abs/1706.04599) call it a single-parameter variant of Platt scaling.

The carried model has to stay fixed while the calibrator learns. Wrapping it in `FrozenEstimator` makes the calibrator's fit leave the model alone, so the calibrator learns only from the calls it is given. The calibration guide requires the calibration calls to be kept apart from the calls that the model was fitted on, and the example keeps them apart.

The base model is fitted on the 27,690 calls of 2008. The choice is made on May. Each calibrator is fitted on March and April 2009, 2,740 calls, and scored on May's 5,794 calls, whose base rate is 0.090. The result is reported on June, the month after: the calibrators are fitted again on March to May, 8,534 calls, and scored on June's 715 calls, whose base rate is 0.369. Each calibrator is always fitted on months before the month it scores, as a team would use it. The choice rests on one pair of months, so it is a choice for this case.

The choice rule is fixed before the numbers. The candidate with the lowest Brier score leads. A candidate whose paired Brier difference to the next lowest is not established counts as tied with it, and the simplest of the tied candidates wins, in the order uncalibrated, sigmoid, isotonic, temperature. The uncalibrated model is a candidate too. A [paired comparison](#compare-on-the-same-calls) scores two models on the same resampled calls, so its interval is for the difference itself.

The output gives each candidate's scores on May, where the choice is made, and on June, where it is reported, with each calibrator's paired difference from the uncalibrated model.

Example `calibrators-compared` (Python 3.13.16 · imbalanced-learn 0.14.2 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Choose a calibrator on May 2009 and report it on June 2009, a month the choice never saw.

The base model is chapter 5's final logistic regression, fitted on the 2008 calls. Each calibrator (`sigmoid`,
`isotonic`, `temperature`) is fitted on March and April and scored on May, with the uncalibrated model as a candidate.
The choice rule is stated before the numbers: the lowest Brier score is the leader; a candidate whose paired Brier
difference to the next lowest is not established ties with it, and the simplest of the tied candidates is chosen. The
chosen method is then fitted again on March to May and reported on June. Probability scores are pooled over each
month's calls, so they measure the level.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib import report
from lib.calibration import compare_rows, save_reliability
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls

HONEST = list(NUMERIC) + list(CATEGORICAL)
df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()
X = dev[HONEST]

rows, candidates, y_test = compare_rows(X, y, months)
for label, text in rows:
    report.show(label, text)
save_reliability(candidates, y_test, "reliability-before-after")
```

Output:

```text
calls the base model trained on (2008): 27,690
calls the choice calibrators were fitted on, 2009-03 and 2009-04: 2,740
calls the choice was made on, 2009-05: 5,794
base rate, 2009-05: 0.090
calls the reported calibrators were fitted on, 2009-03 to 2009-05: 8,534
calls reported, 2009-06: 715
base rate, 2009-06: 0.369
uncalibrated, Brier score, 2009-05: 0.084
uncalibrated, log loss, 2009-05: 0.319
uncalibrated, mean predicted probability, 2009-05: 0.047
sigmoid, Brier score, 2009-05: 0.083
sigmoid, log loss, 2009-05: 0.305
sigmoid, mean predicted probability, 2009-05: 0.131
sigmoid minus uncalibrated, paired Brier difference, 2009-05: -0.001 (95% interval -0.003 to 0.001; no difference that this data can show)
isotonic, Brier score, 2009-05: 0.082
isotonic, log loss, 2009-05: 0.311
isotonic, mean predicted probability, 2009-05: 0.114
isotonic minus uncalibrated, paired Brier difference, 2009-05: -0.002 (95% interval -0.004 to -0.000; established)
temperature, Brier score, 2009-05: 0.095
temperature, log loss, 2009-05: 0.352
temperature, mean predicted probability, 2009-05: 0.205
temperature minus uncalibrated, paired Brier difference, 2009-05: 0.011 (95% interval 0.009 to 0.014; established)
ranked by Brier score, 2009-05: isotonic < sigmoid < uncalibrated < temperature
isotonic minus sigmoid, paired Brier difference, 2009-05: -0.001 (95% interval -0.002 to -0.001; established)
chosen by the choice rule, on 2009-05: isotonic
uncalibrated, Brier score, 2009-06: 0.337
uncalibrated, log loss, 2009-06: 1.161
uncalibrated, mean predicted probability, 2009-06: 0.046
sigmoid, Brier score, 2009-06: 0.311
sigmoid, log loss, 2009-06: 1.033
sigmoid, mean predicted probability, 2009-06: 0.076
sigmoid minus uncalibrated, paired Brier difference, 2009-06: -0.026 (95% interval -0.032 to -0.019; established)
isotonic, Brier score, 2009-06: 0.302
isotonic, log loss, 2009-06: 1.432
isotonic, mean predicted probability, 2009-06: 0.094
isotonic minus uncalibrated, paired Brier difference, 2009-06: -0.035 (95% interval -0.045 to -0.025; established)
temperature, Brier score, 2009-06: 0.292
temperature, log loss, 2009-06: 0.849
temperature, mean predicted probability, 2009-06: 0.126
temperature minus uncalibrated, paired Brier difference, 2009-06: -0.045 (95% interval -0.051 to -0.039; established)
ranked by Brier score, 2009-06: temperature < isotonic < sigmoid < uncalibrated
chosen method, reported on 2009-06, Brier score: 0.302
figure: figures/reliability-before-after.svg
```

On May the rule selects isotonic, the lowest Brier score. The tie check against sigmoid, the next lowest, is isotonic minus sigmoid at -0.001 (95% interval -0.002 to -0.001; established); the difference is established, so the two are not tied and the rule does not fall back to sigmoid. Isotonic's paired Brier difference from the uncalibrated model is -0.002 (95% interval -0.004 to -0.000; established); sigmoid's is -0.001 (95% interval -0.003 to 0.001; no difference that this data can show); temperature's is 0.011 (95% interval 0.009 to 0.014; established). The May order is isotonic < sigmoid < uncalibrated < temperature. The upper end of isotonic's interval prints as -0.000. Its unrounded value lies below zero, which is why its verdict is established.

On June all three calibrators beat the uncalibrated model, each by an established paired difference, and the order is temperature < isotonic < sigmoid < uncalibrated. Temperature, worst on May, has the lowest June Brier score, 0.292. Isotonic, the rule's choice, is second at 0.302, and its June log loss, 1.432, is worse than the uncalibrated model's 1.161. The calibrator chosen on one month is not the one that does best on the next.

*Figure 8.1. Reliability on June 2009's calls: uncalibrated on the left, and three calibrators, each fitted on March to May 2009, on the right.*

![Two reliability panels on June 2009's calls: on the left the uncalibrated model's bins, and on the right the bins of three calibrators, sigmoid, isotonic and temperature, each fitted on March to May 2009, each bin's mean prediction set against its observed rate.](https://rollingedition.ai/books/machine-learning-with-tabular-data/2027.01.1/figures/reliability-before-after.svg)

Figure 8.1 sets the uncalibrated model's bins beside its bins after each of three calibrations fitted on March to May. Each bin is a range of predicted probability. Look at how far each bin sits from the diagonal, where the mean prediction equals the observed rate; the mean predictions in the next paragraph give the size of that gap on June's calls.

Every calibrator still predicts June low. Their mean predictions for June are 0.076 for sigmoid, 0.094 for isotonic and 0.126 for temperature, against the 0.369 that June turned out to have. Choosing on May settled which correction, fitted on March and April, scored best on May. It did not settle which would do best on June, and none brought June's level near its rate.

## The base rate moves {#base-rate-moves}

Does a calibrator fitted on earlier months still hold on the calls that come after them?

The base rate moved a great deal across the forward months. It was 0.447 in March, 0.180 in April, 0.090 in May and 0.369 in June. Chapter 1 read its gap as a model that learned the rate of 2008, and a rate that moved in 2009, and labelled that reading judgement. The model here is fitted on the 2008 calls only, and its average prediction barely moves: 0.049 in March, 0.048 in April, 0.047 in May and 0.046 in June. That is the pattern that the reading predicts. The output shows the pattern, not its cause.

Here the model is fitted on the 2008 calls, 27,690 of them. It fits isotonic regression, the method that the rule selected on May, on the four forward months, 9,249 calls, June included. The later calls, July 2009 to November 2010, are scored once. They are this chapter's final claim, and every later number in this section is for those calls.

The output follows the later calls through the calibrator: the rate, the mean prediction and the ranking before and after, then where those calls fall against the range that the calibrator was fitted on.

Example `base-rate-shift` (Python 3.13.16 · imbalanced-learn 0.14.2 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Fit the model on the 2008 calls, calibrate it on March to June 2009, and score the later calls, before and after.

This is the chapter's final claim: its later calls are July 2009 to November 2010, scored once. The base model is
chapter 5's final logistic regression fitted on the 2008 calls only. The calibrator is `isotonic`, the method
`calibrators-compared` chose, fitted on the forward months' calls, which all come before the later calls. The
probability scores are pooled over the calls they cover; the ranking score is the within-month ROC AUC, as elsewhere.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
import numpy as np

from lib import report, splits
from lib.calibration import calibrate, calibration_month_rows, later_call_rows
from lib.data import CATEGORICAL, MONTH, NUMERIC, TARGET, development_mask, load_calls
from lib.linear import make_final_logistic

CALIBRATOR = "isotonic"  # the method `calibrators-compared` chose by its rule
HONEST = list(NUMERIC) + list(CATEGORICAL)
df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()
X = dev[HONEST]

base = make_final_logistic().fit(X[months < "2009-01"], y[months < "2009-01"])
forward = np.isin(months, splits.FORWARD_MONTHS)
calibrator = calibrate(base, X[forward], y[forward], CALIBRATOR)
report.show("calls the base model trained on (2008)", report.count((months < "2009-01").sum()))
report.show("calls the calibrator was fitted on (2009-03 to 2009-06)", report.count(forward.sum()))
# The calibrator was fitted on these months, so their after values are in-sample.
for label, text in calibration_month_rows(base, calibrator, X, y, months, splits.FORWARD_MONTHS):
    report.show(label, text)

later = splits.later_rows(df, "base-rate-shift")  # July 2009 to November 2010, scored once
for label, text in later_call_rows(base, calibrator, later[HONEST], later[TARGET].to_numpy(),
                                   later[MONTH].to_numpy(), X[forward]):
    report.show(label, text)
```

Output:

```text
calls the base model trained on (2008): 27,690
calls the calibrator was fitted on (2009-03 to 2009-06): 9,249
observed rate, 2009-03: 0.447
mean predicted before calibration, 2009-03: 0.049
mean predicted after calibration, 2009-03: 0.415
observed rate, 2009-04: 0.180
mean predicted before calibration, 2009-04: 0.048
mean predicted after calibration, 2009-04: 0.181
observed rate, 2009-05: 0.090
mean predicted before calibration, 2009-05: 0.047
mean predicted after calibration, 2009-05: 0.121
observed rate, 2009-06: 0.369
mean predicted before calibration, 2009-06: 0.046
mean predicted after calibration, 2009-06: 0.133
later calls, count: 4,249
later calls, base rate: 0.458
later calls, mean predicted before calibration: 0.042
later calls, mean predicted after calibration: 0.026
later calls, Brier score before calibration: 0.421
later calls, Brier score after calibration: 0.436
later calls, within-month ROC AUC, before calibration: 0.646 (95% interval 0.629 to 0.663)
later calls, within-month ROC AUC, after calibration: 0.558 (95% interval 0.548 to 0.569)
later calls, within-month ROC AUC, after minus before: -0.087 (95% interval -0.102 to -0.073; established)
later calls, within-month ROC AUC, after with ties broken by before: 0.646
calibrator fitted range, base scores: 0.043 to 0.052
later calls below the fitted range: 2,834
later calls above the fitted range: 0
calibrated value below the fitted range: 0.000
fitting calls at the lowest step: 4
later calls at the lowest step: 3,026
later calls at the lowest step, subscribed share: 0.456
later calls, distinct base probabilities: 4,177
later calls, distinct calibrated probabilities: 14
```

On the later calls the calibrator moves the probabilities further from the rate, not nearer to it. The later base rate is 0.458. Before calibration the mean prediction is 0.042, and after it is 0.026. The Brier score goes from 0.421 to 0.436. Both are pooled over the 4,249 later calls, and the Brier change mixes the level with the ties described below. No interval was computed for this change.

The ranking is scored within each month, as every ranking score from chapter 3 on is. Before calibration, the within-month ROC AUC on the later calls is 0.646 (95% interval 0.629 to 0.663). After calibration it is 0.558 (95% interval 0.548 to 0.569), and the paired difference is -0.087 (95% interval -0.102 to -0.073; established). Calibration made the order inside the months worse, and the difference is established.

The reason is in where the later calls fall. The calibrator was fitted on base scores from 0.043 to 0.052, and 2,834 of the 4,249 later calls score below that range; 0 score above it. Below its range, isotonic regression keeps the value of its lowest step, and here that value is 0.000, from a step that rests on 4 fitting calls. So 3,026 later calls get a probability of exactly zero, and 0.456 of them subscribed. The same steps explain the ranking's fall. A step function that never falls cannot reorder calls; it can only tie them, and the later calls' 4,177 distinct probabilities become 14. With the ties broken by the uncalibrated score, the within-month ROC AUC is 0.646, the same as before calibration.

Three things follow for a team, and the output tests none of them outright. The first is to watch the base rate. Across four months it ranged from 0.090 to 0.447, so a team that read the rate of its most recent calls each month would see the last month's rate move before it scored the next. The second is to keep the order separate from the level. On these calls the uncalibrated order held up, and a [call budget](#a-call-budget-instead-of-a-threshold) uses only the order. The third is to refit the calibrator on the most recent calls. That is the obvious next step, but no example here refits it on the most recent months, so this chapter does not claim that it works.

**Working rule:** Score a calibrator on calls after its fit, before and after, and check that those calls' scores fall inside the range it was fitted on. Read the ranking as well as the Brier score. If the ranking falls, rank with the uncalibrated model, and use the calibrated probabilities only where they have been checked.

## Expected value per call {#expected-value-per-call}

At what probability does a call pay, and what cut-off does the value of a call support?

**Expected value** is the average result of a decision over many repeats: the value of each possible outcome times its probability, added up. For a sales offer, it is the chance of a sale times the profit, minus the cost of the offer. A call is such an offer. This book values a subscription at 8 illustrative units and a call at 1 unit, whether or not the client subscribes. The expected value of a call is then eight times p, minus 1, where p is the probability that the client subscribes. The call pays when that is above zero, which is when p is above 1/8. That gives a threshold of 0.125, and this is the only place the book states it. [Elkan (2001)](https://cseweb.ucsd.edu/~elkan/rescale.pdf) gives the general form of such a cut-off for any pair of costs. The rule also assumes that p is a calibrated probability, because a threshold is only as good as the probabilities it is applied to.

A threshold has to be set before the month it is used on, so May's probabilities come from the forward fold for May: the carried model fitted on the 30,430 calls before May and scored on May's 5,794 calls. The example sets the value rule's cut-off against three others: the best on a grid from 0.05 to 0.50 in steps of 0.01, found on May with May's outcomes in hand; the threshold that scikit-learn's `TunedThresholdClassifierCV` picks when it is fitted on the calls before May, as a team could fit it; and, for comparison only, the same tuner fitted on May's own calls by shuffled folds.

Example `threshold-for-value` (Python 3.13.16 · imbalanced-learn 0.14.2 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Compare the threshold the value rule implies with the thresholds the calibration month's value supports.

A call is worth 8 units if the client subscribes, and costs 1 unit whether or not it does, so it pays when its
probability is above 1/8 = 0.125. That rule assumes calibrated probabilities. The May probabilities are the forward
fold for May: a model fitted on every call before May and scored on May. A threshold tuner fitted on the same calls
before May searches the same grid and gives its threshold for May. The grid best on May itself is in-sample, and a
separate comparison fits the tuner on May's own calls by shuffled folds. Values are in illustrative units.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib import report
from lib.calibration import threshold_rows
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls

HONEST = list(NUMERIC) + list(CATEGORICAL)
df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()
X = dev[HONEST]

for label, text in threshold_rows(X, y, months):
    report.show(label, text)
```

Output:

```text
threshold tuner fitted on, calls before 2009-05: 30,430
base rate, calls the tuner was fitted on: 0.063
May calls scored by the forward model: 5,794
May calls between 0.100 and the value rule threshold: 5,556
value rule, threshold: 0.125
value rule, value (illustrative units): 274
value rule, calls: 238
value rule calls, mean predicted probability: 0.178
value rule calls, observed subscription rate: 0.269
grid best in-sample on May, threshold: 0.130
grid best in-sample on May, value (illustrative units): 260
grid best in-sample on May, calls: 164
tuner fitted before May, threshold: 0.500
tuner fitted before May, value on May (illustrative units): 0
tuner fitted before May, calls on May: 0
tuner fitted on May's calls by shuffled folds, threshold: 0.100
share of 2009-03 calls called at the value rule threshold: 0.000
share of 2009-04 calls called at the value rule threshold: 0.544
share of 2009-05 calls called at the value rule threshold: 0.041
share of 2009-06 calls called at the value rule threshold: 0.101
top tenth of May, calls: 579
top tenth of May, subscriptions found: 106
top tenth of May, value (illustrative units): 269
forward grid best, threshold: 0.120
forward grid best, value (illustrative units): 1,184
forward grid best, calls: 5,336
forward May probability, lowest: 0.109
forward May probability, highest: 0.209
```

On May the value rule calls few clients, and the clients it calls subscribe more often than their probabilities say. At the rule's threshold of 0.125 the rule calls 238 calls, worth 274 illustrative units. Those calls have a mean predicted probability of 0.178 and subscribed at 0.269, so the probabilities are too low exactly where the threshold acts, and the rule's arithmetic, which assumes calibrated probabilities, does not describe these calls.

May's probabilities run from 0.109 to 0.209, and 5,556 of May's calls lie between 0.100 and the rule's threshold, so a lower cut-off would call thousands more clients. In hindsight the grid's best on May is 0.130, calling 164 calls worth 260 illustrative units. The grid's best is not the rule's threshold, and the two call different numbers of clients.

Fitted on the calls before May, whose base rate is 0.063, the tuner picks 0.500. No May call has a forward probability that high, so on May it calls 0 clients and is worth 0. Fitted on May's own calls by shuffled folds, it picks 0.100. That uses May's outcomes, which no team has before May is over, so this cut-off is a comparison in hindsight, not a choice the team could have made.

The same cut-off calls very different shares of different months. At the value rule's threshold, it calls 0.000 of March's calls, 0.544 of April's, 0.041 of May's and 0.101 of June's. Set beside the months' base rates, 0.447 in March and 0.369 in June, those shares do not follow the rate. Chosen in hindsight on the four forward months pooled, the grid's best on the uncalibrated probabilities is 0.120, which calls 5,336 of the 9,249 forward calls, worth 1,184 illustrative units. May's best calls 164 of its 5,794 calls. A cut-off is a claim about the probabilities of the months it was chosen on.

## A call budget instead of a threshold {#a-call-budget-instead-of-a-threshold}

What does a team give up when it sets the number of calls it will make, instead of the probability at which it calls?

A call budget, the rule from [subscriptions per budget](#subscriptions-per-budget), is a ranking rule. It needs only the order of the calls, not their size, so it does not depend on the probabilities being right. A threshold is a probability rule, and it is only as good as the probabilities it is applied to. The two give up different things.

On [May's forward probabilities](#expected-value-per-call), the top tenth of the calls is 579 calls. They hold 106 subscriptions and are worth 269 illustrative units, against 274 for the value rule's 238 calls. On May the budget makes more calls and earns a little less. What a budget gives up is the link between the number of calls and what a call is worth, so its size has to be set by the team's capacity or by value, and ten percent was not chosen by value.

What the budget keeps is the order. Its calls are the top of the list whatever the size of the probabilities, so it does not need the level to hold when the base rate moves. That is what it gains. A budget calls the same share of every month, where the value rule's cut-off called from 0.000 to 0.544 of a month's calls. On the later calls, the uncalibrated order scored 0.646 (95% interval 0.629 to 0.663) within month, and the calibrated order scored 0.558 (95% interval 0.548 to 0.569). A team that budgets on the order keeps the first of those, and breaking the calibrated model's ties by the uncalibrated score gives back 0.646. The budget also fixes the number of calls, so the team's capacity sets the cost, and the value depends on how well the order ranks.

**Working rule:** When the probabilities have not been checked for the months that the team will call in, set the number of calls the team can make and rank by the model's order. Set a threshold only where the probabilities were checked on months like the one it will be used in, and count the calls it makes before relying on its value.

## Resampling and the probabilities {#imbalance-and-resampling}

Does reweighting or resampling the rare label change the probabilities, the ranking, or both?

**Class imbalance** is when the classes that a model has to tell apart are far from equal in number, such as a few fraudulent payments among thousands of honest ones. A model that never predicts the rare class is then right most of the time. Here the forward calls subscribe at a rate of 0.147. Two remedies are common, one that reweights the rows and one that adds to them.

Class weights are numbers that make some classes count more than others in the loss that a model is trained on. They are used when one class is rare, so that the model does not learn to ignore it. Here they count each subscriber more heavily.

SMOTENC is a method for training data where one class is rare: it creates artificial examples of that class from similar real ones. It extends SMOTE, which handles only numeric columns, to tables that also have categorical ones. The idea is the one that [Chawla and colleagues (2002)](https://www.jair.org/index.php/jair/article/view/10302) introduced for SMOTE. Here the method comes from imbalanced-learn, and the artificial examples are synthetic subscribers. Resampling happens only inside each training fold, and the pipeline resamples only when it is fitted, so a month that is scored keeps its own calls.

Run it to compare the plain logistic regression with class weights and with SMOTENC, on the same forward folds.

Example `resampling-and-probabilities` (Python 3.13.16 · imbalanced-learn 0.14.2 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Compare three ways of meeting a rare label on the forward folds: plain, class weights, and synthetic subscribers.

The base model is chapter 5's final logistic regression. Its variants are: `class_weight="balanced"` on the same
logistic regression; and SMOTENC, which adds synthetic subscribers to each training fold (with the categories coded as
whole numbers and then one-hot encoded, as in chapter 5) before the same logistic regression. Resampling happens only
inside the training folds. The probabilities are scored by their level (the mean prediction against the observed rate,
pooled); the ranking is scored within each forward month, with its paired difference against the plain model.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib import report
from lib.calibration import balanced_logistic, smote_pipeline
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.features import ordinal_codes
from lib.linear import forward_rows, forward_scores, make_final_logistic, print_difference, print_score

HONEST = list(NUMERIC) + list(CATEGORICAL)
df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()
X = dev[HONEST]
codes = dev[list(NUMERIC)].join(ordinal_codes(dev, CATEGORICAL))
y_fwd, _ = forward_rows(y, months)
report.show("observed rate, forward calls", report.rate(y_fwd.mean()))

plain = forward_scores(make_final_logistic, X, y, months)
balanced = forward_scores(balanced_logistic, X, y, months)
smote = forward_scores(lambda: smote_pipeline(sampling_strategy=0.5), codes, y, months)
for label, scores in (("plain", plain), ("class_weight balanced", balanced), ("SMOTENC, sampling_strategy 0.5", smote)):
    report.show(f"{label}, mean predicted probability, forward calls", report.rate(scores.mean()))
    print_score(f"{label}, within-month forward ROC AUC", y, months, scores)
print_difference("class_weight balanced minus plain", y, months, balanced, plain)
print_difference("SMOTENC minus plain", y, months, smote, plain)
```

Output:

```text
observed rate, forward calls: 0.147
plain, mean predicted probability, forward calls: 0.119
plain, within-month forward ROC AUC: 0.636 (95% interval 0.618 to 0.653; 9,249 calls)
class_weight balanced, mean predicted probability, forward calls: 0.709
class_weight balanced, within-month forward ROC AUC: 0.629 (95% interval 0.612 to 0.646; 9,249 calls)
SMOTENC, sampling_strategy 0.5, mean predicted probability, forward calls: 0.527
SMOTENC, sampling_strategy 0.5, within-month forward ROC AUC: 0.600 (95% interval 0.582 to 0.618; 9,249 calls)
class_weight balanced minus plain: -0.0063 (95% interval -0.0129 to 0.0003; 9,249 calls)
verdict: no difference that this data can show: the paired interval includes 0
SMOTENC minus plain: -0.036 (95% interval -0.049 to -0.022; 9,249 calls)
verdict: established: the paired interval excludes 0
```

Class weights and resampling change the class balance that the model learns, which raises its probabilities, and that is the level shift printed. Class weights change the level a great deal and the ranking very little. The mean prediction goes from 0.119 to 0.709, against an observed rate of 0.147. The within-month ROC AUC is 0.636 (95% interval 0.618 to 0.653; 9,249 calls) for the plain model and 0.629 (95% interval 0.612 to 0.646; 9,249 calls) with class weights. The paired interval includes zero, so the verdict is no difference that these calls can show.

SMOTENC, as set up here on unscaled numeric columns at a ratio of 0.5, lowered the ranking. Its within-month ROC AUC is 0.600 (95% interval 0.582 to 0.618; 9,249 calls), and its paired difference from the plain model is -0.036 (95% interval -0.049 to -0.022; 9,249 calls). Its mean prediction, 0.527, is also far above the observed rate.

Neither remedy brings the level back to the rate. The plain model sits below it, and both resampled models sit above it. So resampling is not a calibration fix, and the calibration check in the earlier sections is still needed after it.

Two preprints, one from 2026 and one revised in 2026, look at this question for tree models, not for the logistic regression used here. [Liu](https://arxiv.org/abs/2606.29720) reports that SMOTE's effect on calibration is small, that random undersampling does much more damage, and that recalibration removes most of that damage. [Phelps and colleagues](https://arxiv.org/abs/2412.16209) argue that tree models trained on undersampled data should not be calibrated analytically. Both are preprints, and this chapter's examples test neither claim, so the chapter does not say which fix works.

## What goes wrong, and the decisions made {#decisions-what-goes-wrong}

A probability check holds for the months it was made on, and the failures below are the ones that this case showed.

A calibrator chosen on one month is a claim about that month. The rule selected isotonic on May; on June, the month after, temperature scaling did better, and isotonic's log loss was worse than the uncalibrated model's.

A calibrator fitted on earlier months can fail badly when the base rate moves. The isotonic calibrator tested here gave 3,026 later calls a probability of exactly zero, and 0.456 of them subscribed, because most later calls scored below the range that it was fitted on.

A fixed probability threshold calls very different shares of different months, and on May the calls that it made subscribed well above their predicted rate. A tuner fitted before May set a threshold that called nobody in May. The value the threshold earns is illustrative.

Resampling changes the level, and it does not fix the ranking. SMOTENC, as set up here, lowered the within-month ROC AUC, and class weights changed the level without a difference in the order that these calls can show. The preprints study tree models, which this chapter did not test.

Put together, the evidence points one way. With a base rate that moves this much, a fixed probability threshold calls very different shares from month to month, and a calibrator fitted on earlier months can fail badly on the months after. Ranking the calls within each month's call budget uses the part of the model that held up on the later calls: its order inside a month.

The decisions that the chapter made are these:

- The carried model is the one chapter 7's rule kept, chapter 5's final logistic regression, and the chapter calibrates and decides on that model.
- The calibrator is chosen by the rule stated before the numbers, on May, and the rule selects isotonic. On June it was not the best of the calibrators, and on the later calls it lowered the ranking.
- Where a team needs an order, it ranks with the uncalibrated model, within each month's call budget.
- The model is not read as giving chances on a later month until its calibrator has been refitted on recent calls, which this chapter did not test.
- The value rule's threshold is used only where the probabilities near it were checked on a comparable month. Otherwise the team sets a call budget and ranks within it.
- Resampling is not used as a calibration fix. Class weights made no difference to the ranking, though the level moved, and SMOTENC, as set up here, lowered it.

A probability is a claim about a month, and the check has to be made on that month.
