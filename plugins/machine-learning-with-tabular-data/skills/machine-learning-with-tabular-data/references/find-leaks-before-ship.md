---
title: "Machine Learning with Tabular Data"
chapter: "Find leaks before they ship"
chapter_id: find-leaks-before-ship
book: machine-learning-with-tabular-data
edition: 2027.01.1
verified: 2027-01-01
edition_code: QJTE-BQA5
canonical: https://rollingedition.com/machine-learning-with-tabular-data/find-leaks-before-ship
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Find leaks before they ship,” chapter 4 of Machine Learning with Tabular Data, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/machine-learning-with-tabular-data/find-leaks-before-ship. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Find leaks before they ship

By the end of this chapter you can ask of every column when it becomes known, measure how much each leak adds to a score, and run two checks that find leaks nobody named for them. Neither check is a proof, and the chapter says what each one can and cannot find.

A model for next month's calls scored well in the notebook, and nobody on the team could say which column carried the score. Some columns in the calls file are written only after the phone call ends. A score that reads one of them is a score the team will never get on the calls it has yet to make. [Chapter 3](#forward-folds-by-month) gave the book forward folds, so every forward score comes from a model that saw only earlier months, and a leak has a fair place to show. So this chapter builds the checks that a team runs before a score goes into a decision.

## Ask when each column is known {#ask-when-each-column-is-known}

A model may read a column only if the team had its value when it picked the client to call, which is the moment that [chapter 2](#frame-the-prediction) called prediction time. A column written during the call, or after it, breaks that rule, and the score that reads it leaks. Two terms name the danger. **Leakage** is the use, in training or testing a model, of information that would not be available at the moment of prediction, such as readings from after a forecast was made. It can make a test score look better than the model will do in use. **Target leakage** is a kind of leakage: a model learns from a column recorded after the outcome or because of it, such as a cancellation date in a model that predicts cancellations. The column gives the answer away in training and is missing when the prediction is made. Kaufman and colleagues (2011) described the same problem as information about the target that should not be "legitimately available to mine from".

The clearest case in the file is `duration`, the length of the call in seconds. The dataset's notes say it is not known before a call is performed, and [chapter 1](#drop-duration) dropped it on that ground. This section measures what keeping it would have done. Decide before the output how far one column written after the call could move the forward score.

The check runs on two schemes, because the two schemes can disagree about a leak. The random folds shuffle the development calls into five folds, and their score is pooled over the out-of-fold predictions. The forward folds score each month from March to June 2009 with a model trained only on earlier months, and each month is scored alone, and the months are combined as the [within-month ROC AUC](#forward-folds-by-month) of chapter 3. The honest features are the 19 columns known before or at the call, and `duration` is added to them in the second version.

Example `duration-leak` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Measure how much the call's `duration` adds to the forward score, and to the score on random folds.

The model is `make_hgb()` on the 19 honest features, with and without `duration`. `duration` is known only after the
call ends, so it is a leak. The forward score is the within-month ROC AUC on the forward folds (9,249 calls): each
validation month is scored alone and the months are averaged with weights equal to their calls. The pooled forward ROC
AUC is printed beside it, labelled as pooled, because it is not the forward score. The random-fold score is the pooled
out-of-fold ROC AUC over the 36,939 development calls. Each score has its 95% interval over its own calls.
"""
from lib import settings  # first, so thread limits and warnings apply before the libraries below
import numpy as np
from sklearn.metrics import roc_auc_score

from lib.data import CATEGORICAL, DURATION, MONTH, NUMERIC, TARGET, development_mask, load_calls
from lib.intervals import within_month_interval
from lib.leaks import TOO_GOOD_FLAG, auc_interval
from lib.metrics import roc_auc_by_hand, within_month
from lib.report import count, score, show
from lib.splits import FORWARD_MONTHS, fit_hgb, forward_months, forward_predictions, fold_scores, random_folds

HONEST = NUMERIC + CATEGORICAL  # the 19 features known before the call
WITH_DURATION = HONEST + [DURATION]

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
y = dev[TARGET].to_numpy().astype(int)
months = dev[MONTH].to_numpy()
forward_rows = np.isin(months, FORWARD_MONTHS)  # the calls the forward folds score, in file order
forward_y = y[forward_rows]
forward_month = forward_months(months)  # the validation month of each of those calls

show("development calls", count(len(y)))
show("forward calls", count(len(forward_y)))
show("too-good bar for a forward score", score(TOO_GOOD_FLAG))  # the module's alarm for a whole model's forward score; no column check reads it

for label, cols in (("honest 19", HONEST), ("honest 19 plus duration", WITH_DURATION)):
    X = dev[cols]

    # Random folds: every development call is scored once, by a model that did not see it.
    _, random_pooled = fold_scores(fit_hgb, X, y, random_folds(y))
    random_auc = roc_auc_score(y, random_pooled)
    low, high = auc_interval(y, random_pooled)
    show(f"random folds, {label}, pooled ROC AUC", score(random_auc))
    show(f"random folds, {label}, interval", f"{score(low)} to {score(high)}")

    # Forward folds: each call from March to June 2009 is scored by a model trained on earlier months only.
    pooled = forward_predictions(fit_hgb, X, y, months)
    show(f"forward folds, {label}, pooled ROC AUC, not the forward score", score(roc_auc_score(forward_y, pooled)))
    forward_auc = within_month(forward_y, pooled, forward_month, roc_auc_by_hand)
    low, high = within_month_interval(forward_y, pooled, forward_month, roc_auc_by_hand)
    show(f"forward folds, {label}, within-month ROC AUC", score(forward_auc))
    show(f"forward folds, {label}, within-month interval", f"{score(low)} to {score(high)}")
    assert forward_auc < TOO_GOOD_FLAG  # the prose relies on it: neither forward score reaches the bar
```

Output:

```text
development calls: 36,939
forward calls: 9,249
too-good bar for a forward score: 0.950
random folds, honest 19, pooled ROC AUC: 0.705
random folds, honest 19, interval: 0.694 to 0.717
forward folds, honest 19, pooled ROC AUC, not the forward score: 0.600
forward folds, honest 19, within-month ROC AUC: 0.546
forward folds, honest 19, within-month interval: 0.528 to 0.563
random folds, honest 19 plus duration, pooled ROC AUC: 0.953
random folds, honest 19 plus duration, interval: 0.951 to 0.956
forward folds, honest 19 plus duration, pooled ROC AUC, not the forward score: 0.794
forward folds, honest 19 plus duration, within-month ROC AUC: 0.846
forward folds, honest 19 plus duration, within-month interval: 0.836 to 0.856
```

Adding `duration` lifts both scores. The table gives each score with its interval, and the count of calls behind it.

| Scheme and calls | Honest features | Honest features plus `duration` |
| --- | --- | --- |
| Random folds on 36,939 development calls | 0.705 (interval 0.694 to 0.717) | 0.953 (interval 0.951 to 0.956) |
| Forward folds on 9,249 forward calls | 0.546 (interval 0.528 to 0.563) | 0.846 (interval 0.836 to 0.856) |

The two schemes score different rows, so compare each scheme with its own honest score and not one scheme with the other. The forward score of the honest features is the book's forward score, the one that every later chapter reports with its interval. The random score is often the one a team sees first, and it is the one that looks best. [Chapter 3](#random-folds) showed why it flatters: each model trains on calls from the same months it is graded on.

Two columns need a note before the rule is applied. The dataset's notes describe `campaign` as the number of contacts performed during this campaign for this client, including the last contact. The count of this call is therefore known at the call as the earlier count plus one, but whether this call is the last contact can depend on what happens during the call: a campaign can stop calling a client who subscribes. The book keeps `campaign` as a feature. That is judgement, not something a check measures, and its one-column within-month score is 0.508 (interval 0.491 to 0.524). No example isolates a leak in it, so this chapter does not call it one.

The economic columns raise the same kind of question. The notes give how often each indicator is updated (monthly, quarterly or daily), but they do not say when each value was published. So "known at the call" for those five columns is an assumption, which the book makes throughout. The checks in this chapter test the assumption only indirectly, through the period and the score, and no check in the book confirms it.

**Working rule:** Ask of every column when it is written, before you read any score. A column written during or after the call is a leak and stays out of the model, even when the score it adds looks like progress.

## Fit on training rows only {#fit-on-training-rows-only}

A leak can also come from preparation, when a step learns from the whole table before the table is split. A **pipeline**, in machine learning, is a chain of data preparation steps and a model, fitted together as one. When it's fitted on the training rows alone, nothing about the rows held back for testing reaches the model through its preparation. In scikit-learn, `make_pipeline` builds one, and scikit-learn's guide to [common pitfalls](https://scikit-learn.org/1.10/common_pitfalls.html) gives the same rule: fit only on training data, never on the test data. Later chapters use pipelines for the same reason.

Two preparations show the leak, and a team might fit either on the whole table without noticing. The first is a per-level mean of the label. For each level of a categorical column, it takes the share of subscribed calls among the training rows that have that level, and gives every call its level's share as a number. The level here is the combination of `job` and `education`, which is known before the call because both columns are. This is the per-level mean that [chapter 5](#cross-fitted-target-encoding) calls target encoding, and the chapter 5 version is built so that a call's own label never reaches its own number. The second is a median imputer and a scaler. The [scaler](#regularisation-and-scaling) puts the numeric columns on one size, and the imputer fills their missing cells with the median. The honest features have no empty cells, so the example sets the value 999, which the file uses for a client never contacted before, to missing, to give the imputer something to fill.

For each preparation, the example makes two versions. In the first, the preparation is fitted on all development calls before any split. For the per-level mean, that puts each validation call's own label, and the labels of later months, into the numbers. The imputer and scaler read no label, so what they take from the validation rows is their median, mean and spread. In the second, each fold fits the preparation on its training rows only. Within each preparation both versions feed the same model: the per-level mean feeds a boosted model that reads that one encoded column and nothing else, and the imputer and scaler feed a [logistic regression](#a-linear-model-you-can-read) on the nine numeric columns. The gap between the two versions' scores is the leak.

Example `fit-before-split` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Measure what fitting preparation on all development rows, before the folds, adds to a forward or random score.

Two preparations are fitted both ways: the per-level mean of the label over `job|education` (a target encoding), which
feeds `make_hgb()` as one column, and a median imputer and a scaler, which feed a logistic regression. Each gap is the
score with the preparation fitted on all development rows minus the score with it fitted inside each fold, on the same
rows, with a paired 95% interval. The forward score is the within-month ROC AUC on the forward folds (9,249 calls), with
the paired within-month interval; the random-fold score is the pooled out-of-fold ROC AUC over the 36,939 development
calls, with the paired interval over those calls.
"""
from lib import settings  # first, so thread limits and warnings apply before the libraries below
import numpy as np

from lib.data import MONTH, TARGET, development_mask, load_calls
from lib.leaks import preparation_comparisons, preparation_gaps
from lib.report import show
from lib.splits import FORWARD_MONTHS, forward_months

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
y = dev[TARGET].to_numpy().astype(int)
months = dev[MONTH].to_numpy()
forward_y = y[np.isin(months, FORWARD_MONTHS)]
forward_month = forward_months(months)

# Each preparation is fitted on all development rows (the first version) and inside each fold (the second).
for name, X_all, fit_all, X_inside, fit_inside in preparation_comparisons(dev, y):
    for label, text in preparation_gaps(name, X_all, fit_all, X_inside, fit_inside, y, months, forward_y, forward_month):
        show(label, text)
```

Output:

```text
per-level mean, forward folds, calls: 9,249
per-level mean, forward folds, within-month ROC AUC with all rows fitted: 0.546
per-level mean, forward folds, within-month ROC AUC with fit inside each fold: 0.543
per-level mean, forward folds, gap (all rows minus inside): 0.003
per-level mean, forward folds, gap interval: 0.001 to 0.006
per-level mean, forward folds, verdict: established
per-level mean, random folds, calls: 36,939
per-level mean, random folds, pooled ROC AUC with all rows fitted: 0.557
per-level mean, random folds, pooled ROC AUC with fit inside each fold: 0.555
per-level mean, random folds, gap (all rows minus inside): 0.003
per-level mean, random folds, gap interval: 0.001 to 0.004
per-level mean, random folds, verdict: established
median imputer and scaler, forward folds, calls: 9,249
median imputer and scaler, forward folds, within-month ROC AUC with all rows fitted: 0.541
median imputer and scaler, forward folds, within-month ROC AUC with fit inside each fold: 0.540
median imputer and scaler, forward folds, gap (all rows minus inside): 0.001
median imputer and scaler, forward folds, gap interval: -0.000 to 0.002
median imputer and scaler, forward folds, verdict: no difference that this data can show
median imputer and scaler, random folds, calls: 36,939
median imputer and scaler, random folds, pooled ROC AUC with all rows fitted: 0.667
median imputer and scaler, random folds, pooled ROC AUC with fit inside each fold: 0.667
median imputer and scaler, random folds, gap (all rows minus inside): -0.000
median imputer and scaler, random folds, gap interval: -0.001 to 0.000
median imputer and scaler, random folds, verdict: no difference that this data can show
```

The per-level mean leaks, but only a little. On the forward folds, the gap between the two versions is 0.003 (interval 0.001 to 0.006), and the rule from [chapter 2](#compare-on-the-same-calls) calls it established, because its interval excludes zero. Under the random folds, pooled over their out-of-fold predictions, the gap is the same size, 0.003. That one-column model is not the model of the first section, whatever its score.

The imputer and scaler do not establish a leak on these calls. Their forward gap is 0.001, with an interval of -0.000 to 0.002. The low end prints as -0.000, a hair below zero, so the interval includes zero, and the verdict reads no difference that this data can show. Under the random folds, pooled over their out-of-fold predictions, the gap is -0.000 with the same verdict. The rule to fit inside each fold therefore stands on principle and on the per-level gap, not on this one. The linear model behind these scores reaches 0.541 within month on the forward calls, close to 0.5. The comparison is about the gap between the two versions, not about how well this model ranks.

Why put preparation inside the pipeline when the per-level gap is this small? The cost of doing it is nothing: the pipeline runs the same steps on each fold, and the code is no longer. How large a leak is depends on the data. A rare level, or a column whose values the training rows barely cover, could move the score further than it moved here. That reasoning is judgement. These calls show a small gap for the per-level mean, and nothing in this example shows what a larger one would look like.

**Working rule:** Put every step that learns from the data inside a pipeline, and let the pipeline fit it on each split's training rows. Measure the gap when you want to know how much a shortcut would have cost, and keep the step inside the pipeline either way.

## Count duplicate rows across folds {#duplicate-rows-across-folds}

The duplicates check is simpler. A duplicate is a call with the same values as an earlier call in every column that is compared, and a model that has seen an identical row has seen the same inputs and the same label, though it may come from a different call. Whether a copy exists depends on which columns count, so the first question is which columns the team means by "the same call".

Example `duplicates-across-folds` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Count the exact duplicate calls, and the validation calls that have an exact copy in their training rows.

A duplicate is a call whose honest columns and label match an earlier call in every value. The count depends on the
columns compared: 1,784 extra copies on the honest columns and label, and 12 when `duration` is compared too. The copies are counted
on all 41,188 calls. Under random 5-fold the validation calls with a copy in their training part are counted over the
development calls; under forward folds, the same is counted for the forward calls. No model is fitted here.
"""
from lib import settings  # first, so thread limits and warnings apply before the libraries below
import numpy as np

from lib.data import CATEGORICAL, DURATION, MONTH, NUMERIC, TARGET, development_mask, load_calls
from lib.report import count, show
from lib.splits import FORWARD_MONTHS, forward_folds, random_folds

HONEST = NUMERIC + CATEGORICAL  # the 19 features known before the call
df = load_calls()


def extra_copies(frame, columns):
    """Return how many rows repeat an earlier row in every one of `columns`: the rows beyond each first copy."""
    return int(frame.duplicated(subset=columns, keep="first").sum())


def keys(frame, columns):
    """Return one text key per row, built from the values of `columns`, so two rows match exactly or not at all."""
    return frame[columns].astype(str).agg("\x1f".join, axis=1).to_numpy()


show("calls in the file", count(len(df)))
show("extra copies, honest 19 plus label", count(extra_copies(df, HONEST + [TARGET])))
show("extra copies, honest 19, label and duration", count(extra_copies(df, HONEST + [TARGET, DURATION])))

dev = df[development_mask(df)].reset_index(drop=True)
y = dev[TARGET].to_numpy().astype(int)
dev_keys = keys(dev, HONEST + [TARGET])
months = dev[MONTH].to_numpy()

# A validation call counts when its key appears among the training rows of its fold.
random_hits = 0
for train_index, valid_index in random_folds(y):
    train_keys = set(dev_keys[train_index])
    random_hits += sum(key in train_keys for key in dev_keys[valid_index])
show("development calls", count(len(dev)))
show("random 5-fold, validation calls with a copy in training", count(random_hits))

forward_hits = 0
forward_calls = 0
for train_index, valid_index in forward_folds(months, FORWARD_MONTHS):
    train_keys = set(dev_keys[train_index])
    forward_calls += len(valid_index)
    forward_hits += sum(key in train_keys for key in dev_keys[valid_index])
show("forward folds, calls scored", count(forward_calls))
show("forward folds, validation calls with a copy in training", count(forward_hits))
```

Output:

```text
calls in the file: 41,188
extra copies, honest 19 plus label: 1,784
extra copies, honest 19, label and duration: 12
development calls: 36,939
random 5-fold, validation calls with a copy in training: 2,662
forward folds, calls scored: 9,249
forward folds, validation calls with a copy in training: 0
```

No model is fitted here. The code counts exact copies in the file, and then it counts the validation calls that have a copy in their training rows under each scheme. Across the file, 1,784 rows repeat an earlier row on the 19 honest features, the columns known before or at the call, and the label. Under random folds, 2,662 of the 36,939 development calls have an exact copy among the training rows of their fold.

The count changes with the columns. Adding `duration` to the comparison cuts the extra copies to 12. Those 12 are the likely copies of one call. Most of the 1,784 are different calls whose coarse columns coincide, and a profile that recurs is no leak if such profiles also recur among the calls the model will score. The honest features and the label give the figure that matters for splitting, because `duration` is not known when the team picks a client. So the question of which columns make two calls equal comes before any count.

Under random folds, a matching row in training lets a model score a call whose inputs and label it has already seen, and this chapter does not measure how much that adds to the random score. Under forward folds the count is zero by construction: `month` is one of the columns compared, so a call can match only a call from its own month, and no forward fold trains on the month it scores.

**Working rule:** Count duplicates on the columns the model reads plus the label, before you split, and name those columns in the report. When rows match, check whether they are one call recorded twice or different calls that share coarse values, before you drop any.

## Score one column at a time {#one-column-at-a-time}

Some leaks sit in a single column, and the quickest way to find one is to score each column alone. A one-column model reads one column and nothing else, so its score is what that column does by itself. The check scores each of the 19 honest features, the columns known before or at the call, this way, on the forward folds, and flags each column whose score, turned round, reaches a bar set below.

A score below 0.5 means the column ranks calls the wrong way round. A column that does that reliably is informative in the other direction, so each score is printed twice: raw, and turned round, which is the larger of the score and one minus it. The raw score is never dropped.

Example `one-column-models` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Score each honest column alone on the forward folds, and list the columns a flag rule would call leaks.

Each column is the only input of a `make_hgb()`, fitted in each forward fold by `fit_hgb`. The forward score is the
within-month ROC AUC: each validation month is scored alone and the months are averaged with weights equal to their
calls, so a column that only marks the month scores 0.5. A score below 0.5 ranks the calls the wrong way round, so each
score is also printed turned round, as `max(score, 1 - score)`, and the interval (of the score, before turning) is
printed beside it. The flag rule is `ONE_COLUMN_FLAG` in `lib.leaks`: a turned-round score at or above it. The last
lines count, for each categorical column, the next-months test calls whose level never appears in the 2008 calls: a
model of that column can only guess for those calls.
"""
from lib import settings  # first, so thread limits and warnings apply before the libraries below
import numpy as np

from lib.data import CATEGORICAL, MONTH, NUMERIC, TARGET, development_mask, load_calls, next_months_masks
from lib.leaks import ONE_COLUMN_FLAG, flags, turned_round, within_month_auc_interval
from lib.metrics import roc_auc_by_hand, within_month
from lib.report import count, score, show
from lib.splits import FORWARD_MONTHS, fit_hgb, forward_months, forward_predictions

HONEST = NUMERIC + CATEGORICAL  # the 19 features known before the call

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
y = dev[TARGET].to_numpy().astype(int)
months = dev[MONTH].to_numpy()
forward_y = y[np.isin(months, FORWARD_MONTHS)]
forward_month = forward_months(months)
show("forward calls", count(len(forward_y)))

turned = {}
for column in HONEST:
    # The pooled forward predictions of a one-column model, in the order of the forward calls; scored within month.
    pooled = forward_predictions(fit_hgb, dev[[column]], y, months)
    raw = within_month(forward_y, pooled, forward_month, roc_auc_by_hand)
    turned[column] = turned_round(raw)
    low, high = within_month_auc_interval(forward_y, pooled, forward_month)
    show(f"{column}, within-month ROC AUC", score(raw))
    show(f"{column}, within-month interval", f"{score(low)} to {score(high)}")
    show(f"{column}, turned round", score(turned[column]))

# A stable sort keeps the order of HONEST for equal scores.
ranked = sorted(HONEST, key=lambda column: -turned[column])
for place, column in enumerate(ranked[:5], start=1):
    show(f"top five, place {place}", f"{column} {score(turned[column])}")

show("highest honest turned round", f"{ranked[0]} {score(turned[ranked[0]])}")
show("flag at", score(ONE_COLUMN_FLAG))
flagged = flags(turned)
show("honest columns flagged", ", ".join(flagged) if flagged else "none")

# The next-months test: a level is unseen when the 2008 calls, the training part, never have it.
train_mask, test_mask = next_months_masks(df)
train = df[train_mask]
test = df[test_mask]
show("next-months test calls", count(len(test)))
for column in sorted(CATEGORICAL):
    seen = set(train[column].astype(str))
    unseen = ~test[column].astype(str).isin(seen)
    show(f"{column}, test calls with a level unseen in 2008", count(int(unseen.sum())))
```

Output:

```text
forward calls: 9,249
age, within-month ROC AUC: 0.557
age, within-month interval: 0.538 to 0.575
age, turned round: 0.557
campaign, within-month ROC AUC: 0.508
campaign, within-month interval: 0.491 to 0.524
campaign, turned round: 0.508
pdays, within-month ROC AUC: 0.538
pdays, within-month interval: 0.529 to 0.547
pdays, turned round: 0.538
previous, within-month ROC AUC: 0.506
previous, within-month interval: 0.492 to 0.521
previous, turned round: 0.506
emp_var_rate, within-month ROC AUC: 0.500
emp_var_rate, within-month interval: 0.500 to 0.500
emp_var_rate, turned round: 0.500
cons_price_idx, within-month ROC AUC: 0.500
cons_price_idx, within-month interval: 0.500 to 0.500
cons_price_idx, turned round: 0.500
cons_conf_idx, within-month ROC AUC: 0.500
cons_conf_idx, within-month interval: 0.500 to 0.500
cons_conf_idx, turned round: 0.500
euribor3m, within-month ROC AUC: 0.502
euribor3m, within-month interval: 0.499 to 0.505
euribor3m, turned round: 0.502
nr_employed, within-month ROC AUC: 0.500
nr_employed, within-month interval: 0.500 to 0.500
nr_employed, turned round: 0.500
job, within-month ROC AUC: 0.543
job, within-month interval: 0.524 to 0.561
job, turned round: 0.543
marital, within-month ROC AUC: 0.526
marital, within-month interval: 0.509 to 0.543
marital, turned round: 0.526
education, within-month ROC AUC: 0.531
education, within-month interval: 0.513 to 0.549
education, turned round: 0.531
default, within-month ROC AUC: 0.533
default, within-month interval: 0.523 to 0.542
default, turned round: 0.533
housing, within-month ROC AUC: 0.496
housing, within-month interval: 0.479 to 0.512
housing, turned round: 0.504
loan, within-month ROC AUC: 0.499
loan, within-month interval: 0.486 to 0.512
loan, turned round: 0.501
contact, within-month ROC AUC: 0.519
contact, within-month interval: 0.512 to 0.525
contact, turned round: 0.519
month, within-month ROC AUC: 0.500
month, within-month interval: 0.500 to 0.500
month, turned round: 0.500
day_of_week, within-month ROC AUC: 0.490
day_of_week, within-month interval: 0.472 to 0.507
day_of_week, turned round: 0.510
poutcome, within-month ROC AUC: 0.529
poutcome, within-month interval: 0.513 to 0.544
poutcome, turned round: 0.529
top five, place 1: age 0.557
top five, place 2: job 0.543
top five, place 3: pdays 0.538
top five, place 4: default 0.533
top five, place 5: education 0.531
highest honest turned round: age 0.557
flag at: 0.800
honest columns flagged: none
next-months test calls: 9,249
contact, test calls with a level unseen in 2008: 0
day_of_week, test calls with a level unseen in 2008: 0
default, test calls with a level unseen in 2008: 0
education, test calls with a level unseen in 2008: 0
housing, test calls with a level unseen in 2008: 0
job, test calls with a level unseen in 2008: 0
loan, test calls with a level unseen in 2008: 0
marital, test calls with a level unseen in 2008: 0
month, test calls with a level unseen in 2008: 2,740
poutcome, test calls with a level unseen in 2008: 0
```

Keep one line from this output: no honest feature, read alone, reaches the flag. The highest turned-round score is age 0.557, against a flag at 0.800, and the honest features flagged are none.

The top five, turned round, are age 0.557, job 0.543, pdays 0.538, default 0.533 and education 0.531. The interval for the top score is 0.538 to 0.575.

Five honest columns are economic, and all five score near chance on their own. `cons_price_idx`, `cons_conf_idx`, `nr_employed` and `emp_var_rate` each score exactly 0.500, with an interval of 0.500 to 0.500. [Chapter 3](#why-months-leak) found one combination of these four values in each month, so every call in a month carries the same values, and a score that cannot separate the calls of one month comes out at exactly 0.500. `month` scores 0.500 as well, with the same zero-width interval. `euribor3m` takes different values inside a month and scores 0.502 (interval 0.499 to 0.505), which is close to chance. The rate fell from month to month, so in March, April and May every forward call lies below every value its model trained on. A tree cannot predict beyond the values it was trained on, so it gives every call in each of those months the same prediction, and each of them scores exactly 0.5. Only June's values overlap the months before it, and June's calls give the small rise above 0.5. The next section shows what the adversarial rule does with the same columns.

One limit sits outside the score: `month` is the only categorical feature with levels that the 2008 calls never had. 2,740 of the 9,249 calls from March to June 2009 carry such a level. The model treats those levels as missing, and since every call in a month carries the same level, that moves the month's scores together without reordering its calls. The other nine categorical features have no unseen levels among those calls.

The flag at 0.800 is a choice, and this book made it after it had measured the planted columns in the probes behind this chapter. The bar sits between the highest honest feature and the two planted columns that this rule catches. The book generated those columns, and they are not in the public data ([described below](#planted-leaks)), so this check cannot show that a bar chosen in advance would have caught them. Another table could need another bar. Treat the flag as the place to start a question, which is what the next sections do.

## Treat a too-good score as a question {#a-too-good-score}

A forward score close to the top of the range is a reason to read the columns before the score is reported. The book's module for the checks sets that bar at 0.950: an alarm on a whole model's score. The forward leaks in this chapter stay under it. With `duration` added, the forward score reads 0.846, a leak that the bar does not see. That is why the chapter checks columns one at a time, and does not wait for a score to look too good.

The habit matters because a leak looks like progress. In [the duration example](#ask-when-each-column-is-known) the random score with `duration` added reads 0.953, and the within-month forward score with it sits well above the honest forward score, 0.546. Each of those numbers reads as a success until someone asks when the column was written. A score that rises after one column is added is a score whose columns have not yet been read.

**Working rule:** When a score rises well above the honest features' score, read the columns before you report it, and start with the ones written last. Report the score only after each of those columns has an answer to the question of when it was known. Write the answer down beside the score, with its source, such as the dataset's notes or the team's own system log, so that a reader can check it.

## The three planted columns {#planted-leaks}

The two checks that remain run on 22 candidate columns, and three of them were planted by the book; this section says what they are.

The calls file has 25 columns. Twenty-one come from the source file, and the rest are the call's month, which the book rebuilds from row order, and three columns that were not in the source. [Chapter 1](#look-at-the-calls) said those three were planted for this chapter. The book generated them from a fixed seed, and the data card's section on planted columns gives the rule for each: `planted_followup_code` and `planted_account_opened_30d` are drawn from the outcome, so they are far more common among subscribers, while `planted_export_batch` is drawn from the period alone, with no outcome in it. So every reader gets the same columns, and every use of them in this chapter calls them planted.

`planted_followup_code` stands for a record of which follow-up was arranged after the call: `docs_sent`, `callback_booked` or `no_followup`. It is known only after the call. `planted_account_opened_30d` stands for whether the client opened an account within 30 days after the call, 1 for yes and 0 for no, so it is known only in the 30 days after the call. `planted_export_batch` stands for the batch label stamped on the export file, `batch_a` or `batch_b`, written at export, after the outcomes.

The planted columns give the checks an answer key, which a real table never supplies. The rules read each column's values and never its name, but the one-column bar was placed with these columns' scores in view ([above](#one-column-at-a-time)), and the adversarial bar met below was placed the same way, so finding the planted columns shows that the checks run, not that the bars would hold on another table. The names appear only in the printed output, so that you can see which candidates were planted.

## Train a classifier to tell the later calls apart {#train-rows-against-later-rows}

The [one-column rule](#one-column-at-a-time) measures a column's own strength. A different check looks at the period. **Adversarial validation** is a way to check whether two sets of rows differ, such as training data and the data that a model will be used on. A classifier is trained to tell them apart. If it beats guessing on rows it wasn't trained on, they differ, and the columns that it relies on show where. An early public description of the method, and of its name, is a 2016 blog post, [Adversarial validation, part one](http://fastml.com/adversarial-validation-part-one/), and the method is short enough to run on any table.

Here one set is the development calls, which are the training rows, and the other is the later calls, which the book holds back from every choice and scores once per chapter. The 19 honest features carry no outcome, so on them this check describes the calls and does not score them. The classifier is trained to say whether a call is a later one, from its features, and it is scored on calls it did not see.

Example `tell-train-from-later` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Measure how well the honest features tell the later calls from the development calls, with no outcome used.

This is adversarial validation: a classifier is trained to say whether a call is a later call, from its features
only. Its out-of-fold ROC AUC is the first line; a score near 0.5 would mean the two periods look alike, and a score
near 1.0 means they can be told apart. Then each of the 22 candidate columns (the 19 honest features and the three
planted columns) is scored alone, and the five highest are listed. The later calls are described here, not scored:
no model's score on a later outcome is computed.
"""
from lib import settings  # first, so thread limits and warnings apply before the libraries below

from lib.data import CATEGORICAL, NUMERIC, PLANTED, development_mask, later_mask, load_calls
from lib.leaks import adversarial_auc, adversarial_one_column
from lib.report import count, score, show

HONEST = NUMERIC + CATEGORICAL  # the 19 features known before the call
CANDIDATES = HONEST + PLANTED  # the 22 columns the leak checks read

df = load_calls()
later = later_mask(df)  # a descriptive read of the period of each call; the later outcomes are not used
show("development calls", count(int(development_mask(df).sum())))
show("later calls", count(int(later.sum())))

show("honest 19, all calls, out-of-fold ROC AUC for later calls", score(adversarial_auc(df, HONEST, later)))

ranking = adversarial_one_column(df, CANDIDATES, later)
for place, (column, auc) in enumerate(ranking[:5], start=1):
    show(f"one column, place {place}", f"{column} {score(auc)}")

# The planted columns are generated by the book. Their places are printed beside their scores.
for place, (column, auc) in enumerate(ranking, start=1):
    if column in PLANTED:
        show(f"{column} (planted), one-column ROC AUC", score(auc))
        show(f"{column} (planted), place among the 22", str(place))
```

Output:

```text
development calls: 36,939
later calls: 4,249
honest 19, all calls, out-of-fold ROC AUC for later calls: 1.000
one column, place 1: cons_price_idx 1.000
one column, place 2: cons_conf_idx 1.000
one column, place 3: euribor3m 1.000
one column, place 4: nr_employed 0.998
one column, place 5: emp_var_rate 0.976
planted_export_batch (planted), one-column ROC AUC: 0.971
planted_export_batch (planted), place among the 22: 6
planted_account_opened_30d (planted), one-column ROC AUC: 0.664
planted_account_opened_30d (planted), place among the 22: 12
planted_followup_code (planted), one-column ROC AUC: 0.654
planted_followup_code (planted), place among the 22: 13
```

The classifier separates the two periods almost perfectly. Its out-of-fold score is 1.000, pooled over both periods; this is not a forward score, on 36,939 development calls and 4,249 later calls. A score of 0.5 would mean the two periods look alike, and this score says they do not look alike at all.

The one-column ranking shows where the difference sits, and the first five columns are all economic. Read alone, they score from cons_price_idx 1.000 at the top down to emp_var_rate 0.976 at the fifth place. Four of the five are the economic columns whose values give each month its fingerprint in chapter 3. The fifth, `euribor3m`, is not part of that fingerprint.

That is why a flag here is a question and not a verdict. The five economic columns are real, and they are known at the call under the assumption made earlier in this chapter. So the question is: when is this column known, and why does it tell training calls from later ones? For these five, the answer is that each value belongs to its period: the month for four of them, the day for `euribor3m`, and no one should drop them because the flag fired. The check's bar says where to look, and the column's timing says what to do.

The planted columns from the section before appear in the same ranking, and the output labels them so you can find them. `planted_export_batch` scores 0.971 alone, and ranks place 6 of the 22 candidates. The other two planted columns score lower here: `planted_account_opened_30d` reaches 0.664 (place 12), and `planted_followup_code` reaches 0.654 (place 13). Those two were drawn from the outcome, so they score here because more of the later calls subscribed, not because they were written at a different time. The adversarial check does not test whether a column leaks. It tests whether the column differs between periods, which is a different question with a different answer.

## Run both checks on every candidate {#checks-on-all-candidates}

The last example runs the one-column rule and the adversarial rule on all 22 candidate columns: the 19 honest features and the 3 planted ones. The flags are computed from the scores alone, and the planted names come up only in the printed lists. It also adds each planted column to the honest features, one at a time, and reads the forward score with and without it.

Example `find-the-planted-leak` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Run two checks on all 22 candidate columns, and show which planted columns they flag and what they add.

The candidates are the 19 honest features and the three planted columns, which the checks are not told about. The
one-column check scores each candidate alone on the forward folds, as the within-month ROC AUC (each validation month
scored alone, averaged with weights equal to its calls), and flags the turned-round score at or above
`ONE_COLUMN_FLAG`. The adversarial check scores each candidate alone on whether it tells the later calls from the
development calls, and flags at `ADVERSARIAL_FLAG`; it also flags honest economic columns, which are known at the call,
so their names are a question for the reader, not a leak. Last, each planted column is added to the 19 honest features,
and the within-month forward score is printed with and without it, on the same forward calls, with the paired interval
of the difference. The honest columns' one-column intervals are in one-column-models; they are not repeated here, so the
example stays within its time.
"""
from lib import settings  # first, so thread limits and warnings apply before the libraries below
import numpy as np

from lib.data import CATEGORICAL, MONTH, NUMERIC, PLANTED, TARGET, development_mask, later_mask, load_calls
from lib.leaks import (ADVERSARIAL_FLAG, ONE_COLUMN_FLAG, adversarial_one_column, flags, honest_and_planted_forward,
                       one_column_report, within_month_draws)
from lib.report import count, score, show
from lib.splits import FORWARD_MONTHS, forward_months

HONEST = NUMERIC + CATEGORICAL  # the 19 features known before the call
CANDIDATES = HONEST + PLANTED  # the 22 columns both checks read

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
y = dev[TARGET].to_numpy().astype(int)
months = dev[MONTH].to_numpy()
forward_y = y[np.isin(months, FORWARD_MONTHS)]
forward_month = forward_months(months)
# One set of within-month resamples serves every score below, as they all score the same forward calls.
draws = within_month_draws(forward_y, forward_month)
show("candidate columns", str(len(CANDIDATES)))
show("forward calls", count(len(forward_y)))

# The one-column check: each candidate alone, its within-month forward score turned round.
lines, turned = one_column_report(dev, y, months, CANDIDATES, PLANTED, forward_y, forward_month, draws)
for label, text in lines:
    show(label, text)
forward_flagged = flags(turned, ONE_COLUMN_FLAG)
show("one-column flag at", score(ONE_COLUMN_FLAG))
show("one-column flagged columns", ", ".join(forward_flagged) or "none")

# The adversarial check: each candidate alone, scored on whether it tells the later calls apart.
adversarial = dict(adversarial_one_column(df, CANDIDATES, later_mask(df)))
adversarial_flagged = sorted(column for column in CANDIDATES if adversarial[column] >= ADVERSARIAL_FLAG)
show("adversarial flag at", score(ADVERSARIAL_FLAG))
show("adversarial flagged columns", ", ".join(adversarial_flagged) or "none")
for column in PLANTED:
    show(f"{column} (planted), one-column adversarial ROC AUC", score(adversarial[column]))
caught = [column for column in PLANTED if column in forward_flagged or column in adversarial_flagged]
show("planted columns caught by either check", ", ".join(sorted(caught)) or "none")

# The forward score of the 19 honest features, then with each planted column added, on the same forward calls.
for label, text in honest_and_planted_forward(dev, y, months, HONEST, PLANTED, forward_y, forward_month, draws):
    show(label, text)
```

Output:

```text
candidate columns: 22
forward calls: 9,249
age, one-column within-month ROC AUC: 0.557
age, one-column within-month turned round: 0.557
campaign, one-column within-month ROC AUC: 0.508
campaign, one-column within-month turned round: 0.508
pdays, one-column within-month ROC AUC: 0.538
pdays, one-column within-month turned round: 0.538
previous, one-column within-month ROC AUC: 0.506
previous, one-column within-month turned round: 0.506
emp_var_rate, one-column within-month ROC AUC: 0.500
emp_var_rate, one-column within-month turned round: 0.500
cons_price_idx, one-column within-month ROC AUC: 0.500
cons_price_idx, one-column within-month turned round: 0.500
cons_conf_idx, one-column within-month ROC AUC: 0.500
cons_conf_idx, one-column within-month turned round: 0.500
euribor3m, one-column within-month ROC AUC: 0.502
euribor3m, one-column within-month turned round: 0.502
nr_employed, one-column within-month ROC AUC: 0.500
nr_employed, one-column within-month turned round: 0.500
job, one-column within-month ROC AUC: 0.543
job, one-column within-month turned round: 0.543
marital, one-column within-month ROC AUC: 0.526
marital, one-column within-month turned round: 0.526
education, one-column within-month ROC AUC: 0.531
education, one-column within-month turned round: 0.531
default, one-column within-month ROC AUC: 0.533
default, one-column within-month turned round: 0.533
housing, one-column within-month ROC AUC: 0.496
housing, one-column within-month turned round: 0.504
loan, one-column within-month ROC AUC: 0.499
loan, one-column within-month turned round: 0.501
contact, one-column within-month ROC AUC: 0.519
contact, one-column within-month turned round: 0.519
month, one-column within-month ROC AUC: 0.500
month, one-column within-month turned round: 0.500
day_of_week, one-column within-month ROC AUC: 0.490
day_of_week, one-column within-month turned round: 0.510
poutcome, one-column within-month ROC AUC: 0.529
poutcome, one-column within-month turned round: 0.529
planted_followup_code, one-column within-month ROC AUC: 0.916 (interval 0.904 to 0.927)
planted_followup_code, one-column within-month turned round: 0.916
planted_account_opened_30d, one-column within-month ROC AUC: 0.932 (interval 0.922 to 0.941)
planted_account_opened_30d, one-column within-month turned round: 0.932
planted_export_batch, one-column within-month ROC AUC: 0.503 (interval 0.498 to 0.508)
planted_export_batch, one-column within-month turned round: 0.503
one-column flag at: 0.800
one-column flagged columns: planted_account_opened_30d, planted_followup_code
adversarial flag at: 0.900
adversarial flagged columns: cons_conf_idx, cons_price_idx, emp_var_rate, euribor3m, nr_employed, planted_export_batch
planted_followup_code (planted), one-column adversarial ROC AUC: 0.654
planted_account_opened_30d (planted), one-column adversarial ROC AUC: 0.664
planted_export_batch (planted), one-column adversarial ROC AUC: 0.971
planted columns caught by either check: planted_account_opened_30d, planted_export_batch, planted_followup_code
honest 19, forward within-month ROC AUC: 0.546
honest 19, forward within-month interval: 0.528 to 0.563
honest 19 plus planted_followup_code, forward within-month ROC AUC: 0.921
honest 19 plus planted_followup_code, gap over honest 19: 0.376
honest 19 plus planted_followup_code, gap interval: 0.355 to 0.396
honest 19 plus planted_account_opened_30d, forward within-month ROC AUC: 0.933
honest 19 plus planted_account_opened_30d, gap over honest 19: 0.388
honest 19 plus planted_account_opened_30d, gap interval: 0.368 to 0.407
honest 19 plus planted_export_batch, forward within-month ROC AUC: 0.545
honest 19 plus planted_export_batch, gap over honest 19: -0.000
honest 19 plus planted_export_batch, gap interval: -0.012 to 0.013
```

The one-column rule flags planted_account_opened_30d, planted_followup_code, at a flag of 0.800. No honest feature is flagged. The adversarial rule, at its own flag of 0.900, flags cons_conf_idx, cons_price_idx, emp_var_rate, euribor3m, nr_employed, planted_export_batch. Five of those six names are honest economic features, and the sixth is `planted_export_batch`. Its one-column within-month score is 0.503 (interval 0.498 to 0.508), so only the adversarial rule catches it. Between them the two rules catch every planted column: planted_account_opened_30d, planted_export_batch, planted_followup_code.

The table sets each planted column's two single-column scores beside its effect on the forward score. The last column adds the planted column to the 19 honest features and reads the within-month forward ROC AUC on the same forward calls.

| Planted column | One-column, turned round | Adversarial, alone | Forward, with it added |
| --- | --- | --- | --- |
| `planted_followup_code` | 0.916 | 0.654 | 0.921 |
| `planted_account_opened_30d` | 0.932 | 0.664 | 0.933 |
| `planted_export_batch` | 0.503 | 0.971 | 0.545 |

Two of the planted columns lift the forward score far above the honest features' score, and the third leaves it where it was. Adding `planted_followup_code` gives a gap of 0.376 (interval 0.355 to 0.396), and adding `planted_account_opened_30d` gives a gap of 0.388 (interval 0.368 to 0.407).

Adding `planted_export_batch` leaves the score where it was, at 0.545 against 0.546 without it, and its gap is -0.000 (interval -0.012 to 0.013). The interval cannot separate that gap from zero. The batch column is still a leak, because the data card says it is written after the outcomes, but it was generated from the period and not from the outcome, so it holds nothing that could lift a score inside a month. A column can break the timing rule and still leave a score alone, so a score is only one symptom, and the timing question still has to be asked.

The adversarial rule also flags the five honest economic features, and [the answer to that flag](#train-rows-against-later-rows) stands: keeping them is a decision, and the flag is the reason to make it in writing.

The two bars, one at 0.800 and one at 0.900, are judgement. Both are this book's working values for this table, not standards from the field. They would move if the table moved, and the printed scores are what the team should check when they do.

## What the checks miss, and what we decided {#leaks-what-goes-wrong}

The checks in this chapter find only the kinds of leak they test. A [survey of published work across 17 fields](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856/), by Kapoor and Narayanan (2023), lists eight kinds of leakage, and the checks in this chapter cover only some of them. The one-column rule tests one column's strength alone. The adversarial rule tests whether a column differs between periods. Neither tests whether the team selected features using the whole table, and the duplicates count is a count, not a flag. A table can pass both checks and still leak through a step that these checks never run.

The leak that matters most in this chapter was known in advance: `duration`, which the first section ruled out. The checks never see it, because it is excluded from the candidates, so the team has to know it from the notes. Reading each column for its timing is a step no rule does for you.

The assumption about the economic columns, [set out in the first section](#ask-when-each-column-is-known), is the one these calls cannot settle, because the notes give update frequencies and not publication dates. The adversarial flag is the nearest the book has to a test, and it tests whether the columns differ between periods, not when they were published. A team with its own table should check each economic value against the day it was published.

The five economic columns describe the same economy, so a model that reads them together probably shares its credit among them. This chapter's examples do not measure that sharing, and [chapter 9](#explain-what-goes-wrong) shows what an importance measured within month can see of these columns, and why it cannot show how credit is shared among them.

A 2026 preprint by Roth, which this chapter has not reproduced, tested 2,047 tabular benchmark datasets and reports that normalisation leakage mattered least, while selection leakage mattered most at practical dataset sizes ([arXiv](https://arxiv.org/abs/2604.04199)). If that holds for tables with a time order too, it fits the small gap here, and it points at feature selection, which none of this chapter's checks tests.

The decisions this chapter made are these:

- `duration` stays out of every model in the book, because it is not known before the call is placed.
- Every preparation that learns from the data is fitted inside a pipeline, on each split's training rows.
- A flag is a question. The one-column flag at 0.800 and the adversarial flag at 0.900 are judgement.
- The five economic features stay in the model, and the flag on them is answered with when each value is known, not with the rule.

A leak is a fact about a column's timing, and a score can hide it for a long time. The checks in this chapter find the leaks that look like leaks. The team still has to ask, column by column, when each value was written.
