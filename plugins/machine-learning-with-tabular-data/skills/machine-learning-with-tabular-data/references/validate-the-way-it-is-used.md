---
title: "Machine Learning with Tabular Data"
chapter: "Validate the way the model will be used"
chapter_id: validate-the-way-it-is-used
book: machine-learning-with-tabular-data
edition: 2027.01.1
verified: 2027-01-01
edition_code: QJTE-BQA5
canonical: https://rollingedition.com/machine-learning-with-tabular-data/validate-the-way-it-is-used
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Validate the way the model will be used,” chapter 3 of Machine Learning with Tabular Data, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/machine-learning-with-tabular-data/validate-the-way-it-is-used. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Validate the way the model will be used

By the end of this chapter you can split the development calls so that each validation model sees only what the team's model would have seen when it is used, and you can score it the way the team ranks, inside each month, with the number of folds and the spread between them.

Chapter 2's scores all came from one split, and a shuffled split would score higher still. The team asks which clients to call next month, so a model that answers must be judged on calls it could not have learned from. A split that shuffles the development calls breaks that rule. It lets a model study the very months it is graded on, and the team needs a split that hands each model only what it would have had.

So this chapter builds that split, the forward folds, with the shared code in `lib.splits` that draws them, and the score that the rest of the book reports on them. It also explains why the shuffled split reads high, and why its number should not be the one the team relies on.

## Random folds score higher {#random-folds}

Shuffled folds score chapter 1's model far higher than its [next-months test](#score-the-next-months) did. This section says why that should worry the team.

**Cross-validation** is a way to estimate how well a model will do on new data. In its usual form, it splits the data into parts, trains on all but one, scores the part left out, repeats for each part and averages the scores. Each part is called a fold, and in this form, k-fold cross-validation, every call is scored in exactly one fold. [Forward folds](#forward-folds-by-month) are another form: they train only on earlier months, and they validate only the months from March to June 2009.

The splits here are five stratified random folds, written `StratifiedKFold(n_splits=5, shuffle=True, random_state=0)`. Stratified folds are the parts of a dataset used in cross-validation, split so that each has about the same share of every class as the whole. This matters when one class is rare and a random split could leave a fold with almost none. Here the rare class is the subscribers. scikit-learn's [StratifiedKFold page](https://scikit-learn.org/1.10/modules/generated/sklearn.model_selection.StratifiedKFold.html) says the folds preserve the percentage of samples for each class. Shuffling mixes the rows before they are cut, so every fold's validation calls come from every month. The `random_state` fixes the shuffle, so the same folds come back on every run.

Each fold has a training set and a validation set. A **training set** is the part of a dataset that a model learns from. The rows used to tune and test the model are kept out of it, because a model can do well on rows it has already seen and badly on new ones. A **validation set** is the part of a dataset kept out of training and used to compare models and choose settings. Because choices are made on it, its score tends to be optimistic, so a separate test set gives the final result. In cross-validation each fold is the validation set in turn. Here the training set is four fifths of the development calls, and the validation set is the other fifth. The book's final results come from [the later calls](#choose-on-folds-score-once), and [chapter 7](#the-best-score-is-optimistic) takes up the optimism.

The trouble is what the training set holds. Because the rows were shuffled, a fold's training calls come from the same months as its validation calls. The model can learn those months' economic readings and their subscription rates, and then it is scored on calls from those same months. The team's model never has that. Its training stops before the month it ranks.

For the random folds, the five fold [ROC AUC](#rank-with-roc-auc) scores average 0.706, each weighted by its calls, and run from 0.692 to 0.716. Chapter 1's next-months test scored its model at 0.584 on 9,249 calls, from one model trained on the 2008 calls alone.

Those numbers do not measure the same thing, so the gap between them does not measure one thing either. The random folds' score averages five models, each trained on shuffled development calls. The next-months score comes from one model on a fixed later period. The two also score different sets of calls. Chapter 1's score is also pooled. It ranks the four test months in one list, which served as a rough first measure, and a later section of this chapter shows what that pooling mixes in. Say which score you are quoting every time you quote one.

## Each month leaves its own fingerprint {#why-months-leak}

Four of the economic columns take one value for every call in a month, so their combination identifies the month. The file has no year, and chapter 1 [rebuilt the months from row order](#rebuild-months-from-row-order). The columns are national indicators: the employment variation rate, the consumer price index, the consumer confidence index and the number of employed. Within a month they hold still, and from one month to the next their combination differs.

A model reads that fingerprint like any other column. **Distribution shift** is a change between the data that a model learned from and the data it is used on: in the inputs, in how common an outcome is, or in how the outcome depends on the inputs. Scores from the old data may then no longer hold. Here the shift is between months, and a shuffled fold removes it: its training and validation calls come from the same months, so its score never meets the change from one month to the next that the team's model meets. A month's fingerprint and its subscription rate sit in the training rows and in the validation rows at once, so the model can learn the month instead of the pattern that holds across months.

Example `month-fingerprint` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Show that the economic columns identify the month: each combination of four economic columns that hold one value
per month belongs to one month only, so the month of a call can be read from its economic columns.

The file gives no year, and the months are rebuilt from the calls' order. The fingerprint lines count how many months
share a combination (0 expected). The fifth economic column, `euribor3m`, changes inside a month, so the all-five count
is printed too, for contrast.
"""
from lib import settings  # first, so thread limits and warnings apply before pandas below
from lib.data import ECONOMIC, MONTH, development_mask, load_calls
from lib.report import count, show

# Four economic columns with one value per month. `euribor3m` is left out of the fingerprint: it moves inside a month,
# so every change in it would split one month into several combinations.
FIXED_WITHIN_MONTH = [column for column in ECONOMIC if column != "euribor3m"]

df = load_calls()
dev = df[development_mask(df)]

show("development calls", count(len(dev)))
show("development months", count(dev[MONTH].nunique()))
# Calls in each development month, in month order: the months with calls, and how many are nearly empty.
for month, calls in dev.groupby(MONTH).size().items():
    show(f"calls in {month}", count(int(calls)))

# One row per distinct combination: the earliest month it covers, how many months it covers, and its calls.
fingerprint = dev.groupby(FIXED_WITHIN_MONTH).agg(
    month=(MONTH, "min"),
    months=(MONTH, "nunique"),
    calls=(MONTH, "size"),
)
show("combinations of the four columns", count(len(fingerprint)))
show("months sharing a combination", count(int((fingerprint["months"] > 1).sum())))

# Listed in month order. Each line is one combination: its four values, then its month and its call count.
for number, (values, row) in enumerate(fingerprint.sort_values("month").iterrows(), start=1):
    labels = " ".join(f"{column} {value:.3f}" for column, value in zip(FIXED_WITHIN_MONTH, values))
    print(f"combination {number:02d}: {labels}; month {row['month']}; calls {count(row['calls'])}")

# The fifth column, for contrast: its values differ inside a month, so the combinations are more numerous.
with_euribor = dev.groupby(ECONOMIC).agg(months=(MONTH, "nunique"))
show("combinations of all five economic columns", count(len(with_euribor)))
show("months sharing one of those combinations", count(int((with_euribor["months"] > 1).sum())))
show(
    "most distinct euribor3m values in one month",
    count(int(dev.groupby(MONTH)["euribor3m"].nunique().max())),
)

# The fingerprint holds only if no combination of the four covers two months.
assert (fingerprint["months"] == 1).all()
```

Output:

```text
development calls: 36,939
development months: 11
calls in 2008-05: 7,763
calls in 2008-06: 4,374
calls in 2008-07: 6,685
calls in 2008-08: 5,175
calls in 2008-10: 67
calls in 2008-11: 3,616
calls in 2008-12: 10
calls in 2009-03: 282
calls in 2009-04: 2,458
calls in 2009-05: 5,794
calls in 2009-06: 715
combinations of the four columns: 11
months sharing a combination: 0
combination 01: emp_var_rate 1.100 cons_price_idx 93.994 cons_conf_idx -36.400 nr_employed 5191.000; month 2008-05; calls 7,763
combination 02: emp_var_rate 1.400 cons_price_idx 94.465 cons_conf_idx -41.800 nr_employed 5228.100; month 2008-06; calls 4,374
combination 03: emp_var_rate 1.400 cons_price_idx 93.918 cons_conf_idx -42.700 nr_employed 5228.100; month 2008-07; calls 6,685
combination 04: emp_var_rate 1.400 cons_price_idx 93.444 cons_conf_idx -36.100 nr_employed 5228.100; month 2008-08; calls 5,175
combination 05: emp_var_rate -0.100 cons_price_idx 93.798 cons_conf_idx -40.400 nr_employed 5195.800; month 2008-10; calls 67
combination 06: emp_var_rate -0.100 cons_price_idx 93.200 cons_conf_idx -42.000 nr_employed 5195.800; month 2008-11; calls 3,616
combination 07: emp_var_rate -0.200 cons_price_idx 92.756 cons_conf_idx -45.900 nr_employed 5176.300; month 2008-12; calls 10
combination 08: emp_var_rate -1.800 cons_price_idx 92.843 cons_conf_idx -50.000 nr_employed 5099.100; month 2009-03; calls 282
combination 09: emp_var_rate -1.800 cons_price_idx 93.075 cons_conf_idx -47.100 nr_employed 5099.100; month 2009-04; calls 2,458
combination 10: emp_var_rate -1.800 cons_price_idx 92.893 cons_conf_idx -46.200 nr_employed 5099.100; month 2009-05; calls 5,794
combination 11: emp_var_rate -2.900 cons_price_idx 92.963 cons_conf_idx -40.800 nr_employed 5076.200; month 2009-06; calls 715
combinations of all five economic columns: 141
months sharing one of those combinations: 0
most distinct euribor3m values in one month: 22
```

Run it to see whether the fingerprint holds for every development month, and which months the calls actually fall in. The development calls fall in 11 months, not the fourteen from May 2008 to June 2009. There are no calls in September 2008, January 2009 or February 2009. October 2008 has 67 calls and December 2008 has 10, so both are nearly empty.

The fingerprint holds for every month: the four columns make 11 combinations, one for each month, and 0 months share a combination.

The fifth economic column, the three-month Euribor rate, changes within a month, so with it the fingerprint would split each month into several pieces. The example leaves it out for that reason. Its values also move within a month: one month alone has 22 distinct values of it.

March and April never occur in the 2008 calls. The `month` column holds the calendar month of each call, and the 2008 calls run from May to December, so the March and April codes appear only in 2009. Chapter 1's next-months test had 2,740 calls in those two months, out of its 9,249, and its model read their month value as missing, the way it reads a blank cell.

This matters for the March and April folds, whose validation calls carry a level that their training sets never had. It does not show up as a lower score. The March fold scores 0.542 and the April fold 0.566. The May fold, whose training set does include the calls of May 2008, scores 0.534. This chapter does not claim that the unseen level lowers any fold's score, and the example does not isolate its effect. The fingerprint returns in [chapter 4](#train-rows-against-later-rows), where a classifier tries to tell the development calls from the later calls, and the economic columns lead its list.

## Validate each month on the months before it {#forward-folds-by-month}

The fix is to change which rows each model trains on, so that the model knows only what the team's model would know. In this book, **forward folds** are a form of cross-validation for data with a time order: each fold trains only on earlier rows and validates on the period that follows. This keeps the future out of training, as it will be in real use. Here the period is a month, so each month is validated on a model trained only on the months before it.

There are four validation months, March to June 2009. Fold 1 validates on March and trains on every development call before March, which is the 2008 calls. Fold 2 validates on April and trains on the 2008 calls and March. Fold 3 validates on May and trains on everything before May, and fold 4 validates on June and trains on everything before June. Fold 1's training set holds 27,690 calls from 7 months. The training sets grow, and no training set ever contains the month it validates or any month after it.

This is how the team's model is used. When it ranks next month's calls, it has seen the months before that month and nothing after. A forward fold's model knows what the team's model would have known, and that holds whatever number the fold prints. It is the reason this book validates on forward folds, and the rest of the chapter takes it as settled.

The design has a cost, which the team should see before it reads a score. The first fold trains only on the 2008 calls, so by design its model has less data than any other fold's, and it scores only 282 calls. The development calls have 11 months with calls rather than fourteen, as the [fingerprint section](#why-months-leak) showed, so the first fold trains on 7 months, not eight. [Chapter 7](#settings-that-matter) searches its settings on two of these four folds, May and June 2009, to keep each search to two fits per trial.

Each fold's validation calls are then gathered into one set of predictions. Each of the 9,249 **forward calls**, March to June 2009, has one prediction from a model trained before its month. These are the calls that chapter 1's next-months test scored all at once.

Pooling mixes months whose base rates differ. The subscribed share is 0.447 in March, 0.180 in April, 0.090 in May and 0.369 in June. So the pooled ROC AUC also ranks calls of one month against calls of another, which a team ranking one month's list never does.

Consider a score that gives every call in a month the same prediction, the month's average. It ranks nobody inside a month. Would its pooled ROC AUC sit below the model's or above it?

Pooling lifts the score above every month's own. The pooled ROC AUC of the forward calls is 0.600, and the four folds' own scores run from 0.534 to 0.573. A score built from the month alone shows where the lift comes from: give every call its month's average prediction, and it ranks nobody inside a month, yet its pooled ROC AUC is 0.647, against 0.500 within a month.

So the ranking has to be scored inside each month. In this book, **within-month ROC AUC** is how well a model ranks cases against others from the same month, averaged over the months with each weighted by its number of cases. It leaves out the credit that ordinary ROC AUC gives a model for telling good months from bad ones. Written as a formula, it is the sum over months of each month's calls times its ROC AUC, divided by all the calls. `within_month` in `lib.metrics` computes it. The within-month ROC AUC on the forward folds (9,249 calls) is 0.546, with a 95% interval of 0.528 to 0.563 from a bootstrap that resamples calls inside each month, as [chapter 2](#a-score-with-an-interval) explained.

That score has a short name from here on. The **forward score** is this book's name for how well a model ranks cases within a month (ROC AUC), when each month is scored by a model trained only on the months before it and the months' scores are averaged, each weighted by its number of cases. In this chapter's terms, it is the within-month ROC AUC on the forward folds.

## Write the folds out by hand {#write-the-splits-by-hand}

A forward fold needs no library. It needs the month of each call and one rule: a fold's training rows are the rows in earlier months. `forward_folds` in `lib.splits` is that rule, written once.

Example `splits-by-hand` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Print the four forward folds, then write the grouped folds by hand and check them against GroupKFold(5).

The forward folds come from `forward_folds` in `lib.splits`: each fold validates on one month from March to June 2009
and trains on every earlier development call. The grouped check writes out how GroupKFold assigns whole months to five
folds (the largest month goes to the lightest fold so far), and counts the calls whose fold differs from scikit-learn's.
The count should be 0.
"""
from lib import settings  # first, so thread limits and warnings apply before the libraries below
import numpy as np
from sklearn.model_selection import GroupKFold

from lib.data import MONTH, development_mask, load_calls
from lib.report import count, show
from lib.splits import FORWARD_MONTHS, forward_folds

df = load_calls()
dev = df[development_mask(df)]
months = dev[MONTH].to_numpy()

for number, (train_index, valid_index) in enumerate(forward_folds(months, FORWARD_MONTHS), start=1):
    show(f"fold {number} validation month", sorted(set(months[valid_index]))[0])
    show(f"fold {number} validation calls", count(len(valid_index)))
    show(f"fold {number} training calls", count(len(train_index)))
    show(f"fold {number} training months", count(len(set(months[train_index]))))


def grouped_by_hand(group_of_row):
    """Return the fold (0 to 4) of each row, as GroupKFold(5) assigns whole groups to folds.

    Groups are taken largest first; each goes to the fold with the fewest rows so far. Equal sizes keep the
    reverse of the order of the groups' first values, because GroupKFold sorts them with a stable argsort and
    reverses the result, and the check below compares the two.
    """
    groups, group_index = np.unique(group_of_row, return_inverse=True)
    sizes = np.bincount(group_index)
    order = np.argsort(sizes, kind="stable")[::-1]
    fold_rows = np.zeros(5)
    fold_of_group = np.zeros(len(groups), dtype=int)
    for group in order:
        lightest = int(np.argmin(fold_rows))
        fold_rows[lightest] += sizes[group]
        fold_of_group[group] = lightest
    return fold_of_group[group_index]


# `lib.splits.grouped_folds` is GroupKFold itself, so checking it would compare the library with itself. The
# hand version is written out here instead.
by_hand = grouped_by_hand(months)

# GroupKFold's own assignment: the row positions of each test fold, numbered 0 to 4 in the order it yields them.
from_sklearn = np.empty(len(months), dtype=int)
for fold, (_, valid_index) in enumerate(GroupKFold(n_splits=5).split(np.zeros(len(months)), groups=months)):
    from_sklearn[valid_index] = fold

show("grouped check calls", count(len(months)))
mismatched = int((by_hand != from_sklearn).sum())
show("calls in a different fold from GroupKFold", count(mismatched))
assert mismatched == 0
```

Output:

```text
fold 1 validation month: 2009-03
fold 1 validation calls: 282
fold 1 training calls: 27,690
fold 1 training months: 7
fold 2 validation month: 2009-04
fold 2 validation calls: 2,458
fold 2 training calls: 27,972
fold 2 training months: 8
fold 3 validation month: 2009-05
fold 3 validation calls: 5,794
fold 3 training calls: 30,430
fold 3 training months: 9
fold 4 validation month: 2009-06
fold 4 validation calls: 715
fold 4 training calls: 36,224
fold 4 training months: 10
grouped check calls: 36,939
calls in a different fold from GroupKFold: 0
```

The printed lines give each fold's validation month, its validation calls, its training calls and the number of months it trains on, so you can set them against the training counts in [the forward-folds section](#forward-folds-by-month).

The second check puts a library splitter beside a rule written by hand. It uses `GroupKFold(n_splits=5)`, scikit-learn's splitter for whole groups. Its [page](https://scikit-learn.org/1.10/modules/generated/sklearn.model_selection.GroupKFold.html) says each group appears in exactly one test set. The example writes an assignment out by hand: take the months largest first, and give each to the fold with the fewest calls so far. It compares the hand version with scikit-learn's assignment for each of the 36,939 calls, and 0 calls land in a different fold.

The zero is what makes the rule trustworthy. A reader who wants to know which months a grouped fold holds can read the rule instead of the library, and the check shows that the library follows it on these calls. Writing the rule out also shows which choices the splitter makes itself: the order in which whole months are placed, and the fold each one lands in, come from each month's number of calls under the library's rule, never from when the month fell.

## Score four ways of splitting the same calls {#four-schemes-on-development}

The same model, `make_hgb()` on the 19 features without `duration`, scores differently under four ways of splitting the development calls. [Chapter 1](#drop-duration) left `duration` out because it is known only after a call, and the same reason keeps it out here. The table gives each scheme's folds, the calls it validates, and two readings of its fold scores: their range and their within-fold ROC AUC. **Within-fold ROC AUC** is how well a model ranks positives above negatives, measured inside each cross-validation fold and then averaged. Unlike one score over pooled predictions, it never compares a score from one fold's model with a score from another's. The average here weights each fold by its calls. A forward fold is one month, so the forward folds' within-fold ROC AUC is the forward score.

| Scheme | Folds | Calls validated | Within-fold ROC AUC | Range of fold ROC AUCs |
| --- | --- | --- | --- | --- |
| Random stratified, shuffled | 5 | 36,939 | 0.706 | 0.692 to 0.716 |
| Grouped by month | 5 | 36,939 | 0.554 | 0.482 to 0.664 |
| Row-order, cut by position | 4 | 29,548 | 0.513 | 0.442 to 0.599 |
| Forward by month | 4 | 9,249 | 0.546 | 0.534 to 0.573 |

Example `four-ways-to-split` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Score the same model under four ways of splitting the development calls, with one summary for all four.

The model is `make_hgb()` on the 19 honest features. Each scheme is summarised by its within-fold ROC AUC: the ROC AUC
inside each validation fold, averaged with weights equal to the calls in each fold. For forward folds each fold is one
month, so that is the within-month score. The pooled forward ROC AUC is printed last, as a line that shows why the book
does not use it. The interval is printed for the forward score only. The four schemes fit 18 models: 5, 5, 4 and 4.
"""
from lib import settings  # first, so thread limits and warnings apply before the libraries below
from sklearn.metrics import roc_auc_score

from lib.data import CATEGORICAL, MONTH, NUMERIC, TARGET, development_mask, load_calls
from lib.report import count, score, show
from lib.schemes import boundary_lines, fold_numbers, schemes, within_fold_interval, within_fold_roc_auc
from lib.splits import fit_hgb, fold_scores

FEATURES = NUMERIC + CATEGORICAL  # the 19 honest features

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
X = dev[FEATURES]
y = dev[TARGET].to_numpy().astype(int)
months = dev[MONTH].to_numpy()

for name, folds in schemes(X, y, months).items():
    fold_roc, pooled = fold_scores(fit_hgb, X, y, folds)
    numbers = fold_numbers(folds, len(y))
    show(f"{name} folds", count(len(fold_roc)))
    show(f"{name} calls validated", count(int((numbers >= 0).sum())))
    show(f"{name} within-fold ROC AUC", score(within_fold_roc_auc(y, pooled, numbers)))
    show(f"{name} range of fold ROC AUCs", f"{score(fold_roc.min())} to {score(fold_roc.max())}")
    if name == "row-order":
        for label, text in boundary_lines(folds, months):
            show(label, text)
    if name == "forward":
        low, high = within_fold_interval(y, pooled, numbers)
        show("forward within-fold interval", f"{score(low)} to {score(high)}")
        covered = numbers >= 0
        show("forward pooled ROC AUC, not the forward score", score(roc_auc_score(y[covered], pooled[covered])))
```

Output:

```text
random folds: 5
random calls validated: 36,939
random within-fold ROC AUC: 0.706
random range of fold ROC AUCs: 0.692 to 0.716
grouped folds: 5
grouped calls validated: 36,939
grouped within-fold ROC AUC: 0.554
grouped range of fold ROC AUCs: 0.482 to 0.664
row-order folds: 4
row-order calls validated: 29,548
row-order within-fold ROC AUC: 0.513
row-order range of fold ROC AUCs: 0.442 to 0.599
row-order split 1 last training month: 2008-05
row-order split 1 validation calls in that month: 372
row-order split 2 last training month: 2008-07
row-order split 2 validation calls in that month: 4,044
row-order split 3 last training month: 2008-08
row-order split 3 validation calls in that month: 1,832
row-order split 4 last training month: 2009-04
row-order split 4 validation calls in that month: 878
forward folds: 4
forward calls validated: 9,249
forward within-fold ROC AUC: 0.546
forward range of fold ROC AUCs: 0.534 to 0.573
forward within-fold interval: 0.528 to 0.563
forward pooled ROC AUC, not the forward score: 0.600
```

Each scheme fits the model once per fold, eighteen fits in all, and every number in the table is one of the example's printed lines. Its last line is the forward calls' pooled ROC AUC, printed only to show that it is not the forward score.

Holding each month out whole moves the within-fold ROC AUC from 0.706 to 0.554. On these calls, that is the measured difference between the two schemes, and what each fold's model holds accounts for much of it: random folds train on the months they validate, and grouped folds do not. The comparison is not quite like with like. Each random fold holds calls from every month, and a grouped fold can hold several whole months, so their within-fold ROC AUCs still rank one month's calls against another's. Only forward folds are scored one month at a time. Grouped folds still train on later months, though, and forward folds never do. Their within-fold ROC AUCs, 0.554 and 0.546, are close, and this comparison does not say why.

Row-order folds fail in a different way. `TimeSeriesSplit` cuts the file by position, so a boundary can fall inside a month. scikit-learn's [TimeSeriesSplit page](https://scikit-learn.org/1.10/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) describes each split as training on the first blocks of rows and validating on the next, and it assumes the samples are equally spaced, but the months here hold from 10 to 7,763 calls.

Every cut falls inside a month. The first split's training rows end in 2008-05, and 372 of its validation calls come from that same month. The other three cuts print the same. Its within-fold ROC AUC is 0.513, and it validates only 29,548 calls because the first block is never validated.

The four within-fold ROC AUCs run from 0.513 to 0.706. That is a far wider range than the spread across the four forward folds, 0.039, which the [next section](#folds-and-spread) reads one fold at a time. The choice of validation scheme rests on what each fold's model knows. This table does not settle it by the size of a score.

## Read each fold with its own interval {#folds-and-spread}

Each forward fold is a different month with a different number of calls, so each gets its own score and interval. Each fold is one month, so its ROC AUC is that month's within-month score, and the [forward score](#forward-folds-by-month) is the four averaged, each weighted by its calls.

| Validation month | Calls | Base rate | ROC AUC | Interval |
| --- | --- | --- | --- | --- |
| March 2009 | 282 | 0.447 | 0.542 | 0.472 to 0.608 |
| April 2009 | 2,458 | 0.180 | 0.566 | 0.536 to 0.594 |
| May 2009 | 5,794 | 0.090 | 0.534 | 0.510 to 0.558 |
| June 2009 | 715 | 0.369 | 0.573 | 0.528 to 0.614 |

Example `fold-spread` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Print each forward fold's ROC AUC with its count and interval, then the pooled and within-month scores of all four.

The model is `make_hgb()` on the 19 honest features, trained for each fold on the development calls of earlier months
(`forward_predictions`). The folds validate March, April, May and June 2009, with 282, 2,458, 5,794 and 715 calls. A
fold is one month, so its ROC AUC is that month's within-month score. The within-month ROC AUC of the forward calls
averages the folds with weights equal to their calls. The pooled ROC AUC scores all the calls at once, so it also
counts how the months' levels differ. The month-average reference gives each call its month's mean prediction: it ranks
no call within its month, yet its pooled score is above the model's pooled score.
"""
from lib import settings  # first, so thread limits and warnings apply before the libraries below
import numpy as np
from sklearn.metrics import roc_auc_score

from lib.data import CATEGORICAL, MONTH, NUMERIC, TARGET, development_mask, load_calls
from lib.intervals import bootstrap_interval
from lib.report import count, score, show
from lib.schemes import reference_lines, within_month_lines
from lib.splits import FORWARD_MONTHS, fit_hgb, forward_predictions

FEATURES = NUMERIC + CATEGORICAL  # the 19 honest features

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
X = dev[FEATURES]
y = dev[TARGET].to_numpy().astype(int)
months = dev[MONTH].to_numpy()

# The pooled forward predictions, in row order: each call from March to June 2009 scored by the fold for its month.
forward_rows = np.isin(months, FORWARD_MONTHS)
pooled = forward_predictions(fit_hgb, X, y, months)
forward_y = y[forward_rows]
forward_months = months[forward_rows]

fold_aucs = []
for number, month in enumerate(FORWARD_MONTHS, start=1):
    rows = forward_months == month
    fold_y = forward_y[rows]
    fold_score = pooled[rows]
    auc = roc_auc_score(fold_y, fold_score)
    fold_aucs.append(auc)
    low, high = bootstrap_interval(fold_y, fold_score, roc_auc_score)
    show(f"fold {number} month", month)
    show(f"fold {number} calls", count(int(rows.sum())))
    # Each month's own base rate: pooling the four folds mixes months whose rates differ.
    show(f"fold {number} base rate", score(fold_y.mean()))
    show(f"fold {number} ROC AUC", score(auc))
    show(f"fold {number} interval", f"{score(low)} to {score(high)}")
    show(f"fold {number} interval width", score(high - low))

# Highest minus lowest, from the unrounded fold scores.
show("spread", score(max(fold_aucs) - min(fold_aucs)))

# All forward calls: the pooled score, the within-month score with its interval, and the month-average reference.
show("forward calls", count(len(forward_y)))
show("forward pooled ROC AUC", score(roc_auc_score(forward_y, pooled)))
for label, text in within_month_lines("forward", forward_y, pooled, forward_months) + reference_lines(
    forward_y, pooled, forward_months
):
    show(label, text)
```

Output:

```text
fold 1 month: 2009-03
fold 1 calls: 282
fold 1 base rate: 0.447
fold 1 ROC AUC: 0.542
fold 1 interval: 0.472 to 0.608
fold 1 interval width: 0.136
fold 2 month: 2009-04
fold 2 calls: 2,458
fold 2 base rate: 0.180
fold 2 ROC AUC: 0.566
fold 2 interval: 0.536 to 0.594
fold 2 interval width: 0.058
fold 3 month: 2009-05
fold 3 calls: 5,794
fold 3 base rate: 0.090
fold 3 ROC AUC: 0.534
fold 3 interval: 0.510 to 0.558
fold 3 interval width: 0.048
fold 4 month: 2009-06
fold 4 calls: 715
fold 4 base rate: 0.369
fold 4 ROC AUC: 0.573
fold 4 interval: 0.528 to 0.614
fold 4 interval width: 0.087
spread: 0.039
forward calls: 9,249
forward pooled ROC AUC: 0.600
forward within-month ROC AUC: 0.546
forward within-month interval: 0.528 to 0.563
month-average reference, pooled ROC AUC: 0.647
month-average reference, within-month ROC AUC: 0.500
```

Each forward fold prints its score beside its count and interval, and the spread across the four folds. Each interval is a bootstrap over that fold's own calls. The March interval is the widest, 0.136 wide, because it resamples only 282 calls. The table gives the other three.

The spread is 0.039, the highest fold score minus the lowest: June at 0.573 against May at 0.534. A spread says how much the folds disagree with one another. It is not an interval, and it does not say how far the forward score could move on other calls. Each fold's interval does that for its month, and the forward score has its own.

**Working rule:** When the team ranks each new batch of rows on its own, as it ranks next month's calls, validate on forward folds, score the ranking inside each batch and average the batches weighted by their rows, and report that score with its fold count, the spread across the folds and its interval. Score all the batches at once only when the team ranks them in one list, or when the score is about the size of probabilities rather than their order.

## Choose on the folds, then score the later calls once {#choose-on-folds-score-once}

The later calls are the one set of calls that no choice in this chapter has used. They run from July 2009 to November 2010, 4,249 calls in all, and they are held out. They are a [held-out set](#score-the-next-months).

They also differ from the development calls. The later calls subscribe at 0.458, against 0.073 in the development calls. What a moved base rate does to a model's probabilities is taken up in [chapter 8](#base-rate-moves), so this section stops at the score.

One model gives the later score for all four schemes: `make_hgb()` trained on all the development calls, which is the fit that any of them would hand over.

Example `schemes-against-later-months` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Compare each validation scheme's within-fold ROC AUC with the later calls' score, which is scored once.

The four schemes and their summary are those of `four-ways-to-split`: the ROC AUC inside each validation fold, averaged
with weights equal to the fold's calls. The later calls get the same summary, within each later month, so the two
sides compare like with like. Their pooled score, over all the later calls, is printed beside it. The later scores are
those of `make_hgb()` trained on all development calls, the one model every scheme would hand over: no scheme changes
the model, so one refit gives the score for all four. `later_rows` accepts this claim's name only.
"""
from lib import settings  # first, so thread limits and warnings apply before the libraries below
from sklearn.metrics import roc_auc_score

from lib.data import CATEGORICAL, MONTH, NUMERIC, TARGET, development_mask, load_calls
from lib.figures import ACCENT, INK, new_figure, save
from lib.metrics import within_month
from lib.report import count, score, show
from lib.schemes import pooled_lines, scheme_within_fold, scorable_calls, within_month_lines
from lib.splits import fit_hgb, later_rows

FEATURES = NUMERIC + CATEGORICAL  # the 19 honest features

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
X = dev[FEATURES]
y = dev[TARGET].to_numpy().astype(int)
months = dev[MONTH].to_numpy()

scheme_values = scheme_within_fold(X, y, months)  # 18 fits in all (5, 5, 4 and 4)

# The later calls, scored once by the one model. `later_rows` accepts only this claim's name.
later = later_rows(df, "schemes-against-later-months")
later_y = later[TARGET].to_numpy().astype(int)
later_month = later[MONTH].to_numpy()
later_predicted = fit_hgb(X, y, later[FEATURES])
kept_y, kept_predicted, kept_month, scored, left_out = scorable_calls(later_y, later_predicted, later_month)
later_within = within_month(kept_y, kept_predicted, kept_month, roc_auc_score)

show("later calls", count(len(later_y)))
show("later subscribed", count(int(later_y.sum())))
show("later base rate", score(later_y.mean()))
show("later months scored within", count(scored))
show("later months left out", count(left_out))
show("later calls left out of within-month", count(len(later_y) - len(kept_y)))
lines = pooled_lines("later", later_y, later_predicted) + within_month_lines("later", kept_y, kept_predicted, kept_month)
for label, text in lines:
    show(label, text)
for name, value in scheme_values.items():
    show(f"{name} within-fold ROC AUC", score(value))
    show(f"{name} later minus within-fold", score(later_within - value))

# One point per scheme's within-fold ROC AUC, and the later within-month score as a dashed line.
fig, ax = new_figure()
ax.plot(list(scheme_values), list(scheme_values.values()), "o", color=ACCENT, label="within-fold ROC AUC")
ax.axhline(later_within, color=INK, linestyle="--", label="later calls, within-month ROC AUC")
ax.set_ylabel("ROC AUC")
ax.legend(frameon=False, fontsize=8)
save(fig, "four-schemes")
```

Output:

```text
later calls: 4,249
later subscribed: 1,945
later base rate: 0.458
later months scored within: 15
later months left out: 0
later calls left out of within-month: 0
later pooled ROC AUC: 0.636
later pooled interval: 0.619 to 0.652
later within-month ROC AUC: 0.637
later within-month interval: 0.620 to 0.654
random within-fold ROC AUC: 0.706
random later minus within-fold: -0.069
grouped within-fold ROC AUC: 0.554
grouped later minus within-fold: 0.082
row-order within-fold ROC AUC: 0.513
row-order later minus within-fold: 0.123
forward within-fold ROC AUC: 0.546
forward later minus within-fold: 0.091
figure: figures/four-schemes.svg
```

The later calls are scored as the forward folds are, inside each month: their within-month ROC AUC is 0.637 (95% interval 0.620 to 0.654; 4,249 calls). Pooled over all of them it is 0.636, so pooling barely moves it.

*Figure 3.1. Each scheme's within-fold ROC AUC as a point, and the later calls' within-month ROC AUC as a dashed line.*

![Four points for the validation schemes' within-fold ROC AUCs and a dashed line for the later calls' within-month ROC AUC; one point lies above the line and three below it](https://rollingedition.ai/books/machine-learning-with-tabular-data/2027.01.1/figures/four-schemes.svg)

Figure 3.1 draws each scheme's within-fold ROC AUC as a point and the later calls' within-month ROC AUC as the dashed line. Only the random folds' point, 0.706, lies above the line. The grouped, forward and row-order points lie below it, the grouped one nearest.

The gaps that the example prints, the later score minus each scheme's, are -0.069 for random folds, 0.082 for grouped folds, 0.123 for row-order folds and 0.091 for forward folds.

No development scheme forecasts the later calls. Each one estimates development-like months, and the later calls are not like them: they subscribe at 0.458. The gaps are measured on these calls, and the example does not separate how much of each comes from the later calls being unlike development and how much from the later model's larger training set, all 36,939 development calls against 27,690 to 36,224 for the forward folds' models.

It would be tempting to pick the scheme whose within-fold score lands nearest the later score, and this chapter does not do that. The nearest is the random folds' score, the one scheme whose models train on the months they are scored on, and the random folds print no interval, so even that nearness is not shown to exceed resampling noise. Scoring each month on a model trained only on the months before it is the test that matches what the team will do, whatever the later score turns out to be. The case for forward folds rests on what each fold's model may know. A scheme that happened to match the later calls would not have that property any more than one that missed them.

## What goes wrong when validating {#validate-what-goes-wrong}

A validation score can follow every rule in this chapter and still mislead the team about the next batch. The method has limits that a team will meet, and they are listed here with the decisions the chapter made.

Every interval here resamples single calls, inside each month for the forward score, as chapter 2's intervals do. Calls in one month share its economic columns, so calls are not independent of one another, and the intervals treat them as if they were. This is the book's one stated limit on its intervals. Our reading is that the intervals are too narrow as a result, but this chapter does not measure by how much.

A forward fold trains on less data the earlier its month. The March fold trains on 27,690 calls, so the early folds measure a model with less history than the one that the team will run later. We read the forward score as understating what a model trained on all the months would do, but no example in this chapter measures that.

A row-order split can cut through a month, so a model is scored on calls from a month it has partly seen, as all four of `TimeSeriesSplit`'s cuts did here. The forward folds never do that, which is why they replace it. The March fold also shows the cost of small folds: its interval is 0.136 wide, and one fold of that size should not carry a decision by itself.

The later calls are one period, July 2009 to November 2010, so the later score is one sample of shift. It says how these models did on that period and on these calls, and it cannot say how much shift the team should expect next time.

The forward score depends on its four months, and the chapter made that choice. The four folds, the forward score and the choice of scheme were all made on the development calls. Another set of validation months would give another number, and the team should keep that in mind when it compares its scores with these.

Time-ordered splits of a series, with the cutoff moved forward at each step, belong to another book: [Time Series Forecasting](https://rollingedition.com/time-series-forecasting/backtest-without-looking-ahead#roll-the-cutoff-forward) covers backtests over series. This book's forward folds split independent rows by month, and they are not a backtest.

The decisions this chapter made are these:

- Validate on the four forward folds, March to June 2009, and not on random or grouped folds.
- Report the forward score as the within-month ROC AUC of the 9,249 forward calls, with its interval, the fold count and the spread. Quote a pooled ROC AUC only to show what pooling mixes.
- Choose the validation scheme by what each fold's model may know, not by any scheme's score, and not from the later calls.
- Score the later calls once, in the last example of this chapter, and report the gap to each scheme without ranking the schemes by it.

A validation score is a claim about what its model was allowed to know, and the forward folds make that claim on purpose.
