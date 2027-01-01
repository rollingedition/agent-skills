---
title: "Machine Learning with Tabular Data"
chapter: "Grow trees, boost them, and choose a library"
chapter_id: trees-boosting-and-libraries
book: machine-learning-with-tabular-data
edition: 2027.01.1
verified: 2027-01-01
edition_code: QJTE-BQA5
canonical: https://rollingedition.com/machine-learning-with-tabular-data/trees-boosting-and-libraries
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Grow trees, boost them, and choose a library,” chapter 6 of Machine Learning with Tabular Data, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/machine-learning-with-tabular-data/trees-boosting-and-libraries. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Grow trees, boost them, and choose a library

By the end of this chapter you can grow a decision tree and a boosting model by hand, check the hand version against the library on a small sample, and compare four boosting libraries with [chapter 5's](#when-a-linear-model-is-enough) linear model on the same [forward folds](#forward-folds-by-month), with the settings that make each run repeatable. The forward score is the within-month ROC AUC on the forward folds (9,249 calls). The two comparisons of [the library section](#four-libraries-same-folds) resample the calls 2,000 times, as [chapter 2](#a-score-with-an-interval) describes; the chapter's other intervals resample them 1,000 times, so that the examples finish in a practical time.

The linear model is the readable one, and on these months it ranks next month's calls better than the boosting model that [chapter 1](#score-the-next-months) used. Chapter 5 measured that lead and found it established. A result like that invites a conclusion about trees, and the conclusion would be premature. The boosting model of chapter 1 was one setting of one library. Trees can do two things the linear model cannot: bend with a column, so that one range of ages can carry a different weight from the next, and read a category as it is, without a code. So this chapter gives trees a fair hearing before anyone sets them aside. It builds one tree and one boosting model in numpy, lets the trees use the encodings and sizes that a careful team would try, compares the libraries on the same folds, and reads every tree row against the logistic regression.

## Find the first split by hand {#one-split-by-hand}

A **decision tree** is a model that predicts by asking a sequence of yes-or-no questions, each about one column of the data, such as whether a customer's age is over 30. Rows that give the same answers get the same prediction. Each question splits the rows at one cut. A cut is a value of the column: calls at or below it go to the left branch, and the rest go right. To choose a question, the tree tries every column and every cut, and keeps the split whose two branches score best. A branch scores by the **log loss** of its calls, the measure of [chapter 2](#precision-log-loss-brier) that rewards a probability close to the outcome and punishes a confident miss. The split with the lowest log loss across its two branches wins.

Run once by hand, the search shows its mechanism, which is the point here. Every tree in the chapter is grown one question at a time like this, though the score of a split varies: the trees of the next section and the forest use Gini impurity, scikit-learn's default, which measures how mixed the calls in a branch are, and the boosting trees use the gain of a Newton step, computed from each call's slope and curvature.

Example `best-first-split` (Python 3.13.16 · catboost 1.2.10 · lightgbm 4.7.0 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0 · xgboost-cpu 3.5.0), passing in Edition 2027.01.1:

```python
"""Scan every cut of three columns for the first split of a tree, by log loss, and check the answer against scikit-learn.

The calls are the 2008 calls. A cut sends the calls with a value at or below it to the left child; the loss is the mean
log loss of the two children, each predicted at its own subscribed rate. The split with the lowest loss is the one a
decision tree makes first. scikit-learn's depth-one tree on the same calls, with the log loss criterion, must choose
the same column and the same left child.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
import numpy as np
from sklearn.tree import DecisionTreeClassifier

from lib import report
from lib.data import TARGET, load_calls
from lib.trees import best_split

COLUMNS = ["age", "campaign", "euribor3m"]

df = load_calls()
train = df[df["call_month"] < "2009-01"]  # the 2008 calls
y = train[TARGET].to_numpy(dtype=float)
rate = y.mean()
base = float(-(rate * np.log(rate) + (1 - rate) * np.log(1 - rate)))  # mean log loss with no split

report.show("calls", report.count(len(train)))
report.show("base log loss, no split", report.score(base))

cuts = {}
for col in COLUMNS:
    cut, loss = best_split(train[col].to_numpy(dtype=float), y)
    cuts[col] = (cut, loss)
    report.show(f"best cut of {col}", report.score(cut))
    report.show(f"log loss after the best cut of {col}", report.score(loss))

chosen = min(COLUMNS, key=lambda col: cuts[col][1])  # on a tie, the column listed first
cut, loss = cuts[chosen]
left_by_hand = int(np.sum(train[chosen].to_numpy(dtype=float) <= cut))
report.show("chosen column", chosen)
report.show("chosen cut", report.score(cut))
report.show("log loss after the chosen cut", report.score(loss))
report.show("calls on the left, by hand", report.count(left_by_hand))

tree = DecisionTreeClassifier(criterion="log_loss", max_depth=1, random_state=0)
tree.fit(train[COLUMNS].to_numpy(dtype=float), train[TARGET])
feature = COLUMNS[tree.tree_.feature[0]]
left_by_tree = int(tree.tree_.n_node_samples[tree.tree_.children_left[0]])
threshold = float(tree.tree_.threshold[0])
report.show("scikit-learn first split column", feature)
report.show("scikit-learn threshold (midpoint of the two values around it)", report.score(threshold))
report.show("calls on the left, scikit-learn", report.count(left_by_tree))
report.show("same column and same left calls", "yes" if feature == chosen and left_by_tree == left_by_hand else "no")
```

Output:

```text
calls: 27,690
base log loss, no split: 0.194
best cut of age: 35.000
log loss after the best cut of age: 0.193
best cut of campaign: 17.000
log loss after the best cut of campaign: 0.193
best cut of euribor3m: 4.866
log loss after the best cut of euribor3m: 0.193
chosen column: euribor3m
chosen cut: 4.866
log loss after the chosen cut: 0.193
calls on the left, by hand: 12,727
scikit-learn first split column: euribor3m
scikit-learn threshold (midpoint of the two values around it): 4.889
calls on the left, scikit-learn: 12,727
same column and same left calls: yes
```

The search tries every cut of `age`, `campaign` and `euribor3m` over the 2008 calls and keeps the best cut in each column. At three decimal places the three best cuts tie, bringing the log loss from 0.194 to 0.193. The tie is broken on the unrounded losses, which picks `euribor3m`, at the cut 4.866.

Scikit-learn's tree, asked for the same log loss criterion and one question, finds the same column. Its threshold is 4.889, halfway between the two values on either side of the cut, where the hand search reports the value on the left. Both send the same calls left, 12,727 of them, so the two searches agree on the split. That agreement is printed as a check, and it holds.

The gain from one split is small: here it moves the loss only in the third decimal place. A single split is a weak question on its own. A tree is many such questions asked one after another, each on the calls that the one before it left over, and the next section grows one.

## Grow a tree and watch it overfit {#grow-a-tree-and-overfit}

A deeper tree has more questions, and each question has more room to fit the noise in its training calls. **Overfitting** is when a model fits its training data so closely, noise included, that it does worse on new data. The usual sign is a score that keeps improving on the training data while it gets worse on data held back. The depth of a tree, meaning how many questions can be asked one after another, is the setting that controls this most directly, and the question is where a team should stop.

Trees of depth 1 to 8, grown with scikit-learn's decision tree, are each scored twice: on the calls it was trained on, and on the forward folds. The training score is the ROC AUC of each fit on its own training calls, averaged over the four forward folds. The forward score is the within-month ROC AUC on the 9,249 forward calls. The training score is averaged over the four folds' training calls, so it sits above the forward score even where nothing is overfitted, and the gap between the two curves is not all overfitting. What shows overfitting is the forward curve's fall as the training curve keeps rising.

Example `depth-against-score` (Python 3.13.16 · catboost 1.2.10 · lightgbm 4.7.0 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0 · xgboost-cpu 3.5.0), passing in Edition 2027.01.1:

```python
"""Grow trees of depth 1 to 8 and score each on its training folds and on the forward folds, to see where a tree overfits.

Each depth is fitted on the training calls of each forward fold, and the training score is the ROC AUC of that fit on
its own training calls, averaged over the four folds. The forward score is the within-month ROC AUC of the pooled
forward predictions. The figure plots both against depth.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
import numpy as np

from lib import report
from lib.data import TARGET, development_mask, load_calls
from lib.figures import ACCENT, MUTED, new_figure, save
from lib.metrics import roc_auc_by_hand
from lib.splits import forward_predictions
from lib.trees import make_tree, tree_columns, within_score_line

DEPTHS = list(range(1, 9))

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
X = tree_columns(dev)
y = dev[TARGET].to_numpy()
months = dev["call_month"].to_numpy()


def fitted_on_fold(depth, training_scores):
    """Return the fit_predict of one depth: it records the training ROC AUC of each fold in `training_scores`."""
    def fit_predict(X_train, y_train, X_valid):
        model = make_tree(depth).fit(X_train, y_train)
        training_scores.append(roc_auc_by_hand(y_train, model.predict_proba(X_train)[:, 1]))
        return model.predict_proba(X_valid)[:, 1]
    return fit_predict


train_curve = []
forward_curve = []
for depth in DEPTHS:
    training_scores = []
    pooled = forward_predictions(fitted_on_fold(depth, training_scores), X, y, months)
    train_value = float(np.mean(training_scores))
    report.show(f"depth {depth}, mean ROC AUC on the training calls of the four forward folds", report.score(train_value))
    forward_value = within_score_line(f"depth {depth}, within-month ROC AUC on the forward folds", y, months, pooled,
                                     roc_auc_by_hand)
    train_curve.append(train_value)
    forward_curve.append(forward_value)

fig, ax = new_figure()
ax.plot(DEPTHS, train_curve, color=MUTED, label="training calls")
ax.plot(DEPTHS, forward_curve, color=ACCENT, label="forward folds, within month")
ax.set_xlabel("depth of the tree (splits from the root)")
ax.set_ylabel("ROC AUC")
ax.set_xticks(DEPTHS)
ax.legend(frameon=False)
save(fig, "depth-scores")
```

Output:

```text
depth 1, mean ROC AUC on the training calls of the four forward folds: 0.575
depth 1, within-month ROC AUC on the forward folds: 0.500 (95% interval 0.500 to 0.500; 9,249 calls)
depth 2, mean ROC AUC on the training calls of the four forward folds: 0.604
depth 2, within-month ROC AUC on the forward folds: 0.525 (95% interval 0.520 to 0.530; 9,249 calls)
depth 3, mean ROC AUC on the training calls of the four forward folds: 0.622
depth 3, within-month ROC AUC on the forward folds: 0.524 (95% interval 0.515 to 0.533; 9,249 calls)
depth 4, mean ROC AUC on the training calls of the four forward folds: 0.635
depth 4, within-month ROC AUC on the forward folds: 0.522 (95% interval 0.506 to 0.536; 9,249 calls)
depth 5, mean ROC AUC on the training calls of the four forward folds: 0.648
depth 5, within-month ROC AUC on the forward folds: 0.524 (95% interval 0.508 to 0.540; 9,249 calls)
depth 6, mean ROC AUC on the training calls of the four forward folds: 0.663
depth 6, within-month ROC AUC on the forward folds: 0.510 (95% interval 0.494 to 0.526; 9,249 calls)
depth 7, mean ROC AUC on the training calls of the four forward folds: 0.680
depth 7, within-month ROC AUC on the forward folds: 0.515 (95% interval 0.500 to 0.531; 9,249 calls)
depth 8, mean ROC AUC on the training calls of the four forward folds: 0.695
depth 8, within-month ROC AUC on the forward folds: 0.494 (95% interval 0.477 to 0.512; 9,249 calls)
figure: figures/depth-scores.svg
```

The training score rises at every depth. It is 0.575 at depth 1 and 0.695 at depth 8. The forward score does not follow it. At depth 2 it is 0.525 (95% interval 0.520 to 0.530; 9,249 calls), the highest on the curve, and at depth 8 it is 0.494 (95% interval 0.477 to 0.512; 9,249 calls). The intervals of depths 2 to 7 overlap, so on these calls the forward curve is flat over that range rather than peaked, and no depth is chosen from it here.

Figure 6.1 draws the two curves against depth. The training curve climbs steadily. The forward curve rises a little, levels off and falls, and that fall is the overfitting the definition describes.

*Figure 6.1. Mean ROC AUC on the training calls and within-month ROC AUC on the forward folds, for trees of depth 1 to 8.*

![Two curves against tree depth from 1 to 8: the training score climbs steadily, and the forward score peaks early and then falls.](https://rollingedition.ai/books/machine-learning-with-tabular-data/2027.01.1/figures/depth-scores.svg)

The depth-one tree scores 0.500 (95% interval 0.500 to 0.500; 9,249 calls) on the forward folds, which is chance, with an interval of no width. Our reading, which this example does not test, is that the single cut sends every call of a validation month to the same side, so every call in that month gets the same score, and a ranking inside a month cannot separate calls that share a score. [Chapter 3](#why-months-leak) showed that the economic columns mark each month, so a cut on them tends to fall between months rather than inside one. A deeper tree can split the calls within a month, and that is what the forward curve measures.

The deepest tree fits the training calls best and scores worst on the forward folds. Each boosting model of the rest of the chapter is a sequence of small trees, each fitted to what the earlier ones missed. Each tree is capped at a number of leaves, not at a depth, and a tree grown leaf by leaf can reach deeper than the depth-8 tree above.

## Forests and native categories {#forests-and-native-categories}

One tree is unstable. A small change in the training calls can move its first question, and everything after that question moves with it. A **random forest** is a model that averages the predictions of many decision trees, each grown on a random sample of the rows, with a random subset of the columns tried at each split. The trees make different errors, and averaging cancels much of them. Here each tree's sample is a bootstrap sample, drawn from the training calls with replacement.

A tree or a forest can read a categorical column in two ways. The route this book takes is to give each level an integer code. The other is to pass the category itself, and scikit-learn 1.10.0 allows that for trees and forests from version 1.10 ([scikit-learn release notes](https://scikit-learn.org/1.10/whats_new/v1.10.html)). The book's forest reads ordinal codes, the encoding [chapter 5](#encodings-for-each-model) found better for the boosting model too. The forest has 100 trees, each leaf holds at least 20 calls, each split tries a random subset of about the square root of the columns, and it runs on one job with a fixed seed, so two runs give the same numbers.

Example `forest-on-ordinal-codes` (Python 3.13.16 · catboost 1.2.10 · lightgbm 4.7.0 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0 · xgboost-cpu 3.5.0), passing in Edition 2027.01.1:

```python
"""Fit a random forest on the forward folds with the categories as ordinal codes, and read it against the logistic regression.

The forest has 100 trees, leaves of 20 calls, `sqrt` features and one job, fixed so that its output repeats. It reads
each categorical column as a number (the code of its level), the encoding chapter 5 found better for boosting. Every
score is the within-month ROC AUC on the forward folds, with its interval; the paired difference is the final logistic
regression minus the forest, each fitted on the same training folds.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)

from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.linear import forward_scores, make_final_logistic
from lib.metrics import roc_auc_by_hand
from lib.trees import make_forest, tree_columns, within_difference_line, within_score_line

HONEST = list(NUMERIC) + list(CATEGORICAL)
df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()

forest = forward_scores(make_forest, tree_columns(dev), y, months)
logistic = forward_scores(make_final_logistic, dev[HONEST], y, months)

within_score_line("random forest, within-month ROC AUC on the forward folds", y, months, forest, roc_auc_by_hand)
within_score_line("final logistic regression, within-month ROC AUC on the forward folds", y, months, logistic,
                  roc_auc_by_hand)
within_difference_line("difference, logistic regression minus forest", y, months, logistic, forest, roc_auc_by_hand)
```

Output:

```text
random forest, within-month ROC AUC on the forward folds: 0.562 (95% interval 0.544 to 0.581; 9,249 calls)
final logistic regression, within-month ROC AUC on the forward folds: 0.636 (95% interval 0.618 to 0.652; 9,249 calls)
difference, logistic regression minus forest: 0.074 (95% interval 0.058 to 0.090; 9,249 calls)
verdict: established: the paired interval excludes 0
```

The forest scores 0.562 (95% interval 0.544 to 0.581; 9,249 calls) on the forward folds. The logistic regression of chapter 5, fitted inside the same example on the same training folds, scores 0.636 (95% interval 0.618 to 0.652; 9,249 calls). Its interval here uses 1,000 resamples; the comparison table in the library section uses 2,000, and its reference row reads 0.636 (95% interval 0.618 to 0.653; 9,249 calls). The [paired difference](#compare-on-the-same-calls), logistic regression minus forest, is 0.074 (95% interval 0.058 to 0.090; 9,249 calls). The paired interval excludes 0, so on these calls the logistic regression is ahead, and the gap is established.

The forest's settings are the book's defaults, and the example does not search them. The forest is compared here only as it stands.

## Boosting from scratch {#boosting-from-scratch}

**Gradient boosting** builds a model from many small decision trees, added one after another so that each corrects what the ones before it got wrong. What is wrong is read from the gradient of the loss, the slope that shows which way each prediction should move. Here the model starts from one flat prediction, the subscribed share of the training calls, and the trees correct it. The gradient is the slope of the loss for each call: how much the loss would rise if the call's score rose a little. Each new tree is fitted to the gradient's negative, so each step goes the way that lowers the loss most.

Two settings govern each step. The **learning rate** is the number that sets how far each step of training moves a model. In gradient boosting, it scales what each new tree adds, so a small rate needs more trees to reach the same fit. The trees themselves read the numbers in bins. **Histogram binning**, in training decision trees, is a way to save time: it groups each column's values into a limited number of ranges, often no more than 255. The trees then look for cuts only between ranges, not between every two neighbouring values. The ranges are the bins, and the scikit-learn model defaults to 255 of them, as its [documentation for the model](https://scikit-learn.org/1.10/modules/generated/sklearn.ensemble.HistGradientBoostingClassifier.html) says. The same name is also used for a method of calibrating probabilities, which [Guo and colleagues (2017)](https://arxiv.org/abs/1706.04599) describe and this book does not use.

The step itself is short. Each leaf holds some calls, and its value, the number the tree adds to their scores, is the sum of their slopes divided by the sum of their curvatures, with a small penalty added to the divisor when one is set. For log loss the curvature of a call is its predicted probability times one minus that probability, so the whole step is a sum and a division of numbers the model already has. Fifty rounds run this way, with the learning rate at 0.1, at most 8 leaves and at least 20 calls in a leaf, and no penalty. The same settings go through scikit-learn's histogram model, and the two are compared.

Example `boosting-by-hand` (Python 3.13.16 · catboost 1.2.10 · lightgbm 4.7.0 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0 · xgboost-cpu 3.5.0), passing in Edition 2027.01.1:

```python
"""Boost 50 rounds of trees by hand and check them against HistGradientBoostingClassifier on the same calls and settings.

The calls are the first 2,000 development calls in file order. The columns are the numeric columns with fewer than
255 distinct values in that sample: with fewer values than the 255 bins, the library's bin edges are the midpoints of
neighbouring values, and the hand version cuts at the same places. Both models use 50 rounds, a learning rate of 0.1,
8 leaves and at least 20 calls per leaf, with no L2 penalty.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
import numpy as np

from lib import report
from lib.data import NUMERIC, TARGET, development_mask, load_calls
from lib.metrics import log_loss_by_hand
from lib.models import make_hgb
from lib.trees import boost_by_hand, boost_predict

ROUNDS = 50
LEARNING_RATE = 0.1
LEAVES = 8
MIN_ROWS = 20

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
sample = dev.iloc[:2000].reset_index(drop=True)
columns = [col for col in NUMERIC if sample[col].nunique() < 255]
X = sample[columns].to_numpy(dtype=float)
y = sample[TARGET].to_numpy(dtype=float)

report.show("calls", report.count(len(sample)))
report.show("numeric columns with fewer than 255 distinct values", ", ".join(columns))

model = boost_by_hand(X, y, ROUNDS, LEARNING_RATE, LEAVES, MIN_ROWS)
p_hand = boost_predict(model, X, ROUNDS)

library = make_hgb(max_iter=ROUNDS, learning_rate=LEARNING_RATE, max_leaf_nodes=LEAVES, min_samples_leaf=MIN_ROWS,
                   l2_regularization=0.0, max_bins=255)
library.fit(sample[columns], sample[TARGET])
p_library = library.predict_proba(sample[columns])[:, 1]

report.show("log loss at round 50, by hand", report.score(log_loss_by_hand(y, p_hand)))
report.show("log loss at round 50, HistGradientBoostingClassifier", report.score(log_loss_by_hand(y, p_library)))
report.show("largest difference between the two probabilities", report.score(np.max(np.abs(p_hand - p_library))))
report.show("calls whose probabilities differ at 3 dp",
            report.count(int(np.sum(np.round(p_hand, 3) != np.round(p_library, 3)))))
```

Output:

```text
calls: 2,000
numeric columns with fewer than 255 distinct values: age, campaign, pdays, previous, emp_var_rate, cons_price_idx, cons_conf_idx, euribor3m, nr_employed
log loss at round 50, by hand: 0.084
log loss at round 50, HistGradientBoostingClassifier: 0.084
largest difference between the two probabilities: 0.000
calls whose probabilities differ at 3 dp: 0
```

The hand version uses only the numeric columns that have fewer than 255 distinct values in the first 2,000 development calls, which are nine. With fewer values than bins, the library's bin edges fall halfway between neighbouring values, and the hand version cuts at the same places, so the two see the same columns in the same bins. At round 50 both give a log loss of 0.084 on the 2,000 calls. The largest difference between their probabilities is 0.000, and 0 calls differ at three decimal places.

The match is what chapter 1 asked the reader to take on trust. It holds for these nine numeric columns on these calls. It says nothing about the categories, which the hand version does not read, and that is the question of the next sections.

## Stop boosting on a forward fold {#stop-boosting-on-a-forward-fold}

Boosting can run more rounds than it needs, and after a point each extra tree fits noise. **Early stopping** is a way to limit overfitting in a model trained in rounds: after each round, score it on data kept out of training, stop once the score no longer improves, and keep the model from the best round. In boosting each round adds a tree, and the data kept out of training is the stopping set. The round is chosen on it, so the stopping set must not be the calls the score is measured on.

The scikit-learn model turns early stopping on by default when the training set has more than 10,000 rows, and then holds out a random tenth of the rows to set the round. A random tenth mixes the months: some of the stopping rows come from the months the model also trains on, which is the pattern chapter 3 showed to be unsafe. For that reason `make_hgb()` in this book turns early stopping off, and the boosting models of the chapter run a fixed number of rounds. What early stopping does with a single later month as its stopping set is worth seeing before it stays off.

Example `early-stopping-rounds` (Python 3.13.16 · catboost 1.2.10 · lightgbm 4.7.0 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0 · xgboost-cpu 3.5.0), passing in Edition 2027.01.1:

```python
"""Stop LightGBM on a forward month and compare the round it stops at with round 500, scored on the later forward months.

The model is trained on the 2008 calls. Its stopping set is the March 2009 calls: training stops once the log loss on
that set has not improved for 20 rounds, at most 500 rounds, and the model keeps the best round. The scores are the
within-month ROC AUC on April to June 2009, which the model has not seen. A second model runs the full 500 rounds
without stopping, so its round 500 can be scored; the early-stopped model keeps only the rounds it trained.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and LightGBM)
import lightgbm as lgb

from lib import report
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.intervals import within_month_interval, within_month_paired
from lib.metrics import roc_auc_by_hand, within_month
from lib.trees import RESAMPLES, make_lightgbm

HONEST = list(NUMERIC) + list(CATEGORICAL)
ROUNDS = 500

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
train = dev[dev["call_month"] < "2009-01"]
stop = dev[dev["call_month"] == "2009-03"]
test = dev[dev["call_month"].isin(["2009-04", "2009-05", "2009-06"])]
y_test = test[TARGET].to_numpy()
month_test = test["call_month"].to_numpy()

stopped = make_lightgbm(n_estimators=ROUNDS)
stopped.fit(train[HONEST], train[TARGET], eval_X=stop[HONEST], eval_y=stop[TARGET],
            callbacks=[lgb.early_stopping(20, verbose=False)])
best = int(stopped.best_iteration_)

full = make_lightgbm(n_estimators=ROUNDS)
full.fit(train[HONEST], train[TARGET])

report.show("calls trained on", report.count(len(train)))
report.show("calls in the stopping set (March 2009)", report.count(len(stop)))
report.show("best round, stopped at 20 rounds without improvement", report.count(best))

score_best = stopped.predict_proba(test[HONEST], num_iteration=best)[:, 1]
score_full = full.predict_proba(test[HONEST], num_iteration=ROUNDS)[:, 1]


def print_within(label, score):
    """Print the within-month ROC AUC of `score` on the test calls, with its interval."""
    value = within_month(y_test, score, month_test, roc_auc_by_hand)
    low, high = within_month_interval(y_test, score, month_test, roc_auc_by_hand, n=RESAMPLES)
    report.show(label, f"{report.score(value)} (95% interval {report.score(low)} to {report.score(high)}; "
                       f"{report.count(len(y_test))} calls)")


print_within(f"within-month ROC AUC on April to June 2009, round {best}", score_best)
print_within(f"within-month ROC AUC on April to June 2009, round {ROUNDS}", score_full)
difference, low, high = within_month_paired(y_test, score_best, score_full, month_test, roc_auc_by_hand, n=RESAMPLES)
report.show(f"difference, round {best} minus round {ROUNDS}",
            f"{report.score(difference)} (95% interval {report.score(low)} to {report.score(high)}; "
            f"{report.count(len(y_test))} calls)")
```

Output:

```text
calls trained on: 27,690
calls in the stopping set (March 2009): 282
best round, stopped at 20 rounds without improvement: 78
within-month ROC AUC on April to June 2009, round 78: 0.575 (95% interval 0.556 to 0.592; 8,967 calls)
within-month ROC AUC on April to June 2009, round 500: 0.548 (95% interval 0.531 to 0.566; 8,967 calls)
difference, round 78 minus round 500: 0.027 (95% interval 0.013 to 0.041; 8,967 calls)
```

LightGBM 4.7.0 is trained on the 2008 calls, 27,690 of them. Its stopping set is the March 2009 calls, 282 calls, and training stops once the log loss on that set has not improved for 20 rounds, at most 500 rounds in all. The best round is 78. A second model runs all 500 rounds, so that round 500 can be scored. Both models are scored on April to June 2009, which neither was trained on.

On those months, the model stopped at the best round scores 0.575 (95% interval 0.556 to 0.592; 8,967 calls), and the model run to round 500 scores 0.548 (95% interval 0.531 to 0.566; 8,967 calls). The early-stopped model, round 78 minus round 500, is ahead by 0.027 (95% interval 0.013 to 0.041; 8,967 calls), an established gap. The interval covers only the April to June calls, because March is the stopping set. Both models are trained on the 2008 calls only, so their scores are not set beside the comparison's scores.

One month of calls is a thin basis for choosing a round, so this chapter does not tune it; the stopping round also says what happened on these months, not what a team should choose for its next one. The fixed 100 rounds of the next sections are a different setting, and the comparison in those sections runs every library at it.

## Four libraries on the same folds {#four-libraries-same-folds}

"Boosting" names a family, and the libraries that implement it grow their trees differently. Scikit-learn's histogram model and LightGBM both grow leaf by leaf, always splitting the leaf whose split reduces the loss most, up to a cap on leaves, and LightGBM's documentation notes that this can overfit when the data are small ([LightGBM features](https://lightgbm.readthedocs.io/en/v4.7.0/Features.html)). XGBoost grows the same way when it is set to `lossguide`, as the book sets it; by default it grows by depth, and it reads a categorical column by testing each level alone against the rest, unless `max_cat_to_onehot` is set so that it partitions the levels into two sets ([XGBoost categorical data](https://xgboost.readthedocs.io/en/stable/tutorials/categorical.html)). Each library therefore reads the same categories its own way. Matching settings are the first step toward a fair comparison, but they do not make the models the same.

Every library gets the same columns, 100 rounds at a learning rate of 0.1, and at most 31 leaves. Beyond those, each library keeps settings of its own. Scikit-learn's model and LightGBM add no penalty and need at least 20 calls in a leaf. XGBoost keeps its default penalty of 1 on the size of its leaf values, and it has no minimum count of calls in a leaf: its leaf minimum is a sum of curvatures, each call adding its probability times one minus that probability, and it sorts each column into 256 bins rather than 255. Each library reads the `category` columns as categories, so the comparison uses native categories. The three libraries are scored on the four forward folds, each a month scored by a model trained on the months before it, and the scores are within month, with intervals.

Example `libraries-on-forward-folds` (Python 3.13.16 · catboost 1.2.10 · lightgbm 4.7.0 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0 · xgboost-cpu 3.5.0), passing in Edition 2027.01.1:

```python
"""Fit three boosting libraries on the same forward folds, with the same columns, rounds, learning rate and leaves, and
compare them.

The libraries are scikit-learn's HistGradientBoostingClassifier, LightGBM and XGBoost. Each reads the `category`
columns as categories, so the same columns are used and each library handles them its own way. Every library gets 100
rounds at a learning rate of 0.1 and at most 31 leaves. Beyond those, each keeps settings of its own: scikit-learn's
model and LightGBM add no penalty and need at least 20 calls per leaf; XGBoost keeps its default penalty of 1, sets its
leaf minimum as a sum of curvatures rather than a count of calls, and reads each column in 256 bins rather than 255.
Every score is the within-month forward score: ROC AUC and average precision, with intervals; the paired differences
are read the same way, on `settings.BOOTSTRAP` resamples. The one-column rule of chapter 2 (the training subscribed rate
of each `poutcome` level) is scored on the same folds, with no fit.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)
import numpy as np

from lib import report
from lib.baselines import one_column_rule
from lib.data import CATEGORICAL, NUMERIC, TARGET, development_mask, load_calls
from lib.metrics import average_precision_by_hand, roc_auc_by_hand
from lib.splits import forward_predictions
from lib.trees import LIBRARIES, library_scores, month_roc_lines, within_difference_lines, within_score_line

N = settings.BOOTSTRAP
HONEST = list(NUMERIC) + list(CATEGORICAL)

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()
scores = library_scores(dev, y, months)


def rule_fit_predict(X_train, y_train, X_valid):
    """Score each validation call by the training subscribed rate of its `poutcome` level."""
    return one_column_rule(X_train.assign(**{TARGET: y_train}), X_valid, "poutcome")


rule = forward_predictions(rule_fit_predict, dev[HONEST], y, months)

report.show("bootstrap resamples per interval", report.count(N))
for name in LIBRARIES:
    within_score_line(f"{name}, within-month ROC AUC on the forward folds", y, months, scores[name], roc_auc_by_hand,
                      n=N)
    within_score_line(f"{name}, within-month average precision on the forward folds", y, months, scores[name],
                      average_precision_by_hand, n=N)
    month_roc_lines(name, y, months, scores[name])
within_score_line("one-column rule (poutcome), within-month ROC AUC on the forward folds", y, months, rule,
                  roc_auc_by_hand, n=N)
month_roc_lines("one-column rule (poutcome)", y, months, rule)

HGB, LGBM, XGB = LIBRARIES
within_difference_lines(y, months, {**scores, "rule": rule}, [
    (f"difference, {HGB} minus {LGBM}", HGB, LGBM),
    (f"difference, {HGB} minus {XGB}", HGB, XGB),
    (f"difference, {LGBM} minus {XGB}", LGBM, XGB),
    (f"difference, {HGB} minus the one-column rule", HGB, "rule"),
], roc_auc_by_hand, n=N)

rounded = [np.round(scores[name], 3) for name in LIBRARIES]
agree = int(np.sum((rounded[0] == rounded[1]) & (rounded[1] == rounded[2])))
report.show("calls whose three library probabilities agree at 3 dp", report.count(agree))
```

Output:

```text
bootstrap resamples per interval: 2,000
HistGradientBoostingClassifier, within-month ROC AUC on the forward folds: 0.546 (95% interval 0.528 to 0.563; 9,249 calls)
HistGradientBoostingClassifier, within-month average precision on the forward folds: 0.167 (95% interval 0.158 to 0.181; 9,249 calls)
HistGradientBoostingClassifier, ROC AUC on 2009-03 alone: 0.542
HistGradientBoostingClassifier, ROC AUC on 2009-04 alone: 0.566
HistGradientBoostingClassifier, ROC AUC on 2009-05 alone: 0.534
HistGradientBoostingClassifier, ROC AUC on 2009-06 alone: 0.573
LightGBM, within-month ROC AUC on the forward folds: 0.571 (95% interval 0.552 to 0.588; 9,249 calls)
LightGBM, within-month average precision on the forward folds: 0.180 (95% interval 0.169 to 0.195; 9,249 calls)
LightGBM, ROC AUC on 2009-03 alone: 0.560
LightGBM, ROC AUC on 2009-04 alone: 0.588
LightGBM, ROC AUC on 2009-05 alone: 0.562
LightGBM, ROC AUC on 2009-06 alone: 0.586
XGBoost, within-month ROC AUC on the forward folds: 0.545 (95% interval 0.526 to 0.562; 9,249 calls)
XGBoost, within-month average precision on the forward folds: 0.172 (95% interval 0.162 to 0.187; 9,249 calls)
XGBoost, ROC AUC on 2009-03 alone: 0.568
XGBoost, ROC AUC on 2009-04 alone: 0.528
XGBoost, ROC AUC on 2009-05 alone: 0.546
XGBoost, ROC AUC on 2009-06 alone: 0.581
one-column rule (poutcome), within-month ROC AUC on the forward folds: 0.529 (95% interval 0.513 to 0.544; 9,249 calls)
one-column rule (poutcome), ROC AUC on 2009-03 alone: 0.515
one-column rule (poutcome), ROC AUC on 2009-04 alone: 0.590
one-column rule (poutcome), ROC AUC on 2009-05 alone: 0.503
one-column rule (poutcome), ROC AUC on 2009-06 alone: 0.534
difference, HistGradientBoostingClassifier minus LightGBM: -0.025 (95% interval -0.042 to -0.008; 9,249 calls)
verdict: established: the paired interval excludes 0
difference, HistGradientBoostingClassifier minus XGBoost: 0.001 (95% interval -0.020 to 0.021; 9,249 calls)
verdict: no difference that this data can show: the paired interval includes 0
difference, LightGBM minus XGBoost: 0.026 (95% interval 0.006 to 0.045; 9,249 calls)
verdict: established: the paired interval excludes 0
difference, HistGradientBoostingClassifier minus the one-column rule: 0.017 (95% interval -0.008 to 0.040; 9,249 calls)
verdict: no difference that this data can show: the paired interval includes 0
calls whose three library probabilities agree at 3 dp: 0
```

The table gives the three scores. Average precision, which [chapter 2](#precision-log-loss-brier) defined, is printed as a second ranking measure.

| Library, native categories | Within-month ROC AUC | Within-month average precision |
| --- | --- | --- |
| HistGradientBoostingClassifier | 0.546 (95% interval 0.528 to 0.563; 9,249 calls) | 0.167 (95% interval 0.158 to 0.181; 9,249 calls) |
| LightGBM | 0.571 (95% interval 0.552 to 0.588; 9,249 calls) | 0.180 (95% interval 0.169 to 0.195; 9,249 calls) |
| XGBoost | 0.545 (95% interval 0.526 to 0.562; 9,249 calls) | 0.172 (95% interval 0.162 to 0.187; 9,249 calls) |

The libraries are compared by their [paired differences](#compare-on-the-same-calls). LightGBM is ahead of each of the other two, and both gaps are established. Scikit-learn's model minus LightGBM is -0.025 (95% interval -0.042 to -0.008; 9,249 calls), and LightGBM minus XGBoost is 0.026 (95% interval 0.006 to 0.045; 9,249 calls); each paired interval excludes 0. Scikit-learn's model and XGBoost are not told apart: their difference, 0.001 (95% interval -0.020 to 0.021; 9,249 calls), has an interval that includes 0, so the verdict for that pair is no difference that this data can show.

The three libraries also agree on almost nothing. 0 of the 9,249 forward calls get the same probability to three decimal places from all three libraries. Their forward scores are close, but their probabilities are not the same numbers, and the settings they share do not make them one model.

[Chapter 2](#start-from-baselines) set one simple rule beside the boosting model: the rule uses only `poutcome`, the outcome of the previous campaign, and gives each level the subscribed share of the training calls with that level. The rule is counted, not fitted. On the forward folds it scores 0.529 (95% interval 0.513 to 0.544; 9,249 calls), and the scikit-learn model minus the rule is 0.017 (95% interval -0.008 to 0.040; 9,249 calls), no difference that this data can show: on these folds the boosting model is not told apart from a rule that reads one column. Chapter 2 made that comparison on a single split. Here it is made on the four forward folds.

The trees still lack their own encodings and sizes, so the next table adds the rows that give them a fair hearing. The scikit-learn model is scored on ordinal codes, the encoding chapter 5 found better for it. It is also scored at one declared smaller setting: 8 leaves, a learning rate of 0.05, 200 rounds and at least 100 calls in a leaf. That setting is declared, not searched. Taking a smaller setting limits how much the choice flatters the trees, but the choice was still made after the scores were seen. The reference row is the logistic regression of chapter 5, scored on the same folds. The table reads every row against that reference.

Example `tree-rows-against-logistic` (Python 3.13.16 · catboost 1.2.10 · lightgbm 4.7.0 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0 · xgboost-cpu 3.5.0), passing in Edition 2027.01.1:

```python
"""Read every tree row of the library comparison against the final logistic regression, on the same forward folds.

The rows are the three libraries with the categories as native categories, and HistGradientBoostingClassifier on the
categories as ordinal codes, with its default settings and with one declared smaller setting: smaller trees, more
rounds, larger leaves. The smaller setting is named here as declared, not searched; chapter 7 searches. The reference
row is chapter 5's final logistic regression. A second logistic regression, at the library's default penalty of 1.0,
is printed beside it; that penalty was not chosen on these calls. The native-category rows are printed with their
intervals by `libraries-on-forward-folds`, so here they are only read against the logistic regression. Every tree row is
read by the within-month paired difference, logistic minus tree, on `settings.BOOTSTRAP` resamples.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and scikit-learn)

from lib import report
from lib.data import TARGET, development_mask, load_calls
from lib.metrics import average_precision_by_hand, roc_auc_by_hand
from lib.trees import DEFAULT, NATIVE, REFERENCE, SMALLER, tree_row_scores, within_difference_lines, within_score_line

N = settings.BOOTSTRAP

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
months = dev["call_month"].to_numpy()
y = dev[TARGET].to_numpy()
scores = tree_row_scores(dev, y, months)

report.show("bootstrap resamples per interval", report.count(N))
for name in scores:
    if name not in NATIVE:
        within_score_line(f"{name}, within-month ROC AUC on the forward folds", y, months, scores[name],
                          roc_auc_by_hand, n=N)
        within_score_line(f"{name}, within-month average precision on the forward folds", y, months, scores[name],
                          average_precision_by_hand, n=N)

pairs = [(f"difference, logistic regression minus {name}", REFERENCE, name)
         for name in scores if name not in (REFERENCE, DEFAULT)]
pairs.append((f"difference, logistic regression, alpha 1.0, minus {SMALLER}", DEFAULT, SMALLER))
within_difference_lines(y, months, scores, pairs, roc_auc_by_hand, n=N)
```

Output:

```text
bootstrap resamples per interval: 2,000
logistic regression (reference), within-month ROC AUC on the forward folds: 0.636 (95% interval 0.618 to 0.653; 9,249 calls)
logistic regression (reference), within-month average precision on the forward folds: 0.245 (95% interval 0.228 to 0.268; 9,249 calls)
logistic regression, alpha 1.0 (library default, not chosen on these calls), within-month ROC AUC on the forward folds: 0.599 (95% interval 0.581 to 0.617; 9,249 calls)
logistic regression, alpha 1.0 (library default, not chosen on these calls), within-month average precision on the forward folds: 0.210 (95% interval 0.195 to 0.231; 9,249 calls)
HistGradientBoostingClassifier, ordinal codes, within-month ROC AUC on the forward folds: 0.565 (95% interval 0.547 to 0.582; 9,249 calls)
HistGradientBoostingClassifier, ordinal codes, within-month average precision on the forward folds: 0.191 (95% interval 0.177 to 0.208; 9,249 calls)
HistGradientBoostingClassifier, ordinal codes, smaller trees (declared, not searched), within-month ROC AUC on the forward folds: 0.581 (95% interval 0.563 to 0.598; 9,249 calls)
HistGradientBoostingClassifier, ordinal codes, smaller trees (declared, not searched), within-month average precision on the forward folds: 0.192 (95% interval 0.179 to 0.210; 9,249 calls)
difference, logistic regression minus HistGradientBoostingClassifier, native categories: 0.090 (95% interval 0.070 to 0.110; 9,249 calls)
verdict: established: the paired interval excludes 0
difference, logistic regression minus LightGBM, native categories: 0.065 (95% interval 0.047 to 0.085; 9,249 calls)
verdict: established: the paired interval excludes 0
difference, logistic regression minus XGBoost, native categories: 0.091 (95% interval 0.072 to 0.109; 9,249 calls)
verdict: established: the paired interval excludes 0
difference, logistic regression minus HistGradientBoostingClassifier, ordinal codes: 0.070 (95% interval 0.053 to 0.089; 9,249 calls)
verdict: established: the paired interval excludes 0
difference, logistic regression minus HistGradientBoostingClassifier, ordinal codes, smaller trees (declared, not searched): 0.055 (95% interval 0.041 to 0.070; 9,249 calls)
verdict: established: the paired interval excludes 0
difference, logistic regression, alpha 1.0, minus HistGradientBoostingClassifier, ordinal codes, smaller trees (declared, not searched): 0.018 (95% interval 0.004 to 0.032; 9,249 calls)
verdict: established: the paired interval excludes 0
```

| Row | Within-month ROC AUC | Logistic regression minus the row |
| --- | --- | --- |
| Logistic regression, the reference | 0.636 (95% interval 0.618 to 0.653; 9,249 calls) | |
| Logistic regression, `alpha` 1.0 (library default, not chosen on these calls) | 0.599 (95% interval 0.581 to 0.617; 9,249 calls) | |
| HistGradientBoostingClassifier, ordinal codes, default settings | 0.565 (95% interval 0.547 to 0.582; 9,249 calls) | 0.070 (95% interval 0.053 to 0.089; 9,249 calls) |
| HistGradientBoostingClassifier, ordinal codes, smaller trees (declared, not searched) | 0.581 (95% interval 0.563 to 0.598; 9,249 calls) | 0.055 (95% interval 0.041 to 0.070; 9,249 calls) |
| HistGradientBoostingClassifier, native categories | 0.546 (95% interval 0.528 to 0.563; 9,249 calls) | 0.090 (95% interval 0.070 to 0.110; 9,249 calls) |
| LightGBM, native categories | 0.571 (95% interval 0.552 to 0.588; 9,249 calls) | 0.065 (95% interval 0.047 to 0.085; 9,249 calls) |
| XGBoost, native categories | 0.545 (95% interval 0.526 to 0.562; 9,249 calls) | 0.091 (95% interval 0.072 to 0.109; 9,249 calls) |

On average precision the logistic regression scores 0.245 (95% interval 0.228 to 0.268; 9,249 calls), against 0.191 (95% interval 0.177 to 0.208; 9,249 calls) for the scikit-learn model on ordinal codes and 0.192 (95% interval 0.179 to 0.210; 9,249 calls) for the smaller setting.

Every tree row is behind the reference, and each gap is established. For the default setting on ordinal codes the gap is 0.070 (95% interval 0.053 to 0.089; 9,249 calls), and for the smaller setting it is 0.055 (95% interval 0.041 to 0.070; 9,249 calls). The reference's penalty, though, was chosen in chapter 5 on these same forward calls, which flatters it here. At `alpha` 1.0, a penalty not chosen on these calls, the logistic regression still leads the strongest tree row, the smaller setting, by 0.018 (95% interval 0.004 to 0.032; 9,249 calls). So the lead is real, but the table's gaps are larger than they would be against a penalty set without these calls. The two widest gaps in the table belong to the scikit-learn model and XGBoost, each on native categories.

Read against each other, the libraries are close, and read against the logistic regression they are behind. On these calls, with these columns, these settings and these four months, the linear model ranks next month's calls better than each tree row of the table and the forest, and each lead is established. CatBoost and the single trees of the depth curve were not read against it by a paired difference.

A possibility the examples do not test is that the linear model's smooth weights suit these columns better than a tree's steps do. The table cannot show whether that is so, and the lead is a result about these calls whatever its cause.

Whether tuning changes the verdict is for chapter 7, which searches the boosting settings against the logistic regression, on the months the search left unused or on the later calls. We still recommend learning boosting. It is the model a team meets most often on tables, its ability to bend with a column and read a category as it is can count for more on a table with other columns, and the way to find out is the one this chapter used: the same folds, a paired difference against a simple model, and settings named before they are scored.

## CatBoost and the months it had not seen {#catboost-on-fewer-rounds}

CatBoost 1.2.10 is the fourth library. During training, a call's encoding of a category is computed only from the calls before it in a shuffled order, so the call's own label never enters its code. That is the ordered target statistic, and the CatBoost documentation describes it on its [algorithm stages](https://catboost.ai/docs/en/concepts/algorithm-main-stages_cat-to-numberic) page. The book runs CatBoost at 100 rounds and depth 4, a setting at which two fits give the same numbers, which costs it rounds and leaves against the others. Its trees are symmetric, the same question asked across a whole level, and it keeps its default penalty of 3. It takes its categories as strings, and its encoding of them is its own. The comparison here is a stated cost, not a like-for-like contest.

A validation month can hold what training never saw, and this section shows which. The calendar column `month` is one of the categories. The calendar level of March and of April, `mar` and `apr`, never occurs in the 2008 calls. So the March fold meets a `month` level the model has never seen, and the April fold meets one too, because the March calls that it trains on carry `mar` but not `apr`. From May on, the level is in training.

Example `catboost-forward-folds` (Python 3.13.16 · catboost 1.2.10 · lightgbm 4.7.0 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0 · xgboost-cpu 3.5.0), passing in Edition 2027.01.1:

```python
"""Fit CatBoost on the forward folds with its categories as strings, and show where its scores come from.

The model is CatBoost with symmetric trees of depth 4, for 100 rounds, the categories given as strings. Each validation
month is one fold, so each fold's ROC AUC is that month's own score. The within-month score is the book's forward score,
with its interval. The pooled ROC AUC is printed too, labelled as pooled: it mixes the months' levels with their ranking.
The calendar column `month` is one of the categories, and for each validation month the calls whose `month` value never
occurs in that fold's training calls are counted.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and CatBoost)

from lib import report
from lib.data import CATEGORICAL, TARGET, development_mask, load_calls
from lib.intervals import bootstrap_interval
from lib.linear import forward_rows
from lib.metrics import roc_auc_by_hand
from lib.splits import FORWARD_MONTHS, forward_folds, forward_predictions
from lib.trees import RESAMPLES, make_catboost, strings_for_catboost, within_score_line

df = load_calls()
dev = df[development_mask(df)].reset_index(drop=True)
X = strings_for_catboost(dev)
y = dev[TARGET].to_numpy()
months = dev["call_month"].to_numpy()
cat_features = sorted(CATEGORICAL)


def catboost_fit_predict(X_train, y_train, X_valid):
    """Fit a fresh CatBoost on the training rows, with the categories named, and return the subscription probabilities."""
    model = make_catboost(iterations=100, depth=4)
    model.fit(X_train, y_train, cat_features=cat_features)
    return model.predict_proba(X_valid)[:, 1]


pooled = forward_predictions(catboost_fit_predict, X, y, months)
y_fwd, month_fwd = forward_rows(y, months)

for month in FORWARD_MONTHS:
    rows = month_fwd == month
    report.show(f"CatBoost, ROC AUC on {month} alone", report.score(roc_auc_by_hand(y_fwd[rows], pooled[rows])))

within_score_line("CatBoost, within-month ROC AUC on the forward folds", y, months, pooled, roc_auc_by_hand)

pooled_value = roc_auc_by_hand(y_fwd, pooled)
low, high = bootstrap_interval(y_fwd, pooled, roc_auc_by_hand, n=RESAMPLES)
report.show("CatBoost, pooled ROC AUC (pooled, not the forward score)",
            f"{report.score(pooled_value)} (95% interval {report.score(low)} to {report.score(high)}; "
            f"{report.count(len(y_fwd))} calls)")

for train_index, valid_index in forward_folds(months, FORWARD_MONTHS):
    valid_month = months[valid_index[0]]
    seen = set(X["month"].iloc[train_index])
    unseen = int(sum(value not in seen for value in X["month"].iloc[valid_index]))
    report.show(f"calls in {valid_month} whose month never occurs in the training calls",
                f"{report.count(unseen)} of {report.count(len(valid_index))}")
```

Output:

```text
CatBoost, ROC AUC on 2009-03 alone: 0.477
CatBoost, ROC AUC on 2009-04 alone: 0.490
CatBoost, ROC AUC on 2009-05 alone: 0.592
CatBoost, ROC AUC on 2009-06 alone: 0.581
CatBoost, within-month ROC AUC on the forward folds: 0.561 (95% interval 0.542 to 0.577; 9,249 calls)
CatBoost, pooled ROC AUC (pooled, not the forward score): 0.420 (95% interval 0.402 to 0.437; 9,249 calls)
calls in 2009-03 whose month never occurs in the training calls: 282 of 282
calls in 2009-04 whose month never occurs in the training calls: 2,458 of 2,458
calls in 2009-05 whose month never occurs in the training calls: 0 of 5,794
calls in 2009-06 whose month never occurs in the training calls: 0 of 715
```

Pooled over the four folds, CatBoost's ROC AUC is 0.420 (95% interval 0.402 to 0.437; 9,249 calls). That number is labelled pooled, because it is not the forward score. Within month, the score is 0.561 (95% interval 0.542 to 0.577; 9,249 calls). The pooled number is low because the pooled ROC AUC ranks calls from different months against one another, and chapter 3 showed that this mixes each month's level with the ranking inside it. Within month, CatBoost's score lies among those of the three libraries of [the comparison](#four-libraries-same-folds) (no paired difference is printed), and the low pooled score does not appear.

The fold scores, each one a single month and so already within month, are set beside the other libraries' on the same folds.

| Library | March 2009 | April 2009 | May 2009 | June 2009 |
| --- | --- | --- | --- | --- |
| CatBoost | 0.477 | 0.490 | 0.592 | 0.581 |
| HistGradientBoostingClassifier | 0.542 | 0.566 | 0.534 | 0.573 |
| LightGBM | 0.560 | 0.588 | 0.562 | 0.586 |
| XGBoost | 0.568 | 0.528 | 0.546 | 0.581 |

In March and April, the folds whose `month` level was never in training, CatBoost's score is the lowest of the four libraries. In May it is ahead of the other three, and in June it trails LightGBM by under 0.01 and matches XGBoost at three decimal places. Each fold's calls whose `month` level never occurs in that fold's training calls are counted: 282 of 282 in March, 2,458 of 2,458 in April, and none in May or June.

The table shows a coincidence, not a cause: the months differ from one another, the CatBoost settings differ from the others', and the other three libraries use the same columns and so meet the same unseen levels, although their scores on those folds are higher and their counts are not printed. The unseen levels line up with CatBoost's low folds, and that is all the table shows. The point of the comparison is to show, once and briefly, how a pooled score can differ from the score within month.

## Same output on every run {#same-output-on-every-run}

A boosting result is only worth comparing if a second fit gives the same numbers. Boosting adds sums across many trees, and a library can add them in a different order when the thread count changes. The XGBoost documentation says that its results can differ between runs because of the order of floating-point summation and multi-threading, though the general accuracy usually stays the same ([XGBoost FAQ](https://xgboost.readthedocs.io/en/stable/faq.html)). LightGBM documents a `deterministic` option for the same purpose, which the book sets together with a fixed seed ([LightGBM parameters](https://lightgbm.readthedocs.io/en/v4.7.0/Parameters.html)).

Each of the four libraries is fitted twice on the June 2009 fold, trained on the calls before June, and the two sets of probabilities are compared. The book fixes the thread count at two and the seed in every fit.

Example `threads-and-repeatability` (Python 3.13.16 · catboost 1.2.10 · lightgbm 4.7.0 · numpy 2.6.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0 · xgboost-cpu 3.5.0), passing in Edition 2027.01.1:

```python
"""Fit each library twice on the same fold and check that the two probability arrays are identical.

The fold trains on the calls before June 2009 and predicts June 2009. Each of the four libraries is fitted twice in
this process with the settings the book fixes: two threads, the seed and, for LightGBM, the determinism options. The
check shows what one process can show. It does not show that the same bits come out on another machine or at another
thread count; the book states that separately.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before numpy and the libraries)
import numpy as np

from lib import report
from lib.data import CATEGORICAL, NUMERIC, TARGET, load_calls
from lib.models import make_hgb
from lib.trees import make_catboost, make_lightgbm, make_xgboost, strings_for_catboost

HONEST = list(NUMERIC) + list(CATEGORICAL)

df = load_calls()
train = df[df["call_month"] < "2009-06"]
valid = df[df["call_month"] == "2009-06"]
y_train = train[TARGET].to_numpy()
report.show("training calls", report.count(len(train)))
report.show("validation calls (June 2009)", report.count(len(valid)))


def fit_twice(make_model, X_train, X_valid, **fit_options):
    """Return the two probability arrays of two fresh fits of `make_model` on the same training rows."""
    first = make_model().fit(X_train, y_train, **fit_options).predict_proba(X_valid)[:, 1]
    second = make_model().fit(X_train, y_train, **fit_options).predict_proba(X_valid)[:, 1]
    return first, second


libraries = [
    ("HistGradientBoostingClassifier", make_hgb, HONEST, {}),
    ("LightGBM", make_lightgbm, HONEST, {}),
    ("XGBoost", make_xgboost, HONEST, {}),
    ("CatBoost, 100 rounds, depth 4", lambda: make_catboost(iterations=100, depth=4), None,
     {"cat_features": sorted(CATEGORICAL)}),
]
for name, make_model, columns, options in libraries:
    if columns is None:
        X_train = strings_for_catboost(train)
        X_valid = strings_for_catboost(valid)
    else:
        X_train = train[columns]
        X_valid = valid[columns]
    first, second = fit_twice(make_model, X_train, X_valid, **options)
    report.show(f"{name}, two fits give identical probabilities", "yes" if np.array_equal(first, second) else "no")
```

Output:

```text
training calls: 36,224
validation calls (June 2009): 715
HistGradientBoostingClassifier, two fits give identical probabilities: yes
LightGBM, two fits give identical probabilities: yes
XGBoost, two fits give identical probabilities: yes
CatBoost, 100 rounds, depth 4, two fits give identical probabilities: yes
```

The check covers 36,224 training calls and 715 June calls. Each library gives identical probabilities on its two fits: scikit-learn's histogram model, LightGBM, XGBoost, and CatBoost at 100 rounds and depth 4, as the four lines of the output show. This is what one process can show. A second fit, in the same process, with the same settings and the same thread count, returns the same numbers.

It does not show that the same numbers come out at another thread count or on another machine. The book fixes the thread count when `lib` loads, so this check does not compare thread counts. The book states that limit, and the release machine is checked separately. A team that moves a boosting model to a new machine should run the same check there, and should not take a repeat on one machine as a guarantee for another.

## What goes wrong, and the decisions made {#trees-what-goes-wrong}

A library comparison on one table is tempting to read as a verdict on a family. The result of this chapter is narrower than that. It is a result about these settings, these columns and these months. The trees here are the ones this chapter set up, and the logistic regression is the one that chapter 5 fitted. A team that reads a lead for one of them as a lead for trees in general has made a mistake that none of the examples makes.

The libraries also differ in what their defaults assume. Scikit-learn's model and LightGBM cap the leaves and the calls in a leaf, at 31 and 20 by default; XGBoost grows by depth, 6 levels by default, unless it is set to grow leaf by leaf, and its leaf minimum is a sum of curvatures, not a count of calls. A team that copies one library's settings into another has copied a few numbers, not a model, and the probabilities will differ on almost every call, as the agreement count in [the comparison](#four-libraries-same-folds) shows. The settings of this chapter, and where each library departs from the others, are listed in the section that compares them.

Each library also reads a category its own way, so the same column is not the same encoding. LightGBM and scikit-learn's model sort a column's levels by their gradient statistics at each split, and split a column with few levels one level against the rest; XGBoost tests one level at a time by default, however many the column has, and CatBoost computes ordered target statistics. The scikit-learn forest in this chapter reads ordinal codes, which is a fourth choice. The team should write the encoding down with the model, because two models with the same columns can still disagree about what a category is.

Two pointers for a wider reading. Learning to rank trains a boosting model to order the items of each query, with the same trees and different objectives; LightGBM offers those objectives, and this chapter does not use them. [*A Primer on Search Relevance*](https://rollingedition.com/primer-on-search-relevance/ranking#lambdamart-on-test-queries) covers them. Boosting on series, where the rows are readings over time, has its own backtests and is covered by [*Time Series Forecasting*](https://rollingedition.com/time-series-forecasting/forecast-many-clients-at-once#one-model-for-many-clients). Neither changes the comparison here.

The decisions this chapter made, for the chapters that follow, are these:

- **The forward score is the within-month ROC AUC.** Each comparison reads the paired difference, not two scores side by side, and the trees are read against the logistic regression of chapter 5 on the same folds.
- **The libraries share their columns, their rounds, their learning rate and their number of leaves, not every setting, and their differences are read as paired differences.** The differences are small: LightGBM's lead over each of the other two is established, and those two are not told apart.
- **Early stopping stays off in `make_hgb()`.** It is switched on only in the LightGBM example, to show what a stopping set does.
- **The carry-forward decision is not made here.** This chapter gives the trees a fair hearing against the logistic regression. [The search of chapter 7](#tune-what-goes-wrong) settles which model goes forward, and that choice must be made against the logistic regression on folds that the search does not tune.

What the chapter found is that on these calls the linear model is ahead of each tree row of the table and of the forest, by paired difference, and that giving the trees their own encodings and one smaller setting does not close the gap, even against the logistic regression at a penalty chosen without these calls. CatBoost and the depth-curve trees were not compared that way. A reader should take that as a measurement, with its folds and its months attached, and carry the method forward: the same folds, the paired difference, and a setting named before it is scored.
