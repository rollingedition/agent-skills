---
title: "Machine Learning with Tabular Data"
chapter: "Set baselines and measure them"
chapter_id: set-baselines-and-measure
book: machine-learning-with-tabular-data
edition: 2027.01.1
verified: 2027-01-01
edition_code: QJTE-BQA5
canonical: https://rollingedition.com/machine-learning-with-tabular-data/set-baselines-and-measure
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Set baselines and measure them,” chapter 2 of Machine Learning with Tabular Data, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/machine-learning-with-tabular-data/set-baselines-and-measure. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Set baselines and measure them

By the end of this chapter you can score a model against rules that cost nothing, build its ranking, budget and probability measures by hand and check each one against the library, put an interval beside each score, and say whether one model is better than another on the same calls. Beyond Python and pandas for selecting columns, you need only a mean and a proportion.

Chapter 1 printed a number with nothing beside it. Its model scored 0.584 ROC AUC on the [next-months test calls](#score-the-next-months). Nothing in that chapter says whether that score is good, because nothing cheaper was scored beside it. So this chapter builds the yardstick: rules that cost nothing, scored on the same calls, with an interval beside every score.

## Frame the prediction {#frame-the-prediction}

A score only means something once the prediction behind it is pinned down: what is predicted, for which rows, and at what moment. Each row of the file is one call. The label is whether the client subscribed, and the prediction is made for each call that the team might place.

What matters most is the moment. **Prediction time** is the moment when a model is used to make a real prediction. Only information available by then may be a feature, because anything recorded later will be missing when the model is used. Here that moment is when the team picks whom to call, before the call is placed. A column that is only filled in after the call would let the model read the answer while it is being tested, and its score would promise more than the team will ever get. The list for next month is made from the record that the team holds when it makes the list, so every feature of a call has to come from that record too, and not from the call itself.

Four columns carry the baselines in this chapter. Each one is known at a different moment, and that moment sets whether a score built on it is a fair test:

| Column | When it is known | Used here by |
| --- | --- | --- |
| `age` | before the call | logistic baseline; chapter 1's model |
| `previous` | before the call: earlier contacts | logistic baseline; chapter 1's model |
| `poutcome` | before the call: earlier outcome | one-column rule; chapter 1's model |
| `campaign` | recorded at the row's call | logistic baseline; chapter 1's model |

`campaign` needs a sentence of its own: each row of the file is one call, and `campaign` counts the calls to that client in this campaign, the one in the row included, so what it can tell a list made before the calls is a question that [chapter 4](#ask-when-each-column-is-known) takes up.

`duration` is the column that no prediction time allows. The notes that come with the file say it is known only after the call, and [chapter 1 dropped it](#drop-duration) for that reason. Chapter 1's model reads the features that chapter 1 kept, which include the economic indicators. Those describe each call's period, and when each was published is the other question that chapter 4 takes up.

## Start from baselines {#start-from-baselines}

Chapter 1 had [no simpler model to compare with](#rank-calls-what-goes-wrong), so its score could not be read against anything. A **baseline** is a simple method, or the system already in use, scored on the same data with the same measure as anything new. The comparison shows whether the new one is worth its cost. Here the baselines are two rules and one simple model, scored on the same calls as chapter 1's model.

Each cheap rule sets a question for the model to answer. Against the constant, the model has to show what it adds to calling clients at random. Against the one-column rule, it has to show what it adds to the outcome of the last campaign, which costs one lookup per call. Against the logistic baseline, it has to show what it adds to a weighted sum of three columns.

This chapter uses three baselines, each cheaper than the model. A constant comes first: every call gets the base rate of the 2008 calls, so every call ties with every other, and the score ranks nothing. Next is the one-column rule. It reads `poutcome` and gives each of its levels the share of 2008 calls that subscribed. Every call with the same level gets the same score, so the rule's ranking is made of ties. Last is the logistic baseline. It reads `age`, `campaign` and `previous`, standardises each with the mean and standard deviation of the 2008 calls, and fits a logistic regression with the penalty `alpha` set to 1.0. It is a weighted sum of its three columns, turned into a probability. [Chapter 5](#a-linear-model-you-can-read) builds that model by hand, and the [penalty `alpha`](#regularisation-and-scaling) gets its own explanation there.

Chapter 1's model is the fourth row. It is still a black box in this chapter, as it was in chapter 1, and it reads many more columns than the logistic baseline. Every row is scored on the next-months test calls, from March to June 2009. Each model is fitted on the 2008 calls only, so none of them has seen the test months.

Of the three cheap rules, which do you expect to come closest to chapter 1's model in [ROC AUC](#rank-with-roc-auc), and will any pass it?

Example `baselines-scoreboard` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Score a constant, a one-column rule, a logistic baseline and chapter 1's model on the next-months test.

Every row is scored on the same calls: the March to June 2009 calls, scored by models trained on the 2008 calls. The
printed ROC AUC and average precision are the two numbers the rest of the chapter checks and measures.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib import report
from lib.baselines import scoreboard
from lib.data import TARGET, load_calls, next_months_masks
from lib.metrics import average_precision_by_hand, roc_auc_by_hand

df = load_calls()
train_mask, test_mask = next_months_masks(df)
train, test = df[train_mask], df[test_mask]
y = test[TARGET].to_numpy()
base_rate = float(y.mean())
report.show("test calls", report.count(len(test)))
report.show("test base rate", report.rate(base_rate))

for name, score in scoreboard(train, test).items():
    report.show(f"{name} ROC AUC", report.score(roc_auc_by_hand(y, score)))
    report.show(f"{name} average precision", report.score(average_precision_by_hand(y, score)))
    if name == "constant":
        # A constant score ranks nothing, and its average precision is the share of subscribed calls, the base rate.
        assert abs(average_precision_by_hand(y, score) - base_rate) < 1e-9
```

Output:

```text
test calls: 9,249
test base rate: 0.147
constant ROC AUC: 0.500
constant average precision: 0.147
poutcome rule ROC AUC: 0.591
poutcome rule average precision: 0.192
logistic baseline ROC AUC: 0.551
logistic baseline average precision: 0.192
chapter 1 model ROC AUC: 0.584
chapter 1 model average precision: 0.183
```

The cheap rule is not a weak yardstick. On these calls the one-column rule has the highest ROC AUC of the four rows, and the table gives every row's two measures on the 9,249 test calls, whose base rate is 0.147.

| Score | ROC AUC | Average precision |
| --- | --- | --- |
| Constant | 0.500 | 0.147 |
| One-column rule | 0.591 | 0.192 |
| Logistic baseline | 0.551 | 0.192 |
| Chapter 1's model | 0.584 | 0.183 |

On average precision, chapter 1's model (0.183) is below both the one-column rule and the logistic baseline (0.192). No interval stands beside these values, because only ROC AUC gets one in this chapter, so this is a reading and not an established difference. The one-column rule and the logistic baseline print the same value to three decimals, and the constant prints the base rate. The example asserts that last equality, because a constant score ranks nothing, so its one step has the base rate as its precision.

ROC AUC and average precision are the two measures that chapter 1 printed.

## Count outcomes by hand {#count-outcomes-by-hand}

A ranking becomes a list of calls only once a cut is made, and the calls at the top of the ranking are the ones made. The simplest cut is a threshold on the probability. A call is made when its probability reaches the threshold. Each call then falls into one of four groups, and the counts of those groups make a table of the decisions against the outcomes.

A **confusion matrix** is a table of counts that compares two sets of labels for the same items, usually the true class against the predicted one. The diagonal counts agreements, and every other cell counts one kind of disagreement. Here the true class is whether the client subscribed, and the predicted one is whether the call was made.

From the matrix's four counts come two rates. [Precision](#call-the-top-tenth) is the share of the calls made whose client subscribed. **Recall** is the share of all the true cases in a dataset that a model or detector finds. A fraud detector that catches 80 of 100 real frauds has a recall of 80%, however many false alarms it raises. Here the true cases are all the subscriptions in the scored set, and one of them is found when its call is made.

Start with a threshold of 0.5, the first value a reader would try, applied to the [logistic baseline](#start-from-baselines). The example also counts at a threshold of 0.05. That lower value is there only so that the table has calls in it.

Example `confusion-by-hand` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Count the calls the logistic baseline makes at two thresholds, and the precision and recall they give.

At the threshold of 0.5 the baseline makes no call at all: its highest probability is below 0.5, so precision has no
value. The threshold of 0.05 is the first one in this example that makes calls, and shows the counts and the
precision and recall they give.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib import report
from lib.baselines import logistic_baseline
from lib.data import TARGET, load_calls, next_months_masks
from lib.metrics import confusion_counts, precision_recall

df = load_calls()
train_mask, test_mask = next_months_masks(df)
train, test = df[train_mask], df[test_mask]
y = test[TARGET].to_numpy()
p = logistic_baseline(train, test)

report.show("highest probability", report.rate(p.max()))
for threshold in (0.5, 0.05):
    # A call is made when its probability reaches the threshold, so a probability equal to it is a call.
    made = (p >= threshold).astype(int)
    tp, fp, fn, tn = confusion_counts(y, made)
    label = f"threshold {threshold:.2f}"
    report.show(f"{label} true positives", report.count(tp))
    report.show(f"{label} false positives", report.count(fp))
    report.show(f"{label} false negatives", report.count(fn))
    report.show(f"{label} true negatives", report.count(tn))
    report.show(f"{label} calls made", report.count(tp + fp))
    if tp + fp == 0:
        # With no call made, precision_recall raises an error, because precision would divide by zero.
        assert tp == 0 and fp == 0
        report.show(f"{label} precision", "undefined (no call made)")
        report.show(f"{label} recall", report.rate(tp / (tp + fn)))
    else:
        precision, recall = precision_recall(y, made)
        report.show(f"{label} precision", report.rate(precision))
        report.show(f"{label} recall", report.rate(recall))
```

Output:

```text
highest probability: 0.061
threshold 0.50 true positives: 0
threshold 0.50 false positives: 0
threshold 0.50 false negatives: 1,356
threshold 0.50 true negatives: 7,893
threshold 0.50 calls made: 0
threshold 0.50 precision: undefined (no call made)
threshold 0.50 recall: 0.000
threshold 0.05 true positives: 654
threshold 0.05 false positives: 3,067
threshold 0.05 false negatives: 702
threshold 0.05 true negatives: 4,826
threshold 0.05 calls made: 3,721
threshold 0.05 precision: 0.176
threshold 0.05 recall: 0.482
```

At 0.5 the logistic baseline makes no call at all. Its highest probability is 0.061, so no call reaches the threshold. With no call made there are no true positives and no false positives, and precision has no value: there is no share of an empty set of calls. [scikit-learn's `precision_score`](https://scikit-learn.org/1.10/modules/generated/sklearn.metrics.precision_score.html) reports 0.0 here with a warning, a value that its `zero_division` argument sets, and that 0.0 is not a precision of zero. Precision prints as undefined, and recall as 0.000, because every subscription is missed. That output is not a fault in the model. It is what a threshold does when every probability sits below it.

At 0.05 the same model makes calls, and the counts are these:

| At threshold 0.05 | Called | Not called |
| --- | --- | --- |
| Subscribed | 654 | 702 |
| Did not subscribe | 3,067 | 4,826 |

The baseline makes 3,721 calls. Precision is 0.176, the share of those calls that subscribed. Recall is 0.482, the share of the subscriptions in the set that those calls found.

The point is not the value 0.05. The same ranking gives different calls at different thresholds, and a threshold that makes no calls gives no precision at all. This is why the rest of the chapter cuts the ranking by a budget, which is a share of the list, and not by a probability.

**Working rule:** When the team's limit is a number of calls, cut the ranking by that number, not by a probability. Use a threshold only once its probabilities have been checked, and count the calls it makes before you read its precision.

## Rank with ROC AUC {#rank-with-roc-auc}

A threshold measures one cut of the list. The measure that reads the whole ranking is ROC AUC, which chapter 1 glossed in one sentence and this section counts.

Pick one subscriber and one other call from the test set at random. A ranking is useful when the subscriber is more likely to score higher than the other call. ROC AUC measures that likelihood over every such pair, so it reads the whole list and not one cut of it.

**ROC AUC** is a score for how well a model ranks cases: the chance that a randomly chosen positive case gets a higher score than a randomly chosen negative one, with a tie counting half. At 0.5 the ranking is no better than guessing, and at 1.0 it is perfect. Here the positive cases are the subscribers. [Hanley and McNeil (1982)](https://doi.org/10.1148/radiology.143.1.7063747) describe the area under the ROC curve as that same probability.

To count it, take every pair of one subscribed call and one other call. A pair is right when the subscribed call scores higher, and it counts as half right when the two scores are equal. ROC AUC is the share of all pairs that come out right. Because the count is over pairs, it does not depend on where a cut falls, and it does not depend on the size of the probabilities, only on their order.

The count does not need every pair. Number the calls from 1 to n, from the lowest score up, giving each group of tied calls the average of its numbers. Add up the subscribers' numbers and subtract `n1 * (n1 + 1) / 2`, the smallest sum they could make, where `n1` is the number of subscribers. What is left counts the pairs in which the subscriber scores higher, with a tie counting half. Divide it by `n1 * n0`, where `n0` is the number of other calls. In one line, `ROC AUC = (sum of the subscribers' numbers - n1 * (n1 + 1) / 2) / (n1 * n0)`.

The hand versions are functions in `lib/metrics.py`, the book's shared module for scores, and `roc_auc_by_hand` is the count above in a few lines.

Example `auc-by-hand` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Check the hand-built ROC AUC against scikit-learn's `roc_auc_score` on the four scores of the scoreboard.

The rank formula and the library agree to within a floating-point rounding, so the largest difference prints as 0.000.
The pair count is the number the ROC AUC is a share of: each pair of one subscribed call and one other call.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib import report
from lib.baselines import scoreboard
from lib.data import TARGET, load_calls, next_months_masks
from lib.metrics import roc_auc_by_hand
from sklearn.metrics import roc_auc_score

df = load_calls()
train_mask, test_mask = next_months_masks(df)
train, test = df[train_mask], df[test_mask]
y = test[TARGET].to_numpy()

subscribed = int(y.sum())
other = len(y) - subscribed
report.show("subscribed calls", report.count(subscribed))
report.show("other calls", report.count(other))
report.show("pairs (subscribed times other)", report.count(subscribed * other))

largest = 0.0
for name, score in scoreboard(train, test).items():
    by_hand = roc_auc_by_hand(y, score)
    by_library = roc_auc_score(y, score)
    largest = max(largest, abs(by_hand - by_library))
    report.show(f"{name} ROC AUC by hand", report.score(by_hand))
    report.show(f"{name} ROC AUC by library", report.score(by_library))
report.show("largest difference", report.score(largest))
# The two computations differ only by rounding in the last digits of a float, never by a rank.
assert largest < 1e-9
```

Output:

```text
subscribed calls: 1,356
other calls: 7,893
pairs (subscribed times other): 10,702,908
constant ROC AUC by hand: 0.500
constant ROC AUC by library: 0.500
poutcome rule ROC AUC by hand: 0.591
poutcome rule ROC AUC by library: 0.591
logistic baseline ROC AUC by hand: 0.551
logistic baseline ROC AUC by library: 0.551
chapter 1 model ROC AUC by hand: 0.584
chapter 1 model ROC AUC by library: 0.584
largest difference: 0.000
```

The test calls hold 1,356 subscribed calls and 7,893 others, so there are 10,702,908 pairs to count. The count runs over the ranks of the calls, not over each pair. It is then checked against scikit-learn's `roc_auc_score` on all four scores. The largest difference between the two is 0.000 at three decimals, and the code asserts that it is smaller than one billionth. The hand count and the library agree, so the scoreboard's ROC AUC values are the ones a reader would get from the library.

The other measure from chapter 1 reads the ranking in a different way. **Average precision** is a score for a ranked list. At each positive case, take the share of positive cases among all the cases down to that point, then average those shares over the positive cases. It is high when the positive cases come first. Here the list is the ranked calls and the positive cases are the subscribers. Calls that share a score are reached together.

That last point matters for the rule. A constant score reaches every call at once, so its one step has the base rate as its precision, and its average precision is the base rate. The one-column rule has only a few distinct scores, so its subscribers are reached in a few large steps rather than one call at a time.

## Average precision, log loss and the Brier score {#precision-log-loss-brier}

A ranking measure reads only the order of the scores, so it cannot show whether the probabilities are right. Give every call twice the probability another model gives it, and the two rank the calls in the same way, but their log losses and Brier scores differ.

**Log loss** is a score for predicted probabilities: the average of the negative logarithm of the probability that the model gave to what happened. Lower is better, and a confident wrong prediction costs far more than a hesitant one. In symbols, each call's loss is `-(y * log(p) + (1 - y) * log(1 - p))`, where `y` is 1 for a subscriber and 0 otherwise and `p` is the probability, and the log loss is its mean over the calls. The costly calls are the ones that subscribed after getting a low probability, and the ones that did not subscribe after getting a high one. A probability of exactly 0 for a subscriber would give an infinite loss, so scikit-learn keeps every probability between machine epsilon and one minus machine epsilon, as its [log loss page](https://scikit-learn.org/1.10/modules/generated/sklearn.metrics.log_loss.html) describes. The hand version clips in the same way, so the two can agree.

The **Brier score** is a score for predicted probabilities: the average squared difference between each probability and what happened, counted as 1 if the event occurred and 0 if not. It runs from 0 for a perfect forecast to 1 for the worst possible one. In symbols, it is the mean of `(p - y) ** 2`, where `p` is the predicted probability and `y` is 0 or 1. Chapter 8 uses both to test [whether a model's probabilities are right](#are-the-probabilities-right).

At scikit-learn 1.10.0, the probabilities are passed as `y_proba`. The older name, `y_pred`, was deprecated in version 1.9 and will be removed in version 1.11, so this book passes `y_proba` in every call.

Example `loss-by-hand` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Check the hand-built average precision, log loss and Brier score against scikit-learn, for two models.

The logistic baseline and chapter 1's model are scored on the same next-months test calls. The hand versions clip
the probabilities at float64 machine epsilon, as scikit-learn does, so the two agree to rounding. The largest
difference per metric is printed, and it prints as 0.000 for each.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib import report
from lib.baselines import first_model_probabilities, logistic_baseline
from lib.data import TARGET, load_calls, next_months_masks
from lib.metrics import average_precision_by_hand, brier_by_hand, log_loss_by_hand
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss

df = load_calls()
train_mask, test_mask = next_months_masks(df)
train, test = df[train_mask], df[test_mask]
y = test[TARGET].to_numpy()

models = {
    "logistic baseline": logistic_baseline(train, test),
    "chapter 1 model": first_model_probabilities(train, test),
}
largest = {"average precision": 0.0, "log loss": 0.0, "Brier score": 0.0}
for name, p in models.items():
    # scikit-learn takes the probabilities as `y_proba`; `y_pred` is deprecated.
    pairs = {
        "average precision": (average_precision_by_hand(y, p), average_precision_score(y, p)),
        "log loss": (log_loss_by_hand(y, p), log_loss(y, y_proba=p)),
        "Brier score": (brier_by_hand(y, p), brier_score_loss(y, y_proba=p)),
    }
    for metric, (by_hand, by_library) in pairs.items():
        largest[metric] = max(largest[metric], abs(by_hand - by_library))
        report.show(f"{name} {metric} by hand", report.score(by_hand))
        report.show(f"{name} {metric} by library", report.score(by_library))
for metric, difference in largest.items():
    report.show(f"largest difference {metric}", report.score(difference))
    assert difference < 1e-9
```

Output:

```text
logistic baseline average precision by hand: 0.192
logistic baseline average precision by library: 0.192
logistic baseline log loss by hand: 0.491
logistic baseline log loss by library: 0.491
logistic baseline Brier score by hand: 0.135
logistic baseline Brier score by library: 0.135
chapter 1 model average precision by hand: 0.183
chapter 1 model average precision by library: 0.183
chapter 1 model log loss by hand: 0.509
chapter 1 model log loss by library: 0.509
chapter 1 model Brier score by hand: 0.135
chapter 1 model Brier score by library: 0.135
largest difference average precision: 0.000
largest difference log loss: 0.000
largest difference Brier score: 0.000
```

[Average precision](#rank-with-roc-auc), log loss and the Brier score are each computed by hand and by the library, for the logistic baseline and chapter 1's model, on the same test calls. The largest difference is 0.000 for average precision, 0.000 for log loss and 0.000 for the Brier score. Every hand version matches its library function on both models.

On these calls the logistic baseline has the lower log loss, 0.491 against 0.509 for chapter 1's model. The two models print the same Brier score to three decimals, 0.135. Neither difference has an interval, so neither is established; the chapter's [paired comparison](#compare-on-the-same-calls), at its end, is made on ROC AUC.

## Subscriptions per budget {#subscriptions-per-budget}

The team can make only so many calls, so it needs the subscriptions that the top of its list finds. A score for the whole list says less about that.

In this book, a **call budget** is the number or share of people on a list that a team can phone. When a model ranks the list, the team calls from the top until the budget runs out, so the budget sets the cut-off. This chapter gives each budget as a share of the calls, as [chapter 1](#call-the-top-tenth) did with its informal top tenth.

A budget's calls can then be set against calls made at random. **Lift** measures how much richer in positive cases a model's top picks are than cases chosen at random: the share of positives among the picks divided by the share overall. A lift of 3 means that the picks hold about three times as many positive cases as a random pick of the same size. Here the picks are the calls that the budget makes, so lift at a budget is their precision divided by the base rate of the same set.

Example `budget-curve` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Count the subscriptions found, the precision and the lift in the top calls of three scores, at three budgets.

A budget is the share of calls the team can make, taken from the top of each model's ranking. Lift is the precision
at the budget divided by the base rate of the test calls. Where a score has tied calls at the cut, the number of
tied calls is printed, because the calls the budget leaves out are then decided by row order. The count with the tied
calls credited at their group's rate is printed too: that is the average over a random tie-break, and it equals the
plain count where no call is tied at the cut.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
import numpy as np
from lib import report
from lib.baselines import one_column_rule, logistic_baseline, first_model_probabilities
from lib.data import TARGET, load_calls, next_months_masks
from lib.metrics import found_at_budget, rank_order, budget_size

df = load_calls()
train_mask, test_mask = next_months_masks(df)
train, test = df[train_mask], df[test_mask]
y = test[TARGET].to_numpy()
base_rate = float(y.mean())
report.show("test base rate", report.rate(base_rate))

models = {
    "poutcome rule": one_column_rule(train, test, "poutcome"),
    "logistic baseline": logistic_baseline(train, test),
    "chapter 1 model": first_model_probabilities(train, test),
}
ties_shared = {}
for share in (0.05, 0.10, 0.20):
    report.show(f"top {share:.2f} calls", report.count(budget_size(len(y), share)))
    for name, score in models.items():
        calls, found, precision = found_at_budget(y, score, share)
        # The score of the last call inside the budget, and how many calls share that score.
        cut_score = score[rank_order(score)[calls - 1]]
        tied = int(np.sum(score == cut_score))
        report.show(f"top {share:.2f} {name} subscriptions found", report.count(found))
        report.show(f"top {share:.2f} {name} precision", report.rate(precision))
        report.show(f"top {share:.2f} {name} lift", report.score(precision / base_rate))
        report.show(f"top {share:.2f} {name} calls tied at the cut", report.count(tied))
        # Calls tied at the cut are credited at their group's rate, which a random tie-break gives on average.
        above = score > cut_score
        shared = y[above].sum() + (calls - above.sum()) * y[score == cut_score].mean()
        ties_shared[(share, name)] = shared
        report.show(f"top {share:.2f} {name} subscriptions found, ties shared", f"{shared:,.1f}")
        report.show(f"top {share:.2f} {name} lift, ties shared", report.score(shared / calls / base_rate))
# At the 0.20 budget the rule and chapter 1's model find the same subscriptions once their ties are shared.
assert abs(ties_shared[(0.20, "poutcome rule")] - ties_shared[(0.20, "chapter 1 model")]) < 0.05
```

Output:

```text
test base rate: 0.147
top 0.05 calls: 462
top 0.05 poutcome rule subscriptions found: 211
top 0.05 poutcome rule precision: 0.457
top 0.05 poutcome rule lift: 3.115
top 0.05 poutcome rule calls tied at the cut: 6,497
top 0.05 poutcome rule subscriptions found, ties shared: 156.9
top 0.05 poutcome rule lift, ties shared: 2.316
top 0.05 logistic baseline subscriptions found: 122
top 0.05 logistic baseline precision: 0.264
top 0.05 logistic baseline lift: 1.801
top 0.05 logistic baseline calls tied at the cut: 114
top 0.05 logistic baseline subscriptions found, ties shared: 123.2
top 0.05 logistic baseline lift, ties shared: 1.818
top 0.05 chapter 1 model subscriptions found: 93
top 0.05 chapter 1 model precision: 0.201
top 0.05 chapter 1 model lift: 1.373
top 0.05 chapter 1 model calls tied at the cut: 2
top 0.05 chapter 1 model subscriptions found, ties shared: 93.0
top 0.05 chapter 1 model lift, ties shared: 1.373
top 0.10 calls: 925
top 0.10 poutcome rule subscriptions found: 313
top 0.10 poutcome rule precision: 0.338
top 0.10 poutcome rule lift: 2.308
top 0.10 poutcome rule calls tied at the cut: 6,497
top 0.10 poutcome rule subscriptions found, ties shared: 229.3
top 0.10 poutcome rule lift, ties shared: 1.691
top 0.10 logistic baseline subscriptions found: 216
top 0.10 logistic baseline precision: 0.234
top 0.10 logistic baseline lift: 1.593
top 0.10 logistic baseline calls tied at the cut: 130
top 0.10 logistic baseline subscriptions found, ties shared: 216.4
top 0.10 logistic baseline lift, ties shared: 1.596
top 0.10 chapter 1 model subscriptions found: 187
top 0.10 chapter 1 model precision: 0.202
top 0.10 chapter 1 model lift: 1.379
top 0.10 chapter 1 model calls tied at the cut: 1
top 0.10 chapter 1 model subscriptions found, ties shared: 187.0
top 0.10 chapter 1 model lift, ties shared: 1.379
top 0.20 calls: 1,850
top 0.20 poutcome rule subscriptions found: 431
top 0.20 poutcome rule precision: 0.233
top 0.20 poutcome rule lift: 1.589
top 0.20 poutcome rule calls tied at the cut: 6,497
top 0.20 poutcome rule subscriptions found, ties shared: 374.0
top 0.20 poutcome rule lift, ties shared: 1.379
top 0.20 logistic baseline subscriptions found: 392
top 0.20 logistic baseline precision: 0.212
top 0.20 logistic baseline lift: 1.445
top 0.20 logistic baseline calls tied at the cut: 135
top 0.20 logistic baseline subscriptions found, ties shared: 393.3
top 0.20 logistic baseline lift, ties shared: 1.450
top 0.20 chapter 1 model subscriptions found: 374
top 0.20 chapter 1 model precision: 0.202
top 0.20 chapter 1 model lift: 1.379
top 0.20 chapter 1 model calls tied at the cut: 1
top 0.20 chapter 1 model subscriptions found, ties shared: 374.0
top 0.20 chapter 1 model lift, ties shared: 1.379
```

Three budgets, 0.05, 0.10 and 0.20, make 462, 925 and 1,850 calls of the test set. Each is applied to the three scores that make calls: the one-column rule on `poutcome`, the logistic baseline and chapter 1's model. The constant is left out, because every call would tie at every budget.

| Score | Found at 0.05 | Found at 0.10 | Found at 0.20 |
| --- | --- | --- | --- |
| One-column rule | 211 | 313 | 431 |
| Logistic baseline | 122 | 216 | 392 |
| Chapter 1's model | 93 | 187 | 374 |
| One-column rule, ties shared | 156.9 | 229.3 | 374.0 |

In file order the one-column rule finds the most subscriptions at every budget, and part of that lead belongs to the order and not to the rule. At 0.10 its lift is 2.308, against 1.379 for chapter 1's model. That reading is not a fair comparison, for the reason that the next paragraph gives.

The rule has one score for each level of `poutcome`, so the cut at 0.10 falls inside a tie. 6,497 calls share its score at that cut, and thousands tie at every budget. When calls share a score, the score alone cannot separate them. Ties are taken in row order, which is the order of the file, and in this file that order runs by date. The rule's calls are the first of its tied calls in the file, so the subscriptions it finds depend on which of them the order puts first. The rule's lift is shaped partly by that order. Credited at their group's rate, the tied calls give the rule 229.3 at 0.10, against 187 for chapter 1's model, and at 0.20 the two find the same.

The logistic baseline ties too, with 130 calls at 0.10. Its three columns are whole numbers, and calls with the same three values get the same probability. Chapter 1's model has 2 calls tied at the 0.05 cut and 1 at the 0.10 cut, each cut's own call included, so its ranking is almost free of ties.

**Working rule:** Count the calls tied at a budget's cut before you read its lift. When the cut falls inside a large tie, credit the tied calls inside the budget at their group's rate, or compare the whole rankings by ROC AUC, where a tie counts half.

## A score with an interval {#a-score-with-an-interval}

A score on one set of calls is one result, and another set of calls would give another. The score does not show how far it could have moved, so the next step is to put an interval beside it.

A **bootstrap interval** is a confidence interval found by resampling: draw many samples from your own data with replacement, each as large as the original, recompute the score on each, and keep the middle 95%. It shows how much a score could move by chance. Here the data is the scored calls, and the score is recomputed on 2,000 resamples of them. This book uses the bootstrap for model scores in the way that [Evaluating LLM Applications](https://rollingedition.com/evaluating-llm-applications/intervals-and-sample-size#bootstrap-over-items) explains it for scores over items. A resample with no subscribed call, or with no other call, has no ROC AUC, so the code draws it again. The count of resamples stays fixed, and the seed is fixed too, so the same interval comes out on every run.

Think of the test calls as a sample of calls like the ones in these four months. Drawing them again with replacement, as often as the bootstrap needs, shows how far the score moves when the same kinds of calls turn up in different proportions.

Each call is drawn as one unit, so the resampling treats the calls as independent. That is a limit, and [chapter 3](#validate-what-goes-wrong) takes it up.

Example `score-with-interval` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Put a 95 per cent bootstrap interval beside the ROC AUC of chapter 1's model and of the logistic baseline.

The interval resamples the next-months test calls with replacement 2,000 times, and takes the middle 95 per cent of
the ROC AUC over the resamples. Each line gives the score on the full set, its interval and the count of calls.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib import report
from lib.baselines import first_model_probabilities, logistic_baseline
from lib.data import TARGET, load_calls, next_months_masks
from lib.intervals import bootstrap_interval
from lib.metrics import roc_auc_by_hand

df = load_calls()
train_mask, test_mask = next_months_masks(df)
train, test = df[train_mask], df[test_mask]
y = test[TARGET].to_numpy()

models = {
    "chapter 1 model": first_model_probabilities(train, test),
    "logistic baseline": logistic_baseline(train, test),
}
for name, score in models.items():
    estimate = roc_auc_by_hand(y, score)
    low, high = bootstrap_interval(y, score, roc_auc_by_hand)
    report.show(
        f"{name} ROC AUC",
        f"{report.score(estimate)} (95% interval {report.score(low)} to {report.score(high)}; "
        f"{report.count(len(y))} calls)",
    )
```

Output:

```text
chapter 1 model ROC AUC: 0.584 (95% interval 0.568 to 0.599; 9,249 calls)
logistic baseline ROC AUC: 0.551 (95% interval 0.534 to 0.568; 9,249 calls)
```

The model in chapter 1 has a ROC AUC of 0.584 (95% interval 0.568 to 0.599; 9,249 calls). The logistic baseline's ROC AUC is 0.551 (95% interval 0.534 to 0.568; 9,249 calls). The two intervals meet, so these two scores alone cannot show whether the gap between them is real. Each interval is for one model alone, and shows nothing about how the two compare on the same calls.

## Compare on the same calls {#compare-on-the-same-calls}

Two separate intervals that meet, like the two in [the last section](#a-score-with-an-interval), do not settle whether two models differ. Each interval carries the spread of its own score, and ignores that both models face the same calls.

A **paired comparison** scores two systems on the same items and works on the difference for each item, or for each random sample of the items, not on two separate scores. Both face the same items, the hard ones included, so a real difference between them is easier to see. Here the items are calls. ROC AUC has no value for a single call, so the pairing happens per resample: each resample scores both models on the same resampled calls, and the difference is taken inside that resample, so the interval is for the difference itself. The calls that are hard for both cancel only as far as the two models' scores rise and fall together across resamples. [Evaluating LLM Applications](https://rollingedition.com/evaluating-llm-applications/intervals-and-sample-size#paired-comparisons) sets out the same comparison for its scores over items, and this book uses it for model scores.

Example `paired-against-baseline` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Compare chapter 1's model with the logistic baseline on the same resampled calls, in ROC AUC.

Both models are scored on each bootstrap resample of the next-months test calls, and the difference is taken inside
each resample. The paired interval for that difference is narrower than the interval for the same difference with each
model resampled on its own, as far as the two models' scores rise and fall together across resamples. The verdict is
"established" only when the paired interval excludes zero.
"""
from lib import settings, report  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib.baselines import first_model_probabilities, logistic_baseline, one_column_rule
from lib.data import TARGET, load_calls, next_months_masks
from lib.intervals import established, independent_interval, paired_interval
from lib.metrics import roc_auc_by_hand

df = load_calls()
train_mask, test_mask = next_months_masks(df)
train, test = df[train_mask], df[test_mask]
y = test[TARGET].to_numpy()
model = first_model_probabilities(train, test)
baseline = logistic_baseline(train, test)
# The one-column rule is the strongest of the cheap baselines on this test, so the model is compared with it too.
rule = one_column_rule(train, test, "poutcome")

report.show("chapter 1 model ROC AUC", report.score(roc_auc_by_hand(y, model)))
report.show("logistic baseline ROC AUC", report.score(roc_auc_by_hand(y, baseline)))
report.show("poutcome rule ROC AUC", report.score(roc_auc_by_hand(y, rule)))
for other_name, other in (("logistic baseline", baseline), ("poutcome rule", rule)):
    difference, low, high = paired_interval(y, model, other, roc_auc_by_hand)
    if other_name == "logistic baseline":
        logistic_low, logistic_high = low, high
    report.show(
        f"difference, chapter 1 model minus {other_name}",
        f"{report.score(difference)} (95% interval {report.score(low)} to {report.score(high)}; "
        f"{report.count(len(y))} calls)",
    )
    if established(low, high):
        report.show(f"verdict against {other_name}", "established: the paired interval excludes 0")
    else:
        report.show(
            f"verdict against {other_name}",
            "no difference that this data can show: the paired interval includes 0",
        )
# For contrast: each model's calls resampled on their own, so no resample is shared by the two scores.
difference, low, high = independent_interval(y, model, baseline, roc_auc_by_hand)
assert established(low, high)
report.show(
    "difference, chapter 1 model minus logistic baseline, resampled independently",
    f"{report.score(difference)} (95% interval {report.score(low)} to {report.score(high)}; "
    f"{report.count(len(y))} calls)",
)
report.show("interval width against logistic baseline, paired", report.score(logistic_high - logistic_low))
report.show("interval width against logistic baseline, resampled independently", report.score(high - low))
```

Output:

```text
chapter 1 model ROC AUC: 0.584
logistic baseline ROC AUC: 0.551
poutcome rule ROC AUC: 0.591
difference, chapter 1 model minus logistic baseline: 0.033 (95% interval 0.013 to 0.052; 9,249 calls)
verdict against logistic baseline: established: the paired interval excludes 0
difference, chapter 1 model minus poutcome rule: -0.007 (95% interval -0.024 to 0.010; 9,249 calls)
verdict against poutcome rule: no difference that this data can show: the paired interval includes 0
difference, chapter 1 model minus logistic baseline, resampled independently: 0.033 (95% interval 0.009 to 0.057; 9,249 calls)
interval width against logistic baseline, paired: 0.039
interval width against logistic baseline, resampled independently: 0.048
```

Chapter 1's model is told apart from the three-column logistic baseline. Its difference in ROC AUC is 0.033 (95% interval 0.013 to 0.052; 9,249 calls). The paired interval excludes 0, so the difference is established on these calls.

Chapter 1's model is not told apart from the one-column rule on these calls. Its difference from the rule is -0.007 (95% interval -0.024 to 0.010; 9,249 calls), and the interval includes 0. The verdict is no difference that this data can show. The rule's ROC AUC is the higher of the two, and the interval is why this chapter does not call either one better.

Pairing narrows the interval for the difference. Scored on the same resampled calls, it is 0.039 wide. With each model's calls resampled on their own, it is 0.048 wide, and it also excludes 0. So on these calls the verdict against the logistic baseline does not rest on the pairing. Where two models are closer, the narrower interval is the one that can tell them apart.

**Working rule:** Compare two models on the same calls with a paired comparison, and call the difference established only when its interval excludes 0. Two separate intervals that meet are not evidence either way.

## What goes wrong {#baselines-what-goes-wrong}

A team that stopped here would ship three mistakes, each a failure of this method.

- The scores come from one split, the 2008 calls to fit and the next-months test calls to score, so they are not yet to be trusted. A different split can move any of them, and [chapter 3](#four-schemes-on-development) scores chapter 1's model under several ways of splitting the calls, and inside each month, which these pooled scores are not. The baselines return on those folds in chapters 5 and 6.
- The comparison is not like for like. The logistic baseline reads three numeric columns, and chapter 1's model reads many more. [Chapter 5](#when-a-linear-model-is-enough) gives the linear model every column before the two are compared again.
- The one-column rule is not told apart from chapter 1's model on these calls, so its place in the comparison is not settled. [Chapter 6](#four-libraries-same-folds) scores the rule again, on the month-by-month folds that the boosting libraries use.

The decisions made in this chapter are these:

1. Every score is reported with its 95% bootstrap interval and the count of calls it was scored on.
2. Calls are made by budget. A threshold appears only to show its counts, and a threshold that makes no calls gives no precision.
3. Two models are compared by a paired comparison on the same calls, and a difference is established only when its interval excludes 0.
4. Rankings that tie are compared by ROC AUC, and a budget's count is read with its tied calls credited at their group's rate.
5. The one-column rule is scored again beside the boosting libraries, on the [forward folds](#forward-folds-by-month).

A score is a comparison, not a grade: read it against what a cheap rule finds on the same calls, and against the interval that shows how far it could move.
