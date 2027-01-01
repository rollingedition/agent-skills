---
title: "Machine Learning with Tabular Data"
chapter: "Prepare mixed columns for a model you can read"
chapter_id: prepare-mixed-columns
book: machine-learning-with-tabular-data
edition: 2027.01.1
verified: 2027-01-01
edition_code: QJTE-BQA5
canonical: https://rollingedition.com/machine-learning-with-tabular-data/prepare-mixed-columns
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Prepare mixed columns for a model you can read,” chapter 5 of Machine Learning with Tabular Data, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/machine-learning-with-tabular-data/prepare-mixed-columns. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Prepare mixed columns for a model you can read

By the end of this chapter you can prepare each kind of column for the model that reads it, fit a logistic regression by hand and read its coefficients, and measure what each preparation choice does to the forward score. The forward score here is the within-month ROC AUC on the forward folds (9,249 calls).

The calls file mixes numbers, labels, a code for unknown and a number that stands for never. [Chapter 1](#look-at-the-calls) left those codes as raw values, and [chapter 2](#start-from-baselines) fitted a logistic regression on three numeric columns, the only kind of column it could read. A logistic regression can't read a job title or a code as it stands. Given `pdays` as it is in the file, it treats 999 as the largest value of a number, which is not what the value means. Each preparation in this chapter answers one of those problems, and each is measured on the same forward calls, so the choices can be compared.

## A first look at the table {#a-first-look-at-the-table}

Before a column can be prepared, the team has to know what kind of column it is, and the file's own types are not always a reliable guide. This section writes a report a person can open, counts the columns by dtype, and shows where a dtype check misleads.

The example first writes skrub's `TableReport`, a single HTML file that describes every column of a table, with its type, its missing values and its distribution. It writes the report to a temporary folder that is removed when the example ends, and it prints no part of the HTML.

Example `table-report-summary` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · skrub 0.12.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Write skrub's table report for the development calls, then print a few facts about the table itself.

The report is a large HTML file. Its text changes from one write to the next (report id, element ids, timestamp), so
this example prints no part of it and does not hash it. It writes the report into a temporary folder that is removed
when the example ends, and prints only the row count and the column counts by kind, which the table fixes.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before skrub loads)
import tempfile
from pathlib import Path

import pandas as pd
import skrub

from lib import report
from lib.data import development_mask, load_calls

df = load_calls()
dev = df[development_mask(df)]

# verbose=0 stops skrub from printing its progress lines; they are not part of the report.
with tempfile.TemporaryDirectory() as folder:
    skrub.TableReport(dev, verbose=0).write_html(Path(folder) / "table-report.html")
    written = (Path(folder) / "table-report.html").stat().st_size > 0
assert written, "the report file is empty"

# Kinds come from the dtype the file loads with: numbers, categories, or text (pandas 3's `str`).
kinds = {"numbers": [], "categories": [], "text": []}
for column, dtype in dev.dtypes.items():
    if isinstance(dtype, pd.CategoricalDtype):
        kinds["categories"].append(column)
    elif pd.api.types.is_numeric_dtype(dtype):
        kinds["numbers"].append(column)
    else:
        kinds["text"].append(column)

report.show("development calls (rows)", report.count(len(dev)))
report.show("columns in the table", report.count(dev.shape[1]))
for kind in sorted(kinds):
    report.show(f"columns that are {kind}", report.count(len(kinds[kind])))
```

Output:

```text
development calls (rows): 36,939
columns in the table: 25
columns that are categories: 12
columns that are numbers: 12
columns that are text: 1
```

The development calls have 25 columns. By dtype, the columns are 12 categories, 12 numbers and 1 text column. Those counts describe the table, not the model. The model reads only the honest columns, the ones known when the team picks a client to call, which [chapter 4](#ask-when-each-column-is-known) sets out.

The dtype is the type pandas stores each column with, and a check on it can mislead. In pandas 3.1.2, a column of text gets the `str` dtype by default, not the older `object` dtype ([pandas release notes](https://pandas.pydata.org/docs/whatsnew/v3.0.0.html)). A check that looks for `object` still finds such columns, but it warns, because that behaviour changes in pandas 4; the example shows both. A second check runs the test for `str` and compares the categorical columns with the list that the book's code uses.

Example `string-columns` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""List the honest columns by the dtype they load with, and check the text columns the way pandas 3 reports them.

Pandas 3 stores text in a `str` dtype rather than `object`; a check for `object` still selects it but warns. The example prints the
columns of each dtype, the columns `select_dtypes("object")` returns (with the warning pandas 3 raises for it), and then
converts one column itself to show what a text column becomes.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before pandas loads)
import warnings

import pandas as pd

from lib import report
from lib.data import CATEGORICAL, NUMERIC, development_mask, load_calls

df = load_calls()
dev = df[development_mask(df)]
honest = list(NUMERIC) + list(CATEGORICAL)

by_dtype = {}
for column in honest:
    by_dtype.setdefault(str(dev[column].dtype), []).append(column)
for dtype_name in sorted(by_dtype):
    report.show(f"honest columns with dtype {dtype_name}", ", ".join(sorted(by_dtype[dtype_name])))

# Passing "object" also selects `str` columns, and pandas 3 warns about it. The warning is caught here so its class
# can be printed; the selection itself is the thing to see.
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    object_columns = dev.select_dtypes(include="object").columns.tolist()
report.show("select_dtypes('object') returns", ", ".join(object_columns))
report.show("warning from that call", caught[0].category.__name__)

# The check that finds text columns in pandas 3 names the `str` dtype.
text_columns = dev.select_dtypes(include="str").columns.tolist()
report.show("select_dtypes('str') returns", ", ".join(text_columns))

# A column of text that this example converts itself: its dtype is `str`, not `object`.
job_text = dev["job"].astype(str)
report.show("dtype of a column converted to text", str(job_text.dtype))
assert job_text.dtype != object, "pandas 3 gives text the str dtype"

# The categorical list of the book is the list of honest columns that load as `category`.
loaded_as_category = sorted(c for c in honest if isinstance(dev[c].dtype, pd.CategoricalDtype))
assert loaded_as_category == sorted(CATEGORICAL), "the categorical columns differ from CATEGORICAL"
report.show("honest columns (numeric and categorical)", report.count(len(honest)))
```

Output:

```text
honest columns with dtype category: contact, day_of_week, default, education, housing, job, loan, marital, month, poutcome
honest columns with dtype float64: cons_conf_idx, cons_price_idx, emp_var_rate, euribor3m, nr_employed
honest columns with dtype int64: age, campaign, pdays, previous
select_dtypes('object') returns: call_month
warning from that call: Pandas4Warning
select_dtypes('str') returns: call_month
dtype of a column converted to text: str
honest columns (numeric and categorical): 19
```

The honest columns split into three groups by dtype: ten of category type, five of float and four of integer, 19 in all. The old `object` check still returns `call_month`, and it raises a warning. The `str` check returns the same column, so a check for text has to name `str` to be honest. `call_month` is not one of the 19 honest columns, so the models in this chapter never read it. The run also confirms that a converted text column has the `str` dtype. [Loading the file](#look-at-the-calls) with its text columns as `category` is therefore a deliberate step, not a default.

## A linear model you can read {#a-linear-model-you-can-read}

A logistic regression is the simplest model in this book that reads the columns as numbers. **Logistic regression** is a model for yes-or-no outcomes: it multiplies each input by a learned weight, adds them up and turns the sum into a probability between 0 and 1. Each weight shows which way its input pushes the prediction. Here the outcome is whether the client subscribes, and the inputs are a call's columns. The sum takes in one learned constant as well, the intercept, and the logistic function turns it into the probability. A weight also says how far its column pushes the score, with the other columns held where they are. That is why the model can be read: a person can look at its weights.

The model learns its weights by gradient descent. **Gradient descent** is a way to train a model: work out how the error changes as each weight changes, move every weight a small step in the direction that lowers the error, and repeat until the error stops falling. The process needs a size for the steps and a point at which to stop. Here the error is the model's loss, and the run stops after a fixed 100 steps, taken by hand on the three columns of [chapter 2's baseline](#start-from-baselines): `age`, `campaign` and `previous`. The run scales each column first, subtracting its mean and dividing by its spread, and it takes both numbers from the 2008 calls alone. That is the rule from [chapter 4](#fit-on-training-rows-only): anything a preparation learns comes from the training rows.

Example `logistic-by-hand` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Fit chapter 2's three-column logistic regression by gradient descent in numpy, and match scikit-learn's coefficients.

The columns are standardised with the 2008 calls only, then the coefficients are found by 100 full-batch steps of size
`1 / L` (`step_size`). The same training calls fitted by `LogisticRegression` give the same coefficients to three
decimals; the largest difference is printed. The coefficients are on standardised columns, so they are not odds ratios
per year or per call until chapter 5's odds-ratio example converts them.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
import numpy as np
from sklearn.linear_model import LogisticRegression

from lib import report
from lib.baselines import BASELINE_COLUMNS
from lib.data import TARGET, load_calls, next_months_masks
from lib.linear import logistic_gd, standardise_fit, step_size

STEPS = 100  # the steps at which the descent matches scikit-learn to three decimals (TB-17)

df = load_calls()
train_mask, _ = next_months_masks(df)
train = df[train_mask]
X = train[list(BASELINE_COLUMNS)].to_numpy(dtype=float)
y = train[TARGET].to_numpy()

# The mean and scale come from the 2008 calls only, and the same two arrays would scale any later call.
mean, scale = standardise_fit(X)
Z = (X - mean) / scale
lr = step_size(Z, alpha=1.0)
report.show("training calls", report.count(len(y)))
report.show("steps", str(STEPS))

hand = logistic_gd(Z, y, lr, STEPS, alpha=1.0)

# The same objective in scikit-learn: alpha=1.0 is its old C=1.0, and a tight tolerance keeps the two fits equal.
library = LogisticRegression(alpha=1.0, tol=1e-10, max_iter=1000).fit(Z, y)
library_coef = np.r_[library.intercept_, library.coef_[0]]

names = ["intercept"] + list(BASELINE_COLUMNS)
for name, mine, theirs in zip(names, hand, library_coef):
    report.show(f"{name}, by hand (standardised)", report.score(mine))
    report.show(f"{name}, LogisticRegression", report.score(theirs))

largest = float(np.max(np.abs(hand - library_coef)))
report.show("largest difference between the two", report.score(largest))
assert largest < 5e-4, "gradient descent did not match LogisticRegression to three decimals"
```

Output:

```text
training calls: 27,690
steps: 100
intercept, by hand (standardised): -2.987
intercept, LogisticRegression: -2.987
age, by hand (standardised): -0.076
age, LogisticRegression: -0.076
campaign, by hand (standardised): -0.093
campaign, LogisticRegression: -0.093
previous, by hand (standardised): -0.050
previous, LogisticRegression: -0.050
largest difference between the two: 0.000
```

The hand version and scikit-learn's `LogisticRegression` agree on the intercept and on all three weights to three decimal places. The weights for `age`, `campaign` and `previous` are -0.076, -0.093 and -0.050. The largest difference between the two versions, intercept included, is 0.000, so the library does the same arithmetic the book does by hand.

These weights are per standard deviation of each column, because the columns were scaled first. They are not per year or per call. The section on [reading odds ratios](#read-odds-ratios) turns them into a unit a reader can use. The run also uses a penalty of 1.0 on the weights, which the section on [regularisation and scaling](#regularisation-and-scaling) explains.

## Regularisation and scaling {#regularisation-and-scaling}

Once a model has many columns, its weights can grow large to fit noise in the training rows. **Regularisation** is a limit on a model's complexity during training, most often a penalty that grows with the size of its weights. A weight stays large only if the data supports it well, which can reduce [overfitting](#grow-a-tree-and-overfit). Here the limit is such a penalty, and `alpha` sets its strength. A larger `alpha` is a stronger penalty and a smaller weight. The scaling in [a linear model you can read](#a-linear-model-you-can-read) matters here too, because a penalty treats every weight alike, and a column measured in large units would otherwise need only a tiny weight to count.

How strong should the penalty be on the model this chapter builds? That model scales its numbers, gives each categorical column one 0-or-1 column per level (the section on [encodings for each model](#encodings-for-each-model)), and reads `age` as a spline (the section on [age without a straight line](#age-without-a-straight-line)). The grid starts at 1.0 and goes up by factors of ten, and it stops at the first value whose score falls.

Example `alpha-path` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Choose the penalty `alpha` on the forward folds, for the model the book carries: one-hot categories, scaled numbers and the age spline.

The grid starts at `alpha = 1.0` and goes up by powers of ten. Each value is fitted on each fold's training calls and
scored on the forward calls (March to June 2009), within each month and averaged, never on a later call. The first
value whose successor scores lower, or whose paired difference from its successor is not established, is the chosen
one. `lib.linear.FINAL_ALPHA` must hold that value, so every later example uses the same penalty.
The last lines fit a numeric-only model with the old `C` argument, which warns, and show that `C = 1 / alpha` gives the
same coefficients.
"""
from lib import report, settings  # noqa: F401  (settings first: thread limits and warnings apply before scikit-learn loads)
from lib.intervals import established
from lib.linear import (FINAL_ALPHA, c_argument_check, development_calls, forward_metrics, paired_verdict)

GRID = tuple(10.0 ** k for k in range(7))  # 1.0 to 1,000,000.0, by powers of ten

dev, y, y_fwd, month_fwd, path = development_calls()
auc, paired, interval = forward_metrics(y_fwd, month_fwd)

scores = {GRID[0]: path(GRID[0])}
report.show(f"alpha {GRID[0]}, within-month forward ROC AUC", report.score(auc(scores[GRID[0]])))
chosen = None
for previous, alpha in zip(GRID, GRID[1:]):
    scores[alpha] = path(alpha)
    report.show(f"alpha {alpha}, within-month forward ROC AUC", report.score(auc(scores[alpha])))
    if auc(scores[alpha]) < auc(scores[previous]):
        chosen = previous  # the score turns down at the next value, so the value before it is the choice
        break
if chosen is None:
    # The score never turns down on the grid: stop at the first step whose paired difference is not established.
    for previous, alpha in zip(GRID, GRID[1:]):
        _, low, high = paired(scores[alpha], scores[previous])
        if not established(low, high):
            chosen = previous
            break

assert chosen is not None, "the grid ended before the score turned down; widen GRID"
report.show("choosing rule", "the largest alpha, from 1.0 by powers of ten, before the within-month forward score falls "
                             "at the next value; if it never falls, the first alpha whose paired difference from the next is not established")
report.show("chosen alpha", f"{chosen:.1f}")
assert chosen == FINAL_ALPHA, "lib.linear.FINAL_ALPHA must hold the value this example chooses"
low, high = interval(scores[chosen])
report.show(f"alpha {chosen}, within-month forward ROC AUC, 95% interval",
            f"{report.score(low)} to {report.score(high)}; {report.count(len(y_fwd))} calls")

# The chosen value against alpha = 1.0, the penalty of the first model in the book.
difference, low, high = paired(scores[chosen], scores[GRID[0]])
report.show(f"paired difference, alpha {chosen} minus alpha 1.0, within-month forward ROC AUC",
            f"{report.score(difference)} (95% interval {report.score(low)} to {report.score(high)}; "
            f"{report.count(len(y_fwd))} calls)")
report.show("verdict", paired_verdict(low, high))

# `C` is the old argument, with C = 1 / alpha. Scikit-learn warns about it, so the warning is recorded here.
warning, text, largest = c_argument_check(dev, y)
report.show("warning from C=1.0", warning)
report.show("warning text", text)
report.show("largest coefficient difference, C=1.0 against alpha=1.0", report.score(largest))
```

Output:

```text
alpha 1.0, within-month forward ROC AUC: 0.599
alpha 10.0, within-month forward ROC AUC: 0.603
alpha 100.0, within-month forward ROC AUC: 0.612
alpha 1000.0, within-month forward ROC AUC: 0.625
alpha 10000.0, within-month forward ROC AUC: 0.636
alpha 100000.0, within-month forward ROC AUC: 0.592
choosing rule: the largest alpha, from 1.0 by powers of ten, before the within-month forward score falls at the next value; if it never falls, the first alpha whose paired difference from the next is not established
chosen alpha: 10000.0
alpha 10000.0, within-month forward ROC AUC, 95% interval: 0.618 to 0.653; 9,249 calls
paired difference, alpha 10000.0 minus alpha 1.0, within-month forward ROC AUC: 0.037 (95% interval 0.025 to 0.048; 9,249 calls)
verdict: established: the paired interval excludes 0
warning from C=1.0: FutureWarning
warning text: 'C' was deprecated in version 1.10 and will be removed in 1.14. Use alpha instead.
largest coefficient difference, C=1.0 against alpha=1.0: 0.000
```

On this model the penalty moves the forward score, and a strong one ranks better. The within-month ROC AUC is 0.599 at `alpha` 1.0, 0.636 at `alpha` 10,000, and 0.592 at `alpha` 100,000, which is below even the score at 1.0.

The printed rule takes the largest value before the score falls, so the chosen value is 10000.0, with an interval of 0.618 to 0.653; 9,249 calls. Its gain over the default is 0.037 (95% interval 0.025 to 0.048; 9,249 calls), and the paired interval excludes 0, so the gain is established. The grid steps by factors of ten, so values between 1,000 and 100,000 other than 10,000 are not tried.

The output does not say why. One possibility, which no example tests, is that weaker penalties fit patterns of the earlier months that do not carry into the next one.

The choice follows the book's rule from [chapter 3](#choose-on-folds-score-once): settings are chosen on the forward folds, and the later calls stay untouched. The cost is that the chosen value is scored on the same calls it was chosen on, so its forward score is in its favour by an amount this chapter does not measure, and every later choice in the chapter is made the same way. The forward score also reads only the order of the calls within each month, so it says nothing about what the penalty does to the size of the probabilities.

The same run also shows a change in the library. In scikit-learn 1.10.0, the `C` parameter of `LogisticRegression` is deprecated and will be removed in version 1.14. `alpha` replaces it, with `alpha = 1/C`, so the default `alpha` of 1.0 is the old default `C=1.0` ([scikit-learn release notes](https://scikit-learn.org/stable/whats_new/v1.10.html); [the `LogisticRegression` page](https://scikit-learn.org/1.10/modules/generated/sklearn.linear_model.LogisticRegression.html)). The output prints the warning that `C=1.0` raises, and shows that `C=1.0` gives the same coefficients as `alpha=1.0`, to 0.000. Use `alpha` in any code you write.

## Encodings for each model {#encodings-for-each-model}

A categorical column such as `job` has no order and no size, so a model needs it in a numeric form. The two common forms are the ones this section compares. **One-hot encoding** turns a category into numbers: each possible value gets its own position, which holds 1 for the value present and 0 for all the others. A model can then use the category without treating it as an amount. Here each position is a column, one for each level. **Ordinal encoding** turns a column of categories into numbers by giving each category an integer, such as low 0, medium 1, high 2. The integers carry an order, so a linear model reads an order into the categories even when they have none. In such a model, one-hot gives each level its own weight, and ordinal gives the whole column one.

The boosting model is different. `make_hgb()`, the book's histogram [gradient boosting](#boosting-from-scratch) model, can read a `category` column directly, so a third choice is to give it the category itself. The comparison therefore has two models and two encodings for each. The logistic regression gets one-hot or ordinal codes. The boosting model gets native categories or ordinal codes. Each row of the table is one score on the forward calls, within-month, with its interval.

Example `encoders-compared` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Compare two ways of coding the categorical columns, for a logistic regression and for boosting, on the forward folds.

The logistic regression reads a one-hot column per level; the boosting model reads a category as it is (`make_hgb`
with `category` columns) or as one whole number per level (ordinal codes). Each model is scored on the forward calls,
within each month and averaged, with an interval, and the two codings of each model are compared on the same
resampled calls. The penalty of the logistic regression is the one `alpha-path` chose.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
import numpy as np
from sklearn.preprocessing import OneHotEncoder

from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.features import onehot_by_hand, onehot_scaled_pipeline, ordinal_codes
from lib.linear import FINAL_ALPHA, forward_scores, print_difference, print_score
from lib.models import make_hgb


df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()

# One-hot columns written out in numpy, checked against scikit-learn's encoder on the job column.
levels = list(dev["job"].cat.categories)
encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False).fit(dev[["job"]])
assert np.array_equal(onehot_by_hand(dev["job"], levels), encoder.transform(dev[["job"]])), "one-hot codes differ"

codes = dev[NUMERIC].join(ordinal_codes(dev, CATEGORICAL))
features = list(NUMERIC) + list(CATEGORICAL)

logistic_onehot = forward_scores(lambda: onehot_scaled_pipeline(NUMERIC, CATEGORICAL, FINAL_ALPHA), dev[features], y, months)
logistic_ordinal = forward_scores(lambda: onehot_scaled_pipeline(list(codes.columns), [], FINAL_ALPHA), codes, y, months)
boost_native = forward_scores(make_hgb, dev[features], y, months)
boost_ordinal = forward_scores(make_hgb, codes, y, months)

print_score("logistic regression, one-hot columns, within-month forward ROC AUC", y, months, logistic_onehot)
print_score("logistic regression, ordinal codes, within-month forward ROC AUC", y, months, logistic_ordinal)
print_score("boosting, category columns, within-month forward ROC AUC", y, months, boost_native)
print_score("boosting, ordinal codes, within-month forward ROC AUC", y, months, boost_ordinal)
print_difference("difference, logistic one-hot minus logistic ordinal", y, months, logistic_onehot, logistic_ordinal)
print_difference("difference, boosting category minus boosting ordinal", y, months, boost_native, boost_ordinal)
```

Output:

```text
logistic regression, one-hot columns, within-month forward ROC AUC: 0.621 (95% interval 0.603 to 0.638; 9,249 calls)
logistic regression, ordinal codes, within-month forward ROC AUC: 0.620 (95% interval 0.602 to 0.637; 9,249 calls)
boosting, category columns, within-month forward ROC AUC: 0.546 (95% interval 0.528 to 0.563; 9,249 calls)
boosting, ordinal codes, within-month forward ROC AUC: 0.565 (95% interval 0.547 to 0.582; 9,249 calls)
difference, logistic one-hot minus logistic ordinal: 0.000 (95% interval -0.008 to 0.008; 9,249 calls)
verdict: no difference that this data can show: the paired interval includes 0
difference, boosting category minus boosting ordinal: -0.0199 (95% interval -0.0378 to -0.0002; 9,249 calls)
verdict: established: the paired interval excludes 0
```

| Model | Encoding | Within-month forward ROC AUC |
| --- | --- | --- |
| Logistic regression | One-hot columns | 0.621 (95% interval 0.603 to 0.638; 9,249 calls) |
| Logistic regression | Ordinal codes | 0.620 (95% interval 0.602 to 0.637; 9,249 calls) |
| Boosting, `make_hgb()` | Native categories | 0.546 (95% interval 0.528 to 0.563; 9,249 calls) |
| Boosting, `make_hgb()` | Ordinal codes | 0.565 (95% interval 0.547 to 0.582; 9,249 calls) |

For the logistic regression, the difference, one-hot minus ordinal, is 0.000 (95% interval -0.008 to 0.008; 9,249 calls). On these calls the two codings are not told apart: the interval includes 0, so there is no difference that this data can show. The paired interval comes from resampling the same calls for both scores, as [chapter 2](#compare-on-the-same-calls) describes. For the boosting model, the difference, native categories minus ordinal codes, is -0.0199 (95% interval -0.0378 to -0.0002; 9,249 calls). The ordinal codes are ahead there, and the gap is established, but the interval's upper end is close to 0, so the margin is narrow.

The logistic regression of [when a linear model is enough](#when-a-linear-model-is-enough) still uses one-hot codes, because a level can be read on its own. Each level has its own weight, and the odds ratios of the section on [reading odds ratios](#read-odds-ratios) read one level at a time. An ordinal code cannot be read that way. It is the level's position in the column's sorted category list, so its single weight applies to an alphabetical order that means nothing: `admin.` is 0. On these calls the score shows no cost for the choice.

## Unknown and the sentinel {#unknown-and-the-sentinel}

Two values in the file need a decision before any model reads them. A **missing value**, in a table of data, is a cell in which nothing was recorded, such as an age that a customer did not give. Before a model reads the column, the gap can be filled with a typical value or kept as a value of its own. A **sentinel value** is an ordinary-looking value that stands for something else, such as 999 in a column of days since the last contact, for a customer who was never contacted. A model that takes it for a real number learns from a quantity that was never measured. So the two call for different treatments.

The file has both. Its `unknown` labels mark an answer that a client did not give, which a team may want to keep as a level of its own. Its `pdays` column uses 999 for a client who was never contacted before. The counts below are on the development calls.

Example `unknown-counts` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Count the two codes in the development calls that stand for something other than a value: `unknown` and 999.

`unknown` is a level of a categorical column: the client's answer was not recorded, which is a real answer for some
clients. `pdays` is the number of days since the client was last called, and 999 means never called before, so it is a
sentinel: a number that stands for a state. The example prints how many calls carry each code, and the subscribed rate
of the calls with each value of `pdays` (a descriptive count, no model).
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before pandas loads)

from lib import report
from lib.data import CATEGORICAL, TARGET, development_mask, load_calls

SENTINEL = 999

df = load_calls()
dev = df[development_mask(df)]
report.show("development calls", report.count(len(dev)))

for column in sorted(CATEGORICAL):
    report.show(f"unknown in {column}", report.count(int((dev[column] == "unknown").sum())))

never_called = dev["pdays"] == SENTINEL
report.show("calls with pdays 999", report.count(int(never_called.sum())))
report.show("share of calls with pdays 999", report.rate(never_called.mean()))
report.show(
    "subscribed rate, pdays 999",
    report.rate(dev.loc[never_called, TARGET].mean()) + f" ({report.count(int(never_called.sum()))} calls)",
)
report.show(
    "subscribed rate, other pdays",
    report.rate(dev.loc[~never_called, TARGET].mean()) + f" ({report.count(int((~never_called).sum()))} calls)",
)
```

Output:

```text
development calls: 36,939
unknown in contact: 0
unknown in day_of_week: 0
unknown in default: 8,497
unknown in education: 1,423
unknown in housing: 883
unknown in job: 287
unknown in loan: 883
unknown in marital: 72
unknown in month: 0
unknown in poutcome: 0
calls with pdays 999: 36,597
share of calls with pdays 999: 0.991
subscribed rate, pdays 999: 0.070 (36,597 calls)
subscribed rate, other pdays: 0.404 (342 calls)
```

Six categorical columns hold `unknown`. The largest is `default`, with 8,497 development calls, followed by `education` with 1,423. The other four have 883 or fewer calls each. Four categorical columns have none: `contact`, `day_of_week`, `month` and `poutcome`.

The sentinel dominates its column. Most calls, 36,597 of them, have `pdays` equal to 999. The subscribed rate among those calls is 0.070 (36,597 calls). Among the other calls it is 0.404 (342 calls). These are descriptions of the calls, not effects of the value. The output does not isolate what makes the two groups differ, so the rates are not a reason to treat 999 in any one way.

## Unknown as a value or a gap {#unknown-as-value-or-gap}

The `unknown` label can be kept as a level of its column, so that a client with no answer counts as one more kind of answer. Or it can be replaced by a missing value, so that the model handles it as a gap. The first is the natural reading of the data. The second is what many pipelines do by default. This section checks what the choice does for `make_hgb()`, the book's boosting model, on the forward calls.

Example `unknown-as-category-or-missing` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Compare boosting with `unknown` kept as a level against boosting with `unknown` replaced by a missing value.

Both models use the same 19 features on the same forward folds, so the paired interval compares only the coding of
`unknown`. Scores are within each forward month and averaged. The example prints both scores with their intervals, the
paired difference, and how many calls get a different score under the two codings.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
import numpy as np

from lib import report
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.features import unknown_as_missing
from lib.linear import forward_scores, print_difference, print_score
from lib.models import make_hgb

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()
features = list(NUMERIC) + list(CATEGORICAL)

kept = forward_scores(make_hgb, dev[features], y, months)
missing = forward_scores(make_hgb, unknown_as_missing(dev, CATEGORICAL)[features], y, months)

print_score("boosting, unknown kept as a level, within-month forward ROC AUC", y, months, kept)
print_score("boosting, unknown as a missing value, within-month forward ROC AUC", y, months, missing)
print_difference("difference, kept minus missing", y, months, kept, missing)
report.show("calls whose two scores differ", report.count(int(np.sum(kept != missing))))
```

Output:

```text
boosting, unknown kept as a level, within-month forward ROC AUC: 0.546 (95% interval 0.528 to 0.563; 9,249 calls)
boosting, unknown as a missing value, within-month forward ROC AUC: 0.546 (95% interval 0.528 to 0.563; 9,249 calls)
difference, kept minus missing: 0.0000 (95% interval 0.0000 to 0.0000; 9,249 calls)
verdict: no difference that this data can show: the paired interval includes 0
calls whose two scores differ: 0
```

The two codings give the same within-month ROC AUC. With `unknown` kept as a level, the score is 0.546 (95% interval 0.528 to 0.563; 9,249 calls). With it as a missing value, the score is 0.546 (95% interval 0.528 to 0.563; 9,249 calls). The paired difference is 0.0000 (95% interval 0.0000 to 0.0000; 9,249 calls). The example confirms the design: the calls whose two scores differ number 0, so the paired interval has no width, and it includes 0. The verdict is no difference that this data can show.

The design is documented. Histogram gradient boosting treats a missing value in a categorical column as a category of its own ([the categorical features section of the 1.10 user guide](https://scikit-learn.org/1.10/modules/ensemble.html)), and `OneHotEncoder` encodes a missing value as its own category too, so for native categories the two codings are the same model. With ordinal codes, the encoding this chapter gives `make_hgb()`, the two codings do differ: `ordinal_codes` turns a missing value into code -1, below the first level, while `unknown` is the last code. This chapter does not compare them.

## Sentinel as missing with an indicator {#sentinel-as-missing-with-indicator}

Keeping 999 as a number is the easiest preparation, and it is also the one a linear model reads most strangely, since the model sees 999 as a value far from the rest. The other option is to treat 999 as a missing value, fill the gap with the median, and add an indicator column that records which calls had the gap. The indicator keeps one fact about the change: which calls were never contacted, whatever number was filled in. scikit-learn's `SimpleImputer` does both steps when `add_indicator=True` is set ([the `SimpleImputer` page](https://scikit-learn.org/1.10/modules/generated/sklearn.impute.SimpleImputer.html)).

This run compares the same one-hot logistic regression as in the [encodings section](#encodings-for-each-model), once with `pdays` as a number and once with `pdays` as missing plus the indicator, on the forward calls. The median and the scaling are fitted inside each training fold, as in [the pipeline of chapter 4](#fit-on-training-rows-only).

Example `sentinel-as-missing` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Compare two ways of reading `pdays`, in the same logistic regression, on the forward folds.

As a number, 999 stays in the column and the model reads it as a very large number of days. As a missing value with an
indicator, 999 becomes missing, a flag column `pdays_was_999` marks the calls that had it, and the median of the
training calls fills the gap inside each fold. Both fits use the same penalty and the same other columns, so the paired
interval compares only how `pdays` is read. Scores are within each forward month and averaged.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)

from lib import report
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.features import onehot_scaled_pipeline, sentinel_as_missing
from lib.linear import FINAL_ALPHA, forward_scores, print_difference, print_score

SENTINEL_FLAG = "pdays_was_999"

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()

treated = sentinel_as_missing(dev)
report.show("calls with pdays missing after the change", report.count(int(treated["pdays"].isna().sum())))

number_scores = forward_scores(
    lambda: onehot_scaled_pipeline(NUMERIC, CATEGORICAL, FINAL_ALPHA), dev[list(NUMERIC) + list(CATEGORICAL)], y, months)
missing_scores = forward_scores(
    lambda: onehot_scaled_pipeline(list(NUMERIC) + [SENTINEL_FLAG], CATEGORICAL, FINAL_ALPHA),
    treated[list(NUMERIC) + [SENTINEL_FLAG] + list(CATEGORICAL)], y, months)

print_score("logistic regression, pdays as a number, within-month forward ROC AUC", y, months, number_scores)
print_score("logistic regression, pdays missing with indicator, within-month forward ROC AUC", y, months, missing_scores)
print_difference("difference, as a number minus missing with indicator", y, months, number_scores, missing_scores)
```

Output:

```text
calls with pdays missing after the change: 36,597
logistic regression, pdays as a number, within-month forward ROC AUC: 0.621 (95% interval 0.603 to 0.638; 9,249 calls)
logistic regression, pdays missing with indicator, within-month forward ROC AUC: 0.609 (95% interval 0.590 to 0.627; 9,249 calls)
difference, as a number minus missing with indicator: 0.012 (95% interval 0.006 to 0.018; 9,249 calls)
verdict: established: the paired interval excludes 0
```

In this run, 36,597 calls had `pdays` made missing. Keeping 999 as a number scores 0.621 (95% interval 0.603 to 0.638; 9,249 calls), and the missing version with an indicator scores 0.609 (95% interval 0.590 to 0.627; 9,249 calls). The difference, as a number minus missing with an indicator, is 0.012 (95% interval 0.006 to 0.018; 9,249 calls). The paired interval excludes 0, so the difference is established: on these calls, keeping 999 as a number scores higher.

The output does not say why the number scores higher. The filled column and the indicator together carry everything that 999 as a number carries: the raw value is the filled value plus (999 minus the median) times the indicator. So the indicator model can represent anything the number model can. [What goes wrong, and what we decided](#columns-what-goes-wrong) records the choice this book makes.

## Age without a straight line {#age-without-a-straight-line}

A linear model gives `age` one weight, so each extra year adds the same amount to the score. Whether that suits the calls is a question the data has to answer. A **spline** is a smooth curve made of simple pieces joined at points called knots. It lets a linear model follow an input whose effect bends, instead of adding the same amount for every extra unit. Here the run uses five knots and cubic pieces, and compares the logistic regression of the [encodings section](#encodings-for-each-model), with `age` as one scaled column, against the same model with `age` as a spline.

A spline makes more than one column from `age`, and the count is worth reading. With `include_bias=False`, the spline gives `n_knots + degree - 2` columns ([the `SplineTransformer` page](https://scikit-learn.org/1.10/modules/generated/sklearn.preprocessing.SplineTransformer.html)). At five knots and degree 3, that is six columns, and the example prints the same six.

Example `age-spline` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Compare the logistic regression with `age` as one scaled column against `age` as a cubic spline, on the forward folds.

A straight line in `age` gives the same change in log odds for every year of age. A spline bends: each of its basis
columns is a weight that rises and falls over the range of `age`, and the logistic regression learns one coefficient
for each. The example prints how many columns the spline makes from `age`, the two within-month forward scores with
intervals, and the paired difference. Both models use the same penalty and the same other columns.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from sklearn.preprocessing import SplineTransformer

from lib import report
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.features import SPLINE_KNOTS, onehot_scaled_pipeline
from lib.linear import FINAL_ALPHA, forward_scores, print_difference, print_score


df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()

# The number of spline columns: n_knots + degree - 2 with include_bias=False (TB-19), so 6 at five knots and degree 3.
spline = SplineTransformer(n_knots=SPLINE_KNOTS, degree=3, knots="quantile", include_bias=False).fit(dev[["age"]])
report.show("spline knots", str(SPLINE_KNOTS))
report.show("columns the spline makes from age", str(spline.n_features_out_))

features = dev[list(NUMERIC) + list(CATEGORICAL)]
straight = forward_scores(lambda: onehot_scaled_pipeline(NUMERIC, CATEGORICAL, FINAL_ALPHA), features, y, months)
bent = forward_scores(
    lambda: onehot_scaled_pipeline(NUMERIC, CATEGORICAL, FINAL_ALPHA, spline_column="age"), features, y, months)

print_score("logistic regression, age as one column, within-month forward ROC AUC", y, months, straight)
print_score("logistic regression, age as a spline, within-month forward ROC AUC", y, months, bent)
print_difference("difference, one column minus spline", y, months, straight, bent)
```

Output:

```text
spline knots: 5
columns the spline makes from age: 6
logistic regression, age as one column, within-month forward ROC AUC: 0.621 (95% interval 0.603 to 0.638; 9,249 calls)
logistic regression, age as a spline, within-month forward ROC AUC: 0.636 (95% interval 0.618 to 0.653; 9,249 calls)
difference, one column minus spline: -0.015 (95% interval -0.020 to -0.010; 9,249 calls)
verdict: established: the paired interval excludes 0
```

The spline makes 6 columns from `age`. With `age` as one column the within-month ROC AUC is 0.621 (95% interval 0.603 to 0.638; 9,249 calls), and with the spline it is 0.636 (95% interval 0.618 to 0.653; 9,249 calls). The difference, one column minus spline, is -0.015 (95% interval -0.020 to -0.010; 9,249 calls). The paired interval excludes 0, so the spline is ahead, and the gap is established.

The spline is still a linear model. Each of its six columns has its own weight, so the reader has six numbers to read where there was one. The odds ratios of the section on [reading odds ratios](#read-odds-ratios) give `age` one number only because they come from the model with no spline, which is one more reason to read them as a reading of that model and not of the calls.

## Reading odds ratios {#read-odds-ratios}

An odds ratio is the odds of an outcome in one case divided by its odds in another, where the odds are the chance that it happens divided by the chance that it doesn't. For a logistic regression, it is the factor by which the odds change when one input rises by one unit and the others stay fixed. Above 1 the outcome becomes more likely, below 1 less likely. Here the outcome is a subscription. An odds ratio is the easiest way to read a logistic regression in its own units, because a weight per standard deviation becomes a factor per unit of the column. For a weight `coef` on a column scaled by `scale`, the odds ratio per unit is e to the power of `coef` / `scale`. For a 0-or-1 level column, the odds ratio is the factor between that level and the reference level. The code fits the model on all development calls, with no spline, at the chosen penalty, and prints the five numeric columns with the largest absolute weights per standard deviation.

At the chosen `alpha`, which is 10000.0, the penalty shrinks the weights as a group, so the odds ratios sit near 1. What the section can still read is the direction of each, above or below 1, and which columns the model leaned on. It cannot say how large each effect is.

Example `odds-ratios` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Read the logistic regression: the five numeric columns with the largest coefficients, as odds ratios per raw unit.

The model is the one-hot logistic regression of `sentinel-as-missing`'s comparison with `pdays` as a number and `age` as
one scaled column, fitted once on all development calls at the chosen penalty. Its coefficients are on standardised
columns, so each is divided by the column's scale to give the change in odds for one raw unit (`odds_ratio_per_unit`).
An odds ratio describes this model's fit to these calls; it does not say what one more unit does to a client. One
category level is read the same way against a reference level. The same readings at `alpha = 1.0` show what the chosen
penalty does to them. The example scores nothing.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)

from lib import report
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.features import onehot_scaled_pipeline
from lib.linear import FINAL_ALPHA, odds_readings

SHOWN = 5
LEVEL_COLUMN, LEVEL, REFERENCE = "poutcome", "success", "nonexistent"  # one level read against the reference level
LEVEL_LABEL = f"{LEVEL_COLUMN} = {LEVEL} against reference level {REFERENCE}"

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
X, y = dev[list(NUMERIC) + list(CATEGORICAL)], dev[TARGET].to_numpy()


def fit(alpha):
    return onehot_scaled_pipeline(NUMERIC, CATEGORICAL, alpha).fit(X, y)


model = fit(FINAL_ALPHA)
# The columns with the largest absolute slopes at the chosen penalty; ties go to the name that sorts first. The
# penalty-1.0 fit below reads the same columns and the same level.
slopes = model.named_steps["logistic"].coef_[0][: len(NUMERIC)]
order = sorted(range(len(NUMERIC)), key=lambda i: (-abs(slopes[i]), NUMERIC[i]))
shown = sorted(order[:SHOWN], key=lambda i: NUMERIC[i])
report.show("development calls", report.count(len(dev)))

ratios, level_ratio = odds_readings(model, NUMERIC, CATEGORICAL, LEVEL_COLUMN, LEVEL, REFERENCE)
for i in shown:
    report.show(f"{NUMERIC[i]}, odds ratio per raw unit", report.score(ratios[i]))
report.show(f"{LEVEL_LABEL}, odds ratio", report.score(level_ratio))

ratios_weak, level_ratio_weak = odds_readings(fit(1.0), NUMERIC, CATEGORICAL, LEVEL_COLUMN, LEVEL, REFERENCE)
for i in shown:
    report.show(f"{NUMERIC[i]}, odds ratio per raw unit, alpha 1.0", report.score(ratios_weak[i]))
report.show(f"{LEVEL_LABEL}, odds ratio, alpha 1.0", report.score(level_ratio_weak))
```

Output:

```text
development calls: 36,939
cons_conf_idx, odds ratio per raw unit: 0.987
emp_var_rate, odds ratio per raw unit: 0.945
euribor3m, odds ratio per raw unit: 0.957
nr_employed, odds ratio per raw unit: 0.999
pdays, odds ratio per raw unit: 0.999
poutcome = success against reference level nonexistent, odds ratio: 1.005
cons_conf_idx, odds ratio per raw unit, alpha 1.0: 0.998
emp_var_rate, odds ratio per raw unit, alpha 1.0: 0.483
euribor3m, odds ratio per raw unit, alpha 1.0: 1.498
nr_employed, odds ratio per raw unit, alpha 1.0: 0.993
pdays, odds ratio per raw unit, alpha 1.0: 0.999
poutcome = success against reference level nonexistent, odds ratio, alpha 1.0: 1.102
```

The five numeric columns are printed in name order, not in size order. The order a reader may take is the one the example selected by, the size of the weight per standard deviation. The five cannot be ranked against each other in raw units, since a unit of `nr_employed` and a unit of `emp_var_rate` are different amounts. The `poutcome` ratio is per level, not per unit: it compares a call whose earlier outcome was a success with an otherwise identical call that had no earlier campaign (`nonexistent`). The one-hot columns are 0 or 1 and are not scaled, unlike the numbers.

| Reading | At the chosen `alpha` | At `alpha` 1.0 |
| --- | --- | --- |
| `cons_conf_idx`, per raw unit | 0.987 | 0.998 |
| `emp_var_rate`, per raw unit | 0.945 | 0.483 |
| `euribor3m`, per raw unit | 0.957 | 1.498 |
| `nr_employed`, per raw unit | 0.999 | 0.993 |
| `pdays`, per raw unit | 0.999 | 0.999 |
| `poutcome` = `success` against `nonexistent`, per level | 1.005 | 1.102 |

At `alpha` 1.0 the readings change in size, and one changes side: `euribor3m` sits above 1 there and below 1 at the chosen value, so its direction is not settled. The penalty does not move every ratio toward 1 either: `cons_conf_idx` is further from 1 at the chosen value than at `alpha` 1.0.

`cons_conf_idx`, `emp_var_rate` and `nr_employed` are three of the four economic columns that hold one value per month in the development calls, as [chapter 3](#why-months-leak) shows, and `euribor3m` moves with them. So "the others stay fixed" describes combinations that no month has, and these columns cannot be read apart. A column with one value per month adds the same amount to every call of that month, so it does not change the order of calls within a month, which is the order the forward score measures.

Each step in `nr_employed` moves the odds very little, because its unit is large. The `pdays` factor is read differently. Almost every call has 999 (the section on [unknown and the sentinel](#unknown-and-the-sentinel) gives the count), so its per-day factor mostly carries the contrast between never contacted, at 999, and contacted. A factor near 1 per day is a small step, but that contrast spans most of the column's range, so the per-day factor does not measure its size.

The `poutcome` ratio is near 1 at this penalty. That is not evidence that an earlier success does not matter. One possibility, which no example tests, is that `pdays` carries much the same contrast, since a call with an earlier success was contacted before.

Read these as what the model did with the calls, not what a client will do. An odds ratio describes the fitted model. It doesn't say what would happen to a client if the team changed a column, and nothing in these calls randomised the columns to find out. This reading has no spline, so its age effect is one number. The [age spline](#age-without-a-straight-line) model reads age through six columns, and a reader who wants the age effect should look there.

[Chapter 9](#a-glass-box-model) takes this kind of reading further, for models whose parts a person can add up.

## Cross-fitted target encoding {#cross-fitted-target-encoding}

[Chapter 4](#fit-on-training-rows-only) fitted a per-level mean of the label inside each training fold. That idea has a name. **Target encoding** turns a column of categories into numbers by replacing each category with the average outcome of the training rows that have it. For a training row, that average should come from other rows only (cross-fitting), so that the row's own outcome never enters its number.

The cross-fitting is the important part. Here each training call's code comes from the other folds, so it never holds that call's outcome. scikit-learn's `TargetEncoder` does this internally. Its documentation warns that `fit(X, y).transform(X)` gives different codes from `fit_transform(X, y)`, because only the second uses the cross-fitting ([the `TargetEncoder` page](https://scikit-learn.org/1.10/modules/generated/sklearn.preprocessing.TargetEncoder.html)). Its `shuffle` and `random_state` arguments are deprecated since version 1.9, so the example passes a splitter as `cv`, which carries the shuffling.

This example combines `job` and `education` into one column, `job|education`, with a level for each pair that occurs in the 2008 calls, and encodes it by hand and by the library.

Example `target-encode-by-hand` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Encode the combined column `job|education` as a target encoding by hand, and match scikit-learn's TargetEncoder.

A target encoding replaces each level by a smoothed subscribed rate of that level's training calls. The training calls
are encoded from the other folds only (cross-fitting), so a call's own label never reaches its code. The example takes
the development calls, fits the 2008 calls, and prints how many levels they hold and the largest difference from
scikit-learn's TargetEncoder on the training calls and on the development calls from March to June 2009, which both
encode from all the 2008 calls.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before scikit-learn loads)
import numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import TargetEncoder

from lib import report
from lib.data import TARGET, development_mask, load_calls, next_months_masks
from lib.encode import target_encode_by_hand
from lib.features import job_by_education
from lib.settings import SEED

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
train_mask, _ = next_months_masks(dev)
other_mask = ~train_mask
levels = job_by_education(dev).to_numpy(dtype=object)
y = dev[TARGET].to_numpy(dtype=float)

by_hand = target_encode_by_hand(levels, y, train_mask)

# scikit-learn's encoder takes a splitter as `cv`; its own shuffle and random_state arguments warn at this version.
splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
encoder = TargetEncoder(smooth="auto", cv=splitter)
library_train = encoder.fit_transform(levels[train_mask].reshape(-1, 1), y[train_mask]).ravel()
library_other = encoder.transform(levels[other_mask].reshape(-1, 1)).ravel()

report.show("levels in the 2008 calls", report.count(len(np.unique(levels[train_mask]))))
report.show("training calls encoded", report.count(int(train_mask.sum())))
report.show("other development calls encoded", report.count(int(other_mask.sum())))
report.show("largest difference on the training calls",
            report.score(float(np.max(np.abs(by_hand[train_mask] - library_train)))))
report.show("largest difference on the other calls",
            report.score(float(np.max(np.abs(by_hand[other_mask] - library_other)))))
```

Output:

```text
levels in the 2008 calls: 88
training calls encoded: 27,690
other development calls encoded: 9,249
largest difference on the training calls: 0.000
largest difference on the other calls: 0.000
```

The 2008 calls hold 88 levels of the combined column. The hand version encodes every training call and every other development call. Its largest difference from the library is 0.000 on the training calls and 0.000 on the others. The two agree, so the hand version can be used to explain what the library does.

The library's `smooth="auto"` pulls a rarely seen level's code toward the overall rate, by an amount set from an empirical Bayes estimate ([the same page](https://scikit-learn.org/1.10/modules/generated/sklearn.preprocessing.TargetEncoder.html)). The output does not print that amount, so the chapter says nothing more about it.

## What the table vectorizer selects {#what-the-table-vectorizer-chooses}

By now the chapter has chosen a preparation for each column by hand. skrub's `TableVectorizer` does the same kind of work for a whole table, column by column, from each column's type ([the `TableVectorizer` page](https://skrub-data.org/0.12/reference/generated/skrub.TableVectorizer.html)). It is a shortcut worth knowing. It also sends text and category columns to one encoder or another by their number of distinct values: columns with fewer than 40 by default get one-hot encoding, and the rest go to a high-cardinality transformer. Every categorical column here has fewer than 40 levels, and this section checks what the vectorizer picks for the 19 honest columns.

The vectorizer was fitted on the training rows of the fourth forward fold, which are the calls before June 2009. The run prints the transformer that the vectorizer selects for each column, sorted by name.

Example `table-vectorizer-choices` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · skrub 0.12.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Fit skrub's TableVectorizer on the 19 honest columns, print the encoding it chooses for each, and score boosting on it.

The vectorizer is fitted on the training calls of forward fold 4 (the 2008 calls and March to May 2009), so June 2009
is scored by a model that has not seen it. It chooses an encoder for each column from the column's type and number of
levels; the example prints each choice (the class name) sorted by column, the width of its output, and the pooled
score of boosting on that output with its interval.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before scikit-learn and skrub load)
import numpy as np
import skrub

from lib import report
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.intervals import bootstrap_interval
from lib.metrics import roc_auc_by_hand
from lib.models import make_hgb

HONEST = list(NUMERIC) + list(CATEGORICAL)
LAST_FOLD_MONTH = "2009-06"

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
train = months < LAST_FOLD_MONTH
valid = months == LAST_FOLD_MONTH

vectorizer = skrub.TableVectorizer().fit(dev.loc[train, HONEST])
X_train = vectorizer.transform(dev.loc[train, HONEST]).to_numpy(dtype=float)
X_valid = vectorizer.transform(dev.loc[valid, HONEST]).to_numpy(dtype=float)

for column in sorted(vectorizer.transformers_):
    report.show(f"encoding for {column}", type(vectorizer.transformers_[column]).__name__)
report.show("output columns", report.count(X_train.shape[1]))

model = make_hgb().fit(X_train, dev.loc[train, TARGET].to_numpy())
y_valid = dev.loc[valid, TARGET].to_numpy()
scores = model.predict_proba(X_valid)[:, 1]
low, high = bootstrap_interval(y_valid, scores, roc_auc_by_hand)
value = roc_auc_by_hand(y_valid, scores)
report.show("boosting on the vectorized June 2009 calls, ROC AUC",
            f"{report.score(value)} (95% interval {report.score(low)} to {report.score(high)}; "
            f"{report.count(len(y_valid))} calls)")
```

Output:

```text
encoding for age: PassThrough
encoding for campaign: PassThrough
encoding for cons_conf_idx: PassThrough
encoding for cons_price_idx: PassThrough
encoding for contact: OneHotEncoder
encoding for day_of_week: OneHotEncoder
encoding for default: OneHotEncoder
encoding for education: OneHotEncoder
encoding for emp_var_rate: PassThrough
encoding for euribor3m: PassThrough
encoding for housing: OneHotEncoder
encoding for job: OneHotEncoder
encoding for loan: OneHotEncoder
encoding for marital: OneHotEncoder
encoding for month: OneHotEncoder
encoding for nr_employed: PassThrough
encoding for pdays: PassThrough
encoding for poutcome: OneHotEncoder
encoding for previous: PassThrough
output columns: 60
boosting on the vectorized June 2009 calls, ROC AUC: 0.571 (95% interval 0.527 to 0.613; 715 calls)
```

Every numeric column is passed through unchanged, and every categorical column is one-hot encoded. The output has 60 columns. Boosting fitted on that output scores 0.571 (95% interval 0.527 to 0.613; 715 calls) on the calls of June 2009.

That score covers one month and one fold, so it is not the forward score. The point of the section is the choice itself. The vectorizer passes the numeric columns through unscaled and one-hot encodes the categorical columns. That matches what the chapter does by hand, except that the chapter scales the numbers, and it adds the spline and the other choices from [regularisation and scaling](#regularisation-and-scaling) to [age without a straight line](#age-without-a-straight-line).

## When a linear model is enough {#when-a-linear-model-is-enough}

The question for a team is whether a model it can read gives up anything on the score. This section answers it on these calls, with three models on the forward calls: a one-column rule, the chapter's final logistic regression, and boosting. The one-column rule uses `poutcome` alone. Each level of `poutcome` gets the subscribed rate of the training calls with that level, counted, not fitted. The final logistic regression uses one-hot codes, `pdays` as a number, the age spline and the chosen `alpha` of 10000.0. Its `pdays` and age choices are the ones the paired intervals of the sentinel and age sections supported, and its one-hot codes are the readability choice of the [encodings section](#encodings-for-each-model). Boosting is `make_hgb()`, which this chapter does not tune. It is run twice: on native categories, and on ordinal codes, the encoding that the encodings section found better for it.

Example `linear-or-boosting` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Score the one-column rule, the final logistic regression and boosting on the same forward folds, and compare them.

The final logistic regression is the chapter's model: a one-hot logistic regression at the penalty `alpha-path` chose,
with `pdays` as a number (the treatment `sentinel-as-missing` found better) and `age` as a spline (the treatment
`age-spline` found better). The one-column rule scores each `poutcome` level by its training subscribed rate, and
boosting is `make_hgb()` on the 19 honest columns. Every score is within each forward month and averaged, with an
interval; the paired difference shows whether a linear model is enough here.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
from lib.baselines import one_column_rule
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.features import onehot_scaled_pipeline, ordinal_codes
from lib.linear import FINAL_ALPHA, forward_scores, print_difference, print_score
from lib.models import make_hgb
from lib.splits import forward_predictions

SPLINE_COLUMN = "age"  # `age-spline`: the spline beat `age` as one column
RULE_COLUMN = "poutcome"  # the categorical column the one-column rule reads, as chapter 2 chose it

HONEST = list(NUMERIC) + list(CATEGORICAL)
df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()


def rule_fit_predict(X_train, y_train, X_valid):
    """Score each validation call by the training subscribed rate of its `poutcome` level (chapter 2's rule)."""
    return one_column_rule(X_train.assign(**{TARGET: y_train}), X_valid, RULE_COLUMN)


rule = forward_predictions(rule_fit_predict, dev[HONEST], y, months)
logistic = forward_scores(
    lambda: onehot_scaled_pipeline(NUMERIC, CATEGORICAL, FINAL_ALPHA, spline_column=SPLINE_COLUMN), dev[HONEST], y, months)
boosting = forward_scores(make_hgb, dev[HONEST], y, months)
# The same boosting on ordinal codes, the coding `encodings-for-each-model` chose for boosting.
codes = dev[list(NUMERIC)].join(ordinal_codes(dev, CATEGORICAL))
boosting_ordinal = forward_scores(make_hgb, codes, y, months)

print_score("one-column rule (poutcome), within-month forward ROC AUC", y, months, rule)
print_score("final logistic regression, within-month forward ROC AUC", y, months, logistic)
print_score("boosting, make_hgb(), within-month forward ROC AUC", y, months, boosting)
print_score("boosting, make_hgb() on ordinal codes, within-month forward ROC AUC", y, months, boosting_ordinal)
print_difference("difference, logistic regression minus boosting", y, months, logistic, boosting)
print_difference("difference, logistic regression minus boosting on ordinal codes", y, months, logistic,
                 boosting_ordinal)
```

Output:

```text
one-column rule (poutcome), within-month forward ROC AUC: 0.529 (95% interval 0.513 to 0.544; 9,249 calls)
final logistic regression, within-month forward ROC AUC: 0.636 (95% interval 0.618 to 0.653; 9,249 calls)
boosting, make_hgb(), within-month forward ROC AUC: 0.546 (95% interval 0.528 to 0.563; 9,249 calls)
boosting, make_hgb() on ordinal codes, within-month forward ROC AUC: 0.565 (95% interval 0.547 to 0.582; 9,249 calls)
difference, logistic regression minus boosting: 0.090 (95% interval 0.070 to 0.110; 9,249 calls)
verdict: established: the paired interval excludes 0
difference, logistic regression minus boosting on ordinal codes: 0.070 (95% interval 0.053 to 0.089; 9,249 calls)
verdict: established: the paired interval excludes 0
```

The logistic regression is ahead of boosting on ordinal codes, the encoding that the encodings section found better for boosting. The difference is 0.070 (95% interval 0.053 to 0.089; 9,249 calls), which is established. The final logistic regression scores 0.636 (95% interval 0.618 to 0.653; 9,249 calls), and boosting on ordinal codes scores 0.565 (95% interval 0.547 to 0.582; 9,249 calls). Against boosting on native categories the lead is larger, at 0.090 (95% interval 0.070 to 0.110; 9,249 calls).

The one-column rule scores 0.529 (95% interval 0.513 to 0.544; 9,249 calls).

Three limits apply to this lead. The boosting model is untuned, and its score is one run of one setting. Every setting of the logistic regression, its penalty, its spline and its `pdays` choice, was picked on these same calls, and boosting's was not. And the calls cover four months of one year, so the lead holds for those months. The output does not say why the linear model ranks ahead. [Chapter 6](#one-split-by-hand) grows a tree from the step a linear model cannot take, and gives boosting its proper hearing, with its own settings and the same forward folds.

## What goes wrong, and what we decided {#columns-what-goes-wrong}

Each choice in this chapter can go wrong in a team's work in a way that the example does not show. A missing-value rule that suits a linear model may not suit a tree, so the team should measure it for each model it uses. The file's codes are answers the data writes down: 999 and `unknown` are not gaps, and turning either into one is a decision the team makes and should write down. A penalty chosen on a ranking score says nothing about the size of the probabilities, which is a check the team has to make before it uses them. The odds ratios of [reading odds ratios](#read-odds-ratios) describe the fitted model, not the clients, and a team that reads them as causes will act on a story the calls do not support.

The decisions this chapter made, for chapter 6 onward, are these:

- **`unknown` stays a level.** The level keeps the answer the client gave, and in these encoders it costs nothing: on the forward calls, a gap and a level give the boosting model the same score.
- **`pdays` stays a number, 999 included, with no indicator.** The paired interval favours it over missing with an indicator.
- **`age` is a five-knot spline in the linear model.** The paired interval favours it over one scaled column.
- **The readable model uses one-hot codes,** because each level then has a weight a person can read, while an ordinal code's one weight applies to an alphabetical order. On these calls the two score the same within the interval.
- **Boosting scores better on ordinal codes than on native categories,** by an interval whose upper end is close to 0. Chapter 6 scores it both ways, and `make_hgb()` itself keeps chapter 1's native categories.
- **`alpha` is 10000.0 in later logistic regressions,** chosen on the forward folds by the rule in [regularisation and scaling](#regularisation-and-scaling).
- **Every preparation is fitted on training rows inside a pipeline,** so no fold's labels or later calls reach a code or a scale.

What the chapter establishes is narrow. Each choice here either moved the forward score by a measured amount or moved it by none, and on these calls the readable model is ahead of boosting. Chapter 6 has to test that lead with boosting given its own settings, before anyone takes it as a result.
