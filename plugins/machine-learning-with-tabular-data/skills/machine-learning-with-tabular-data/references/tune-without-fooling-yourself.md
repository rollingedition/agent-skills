---
title: "Machine Learning with Tabular Data"
chapter: "Tune without fooling yourself"
chapter_id: tune-without-fooling-yourself
book: machine-learning-with-tabular-data
edition: 2027.01.1
verified: 2027-01-01
edition_code: QJTE-BQA5
canonical: https://rollingedition.com/machine-learning-with-tabular-data/tune-without-fooling-yourself
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Tune without fooling yourself,” chapter 7 of Machine Learning with Tabular Data, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/machine-learning-with-tabular-data/tune-without-fooling-yourself. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Tune without fooling yourself

By the end of this chapter you can search a model's settings inside a fixed budget, count the fits the search spends, and compare the winning setting with a simpler model on the same calls. You can also report the winner's score honestly, which means scoring it on months that the search never scored and saying, with an interval, how much the search may have inflated it.

Chapter 6 left boosting with settings chosen by hand. It built trees from scratch and then with four libraries, and on the forward folds the [logistic regression from chapter 5](#a-linear-model-you-can-read) ranked calls ahead of every tree row it tried, as [the trees' results](#four-libraries-same-folds) show. The obvious question is whether those settings were the problem. The usual next step is a search: try many settings, keep the one that scores best, and report that score. The team needs a ranked list of calls it can trust, so the questions are whether a search rescues boosting, and whether the score it reports for the winner can be believed.

Tuning lifts boosting on the months that the search scores, and on two months that it never scored, the winner and the default settings score level. The winner's own score is the second problem. The setting was picked for the months that scored it, so that score tends to run high, and this chapter measures by how much, with an interval. This chapter measures both effects on this data and ends with a decision: which model the next three chapters carry forward.

## Settings that matter {#settings-that-matter}

A **hyperparameter** is a setting of a model that is chosen before training, such as the learning rate or the depth of a decision tree, and not learned from the data. Trying different values to find good ones is called tuning. Here the boosting model of [chapter 6](#boosting-from-scratch) has five hyperparameters that the search moves. Each one changes how the trees add up:

- The [learning rate](#boosting-from-scratch) sets how far each new tree moves the prediction. A large rate lets each tree move the prediction further, so fewer trees are needed, and a small rate needs more trees for the same movement.
- The maximum number of leaves caps how many leaves one tree may have, which limits how many splits one tree can make on the columns.
- The minimum number of rows per leaf stops a tree from splitting off a leaf that holds only a few calls. A larger minimum makes the trees smoother and less able to memorise a handful of calls.
- The l2 regularisation is a penalty on the size of the leaves' values, so the model keeps a large value only when many calls support it.
- The maximum number of iterations is the number of trees the model adds, one per round.

The book's `make_hgb()` leaves all five at scikit-learn's defaults and reads the category columns as categories, as in chapter 1. Chapter 1 used them, and [what went wrong there](#rank-calls-what-goes-wrong) names that choice. In this chapter the search moves five of them inside the ranges in the table, and every other setting stays at `make_hgb()`'s value. Early stopping stays off, as [chapter 6 explains](#stop-boosting-on-a-forward-fold).

| Setting | Range the search draws from | Scale |
| --- | --- | --- |
| `learning_rate` | 0.02 to 0.3 | log-uniform |
| `max_leaf_nodes` | 4 to 64 | integer, log scale |
| `min_samples_leaf` | 5 to 200 | integer, log scale |
| `l2_regularization` | 0.001 to 10 | log-uniform |
| `max_iter` | 50 to 200 | integer |

A **search space** is everything that a tuning run may try for a model: which settings it may change, and the range or list of values allowed for each, such as a learning rate between 0.02 and 0.3. The table sets out one such space, with five settings and a range for each. A log scale spreads the draws evenly over orders of magnitude, so a learning rate between 0.02 and 0.03 gets as much room as one between 0.2 and 0.3. This is the space that the [random search](#random-search-same-budget) and the Bayesian search, both in later sections, draw from. The grid in the next section is a different space, and the comparison says so.

A search also needs a budget, which is the number of fits it may spend. This one gives each searcher 30 trials. A trial scores one setting on the two **search folds**, May 2009 and June 2009, each trained only on the development calls from the months before it. Two folds per trial means two fits per trial, so 30 trials cost 60 fits for each searcher. The score for a trial is the mean of the two fold ROC AUCs. Each fold is one month, so each fold's ROC AUC is already a within-month score, and the mean weights the two months equally. June has far fewer calls than May, and the mean gives it the same weight anyway. The setting with the best score after the budget is **the winner**.

## A grid of thirty settings {#grid-of-thirty-settings}

A grid tries a fixed list of settings, one after another. This grid crosses three learning rates (0.03, 0.1 and 0.3), two leaf limits (8 and 31) and five minimum leaf sizes (10, 40, 100, 200 and 400). That makes thirty settings. The iteration count is fixed at 100 and the l2 penalty at 0.0. The grid is a different space from the previous section's: it has fewer values per setting, it fixes two settings, and two of its values, 400 rows per leaf and an l2 penalty of 0.0, lie outside the ranges in the table.

Each setting costs two fits on the search folds, so the grid's thirty settings cost sixty fits. The best score is reported as the search goes, after ten, twenty and thirty settings.

Example `grid-budgets` (Python 3.13.16 · numpy 2.6.0 · optuna 5.1.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Score the thirty settings of the grid in sorted order, and print the best score after 10, 20 and 30 of them.

Each setting is scored on the two search months, so the grid costs two fits a setting and sixty fits in all. The grid
is a smaller space than the random and Bayesian searches, so its best setting is read against theirs.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before the libraries below)
from lib import report
from lib.search import FitCounter, load_development, print_budgets, run_grid

data = load_development()
counter = FitCounter()
run_grid(data, counter)  # the grid's settings, in the order GRID_30 lists them
print_budgets("grid", counter)
report.show("settings scored", str(len(counter.history)))
report.show("fits, whole search", str(counter.fits))
```

Output:

```text
grid, best of 10 settings (mean search-fold ROC AUC): 0.593 at 20 fits
grid, best of 20 settings (mean search-fold ROC AUC): 0.593 at 40 fits
grid, best of 30 settings (mean search-fold ROC AUC): 0.593 at 60 fits
settings scored: 30
fits, whole search: 60
```

The output lists the best mean search-fold ROC AUC after each budget, with the fit count at that point. The first line reads 0.593 at 20 fits, which is the best of the first ten settings and the fits spent so far. The best after twenty settings is the same score, 0.593 at 40 fits, and after all thirty it is 0.593 at 60 fits. The search found its best setting within the first ten it tried, and the next twenty added nothing to it.

That flat curve is the thing to remember from the grid. It says that on these two months, a grid of thirty settings reached its best early, and that more of the same grid would not have helped. It does not say that ten settings are enough in general. The grid tried one order of settings, and a different order could have reached the same best later or missed it.

## Random search with the same budget {#random-search-same-budget}

**Random search** is a way to choose a model's settings: try combinations drawn at random from the allowed ranges and keep the one that scores best. With several numeric settings, it tests more different values of each than a grid with the same number of trials. A grid tests a few values of each setting, and many of its trials repeat a value that matters little. Bergstra and Bengio (2012) argue that random trials use a fixed budget better than trials on a grid for hyperparameter optimisation, in [their paper](https://www.jmlr.org/papers/v13/bergstra12a.html). The book checks the claim only on its own data, with one seed.

The random search draws thirty settings from the space in the previous section, with a generator seeded the same way every run, and scores them in the order it drew them. It spends the same sixty fits as the grid.

Example `random-budgets` (Python 3.13.16 · numpy 2.6.0 · optuna 5.1.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Score thirty settings drawn at random from the search space, and print the best score after 10, 20 and 30 of them.

The draws come from `random_settings` with a fixed seed, so the same thirty settings come out on every run. Each setting
costs two fits, so the search costs sixty fits, the same as the grid in `grid-budgets`.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before the libraries below)
from lib import report
from lib.search import FitCounter, load_development, print_budgets, run_random

data = load_development()
counter = FitCounter()
run_random(data, counter, n=30)  # thirty draws from SPACE, in the order random_settings gives them
print_budgets("random search", counter)
report.show("settings scored", str(len(counter.history)))
report.show("fits, whole search", str(counter.fits))
```

Output:

```text
random search, best of 10 settings (mean search-fold ROC AUC): 0.580 at 20 fits
random search, best of 20 settings (mean search-fold ROC AUC): 0.588 at 40 fits
random search, best of 30 settings (mean search-fold ROC AUC): 0.592 at 60 fits
settings scored: 30
fits, whole search: 60
```

The output repeats the grid's three lines. After ten settings the best mean search-fold ROC AUC is 0.580 at 20 fits. After twenty it is 0.588 at 40 fits, and after thirty it is 0.592 at 60 fits. So the random search improves through all thirty settings, and it ends at 0.592 at 60 fits, slightly below the grid's 0.593 at 60 fits.

On this data the random search did not show the advantage that Bergstra and Bengio argue for, and this run cannot show the opposite either. The gaps between the two curves come from one seed, two folds and thirty trials, with no interval, and a different seed could move them either way. That caveat holds for every comparison of searchers in this chapter. The chapter does not rank the searchers, and the next section adds a third.

## Bayesian search with TPE {#bayesian-search-with-tpe}

The third searcher uses **Bayesian optimisation (TPE)**. TPE, short for tree-structured Parzen estimator, is a way to choose a model's settings by learning from the ones already tried. It works out how the settings that scored well differ from the rest, and next tries some that resemble them. It is a kind of Bayesian optimisation. A random search or a grid ignores the scores it has already seen. Bergstra and colleagues (2011) describe sequential methods of this kind, built on the expected improvement criterion, in [their paper on hyperparameter algorithms](https://papers.nips.cc/paper/4443-algorithms-for-hyper-parameter-optimization). The book uses the TPE sampler in Optuna, at version 5.1.0.

The study is set to ten startup trials and is seeded, so its trial values repeat from run to run in one process. Optuna's [FAQ on reproducible results](https://optuna.readthedocs.io/en/stable/faq.html) says that a fixed seed makes the suggested parameters reproducible, and it recommends running a study sequentially if you want to reproduce its results. The search here runs sequentially, one trial at a time, in one process. The objective must be deterministic too, as the FAQ also warns, and here it is: `make_hgb()` fixes its random state and turns early stopping off, so the same setting always gets the same score. With a fixed seed, a sequential run and a deterministic objective, the trial values repeat.

Example `tpe-budgets` (Python 3.13.16 · numpy 2.6.0 · optuna 5.1.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Run thirty Optuna trials with TPE, one at a time, and print the best score after 10, 20 and 30 of them.

TPE chooses each setting from the scores of the settings before it, so the search is sequential, and its sampler is
seeded so the trials repeat. Each trial costs two fits, so the search costs sixty fits. The first ten trials are drawn at
random, before TPE's model starts to propose settings.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before the libraries below)
from lib import report
from lib.search import (FitCounter, format_settings, load_development, optuna_study, print_budgets, print_trials,
                        run_tpe, winner_settings)

data = load_development()
counter = FitCounter()
study = run_tpe(data, counter, optuna_study(), n=30)
print_budgets("TPE", counter)
print_trials(study, counter)
report.show("best settings", format_settings(winner_settings(study)))
report.show("fits, whole search", str(counter.fits))
```

Output:

```text
TPE, best of 10 settings (mean search-fold ROC AUC): 0.594 at 20 fits
TPE, best of 20 settings (mean search-fold ROC AUC): 0.594 at 40 fits
TPE, best of 30 settings (mean search-fold ROC AUC): 0.594 at 60 fits
best trial, counted from 1: 4
best trial was a random startup trial: yes
best TPE-proposed score (trials 11 to 30, counted from 1): 0.591
best settings: l2_regularization=1.296, learning_rate=0.02532, max_iter=181, max_leaf_nodes=4, min_samples_leaf=106
fits, whole search: 60
```

Thirty trials run under the same two-fold objective, and the output has the same three lines. The best mean search-fold ROC AUC after ten trials is 0.594 at 20 fits, and after thirty it is 0.594 at 60 fits. The curve is flat, as the grid's was. The best setting came early because TPE's model did not propose it. Counting trials from 1, the best is trial 4. Asked whether it was one of the ten random startup trials, which are drawn before the model has any scores to learn from, the output answers yes. The best of the twenty trials that the model did propose is 0.591, below that startup trial. The winner's settings are l2_regularization=1.296, learning_rate=0.02532, max_iter=181, max_leaf_nodes=4, min_samples_leaf=106.

After sixty fits the three lines read 0.594 at 60 fits for TPE, 0.593 at 60 fits for the grid and 0.592 at 60 fits for the random search. TPE's is the highest, but it came from a random startup trial, and the trials that its model proposed peaked below the other two searchers' bests. As with [the random search](#random-search-same-budget), one run does not rank the searchers. The claim this section supports is narrower: TPE with this budget found a best setting, and the later sections compare that setting with the defaults and with the logistic regression. This section does not show that TPE is the better way to search.

## The best score is optimistic {#the-best-score-is-optimistic}

The **winner's curse** is the tendency of the best of many measured results to look better than it is, because the one that came out on top was probably also helped by luck. Measured again on new data, it tends to do worse. In a search, its size is the amount by which the best score overstates the chosen setting's score on new calls. The search picked the winner for scoring well on the search folds, and some of that score is luck on those two months. Cawley and Talbot (2010) show that choosing a model by its fit on the same data, and then reporting its score on that data, biases the score upward. [Their paper](https://www.jmlr.org/papers/v11/cawley10a.html) is the source for the principle. The book takes no size for the bias from it.

The only honest test is calls the search never scored. This chapter has two sets of them. The **unused months** are March and April 2009, two forward folds that the search never scored. The **later calls**, July 2009 to November 2010, are a further set that nothing in the chapter tunes on. The example in this section measures the curse on the unused months, and it reads the later calls once, as this chapter's final claim.

The code repeats the TPE search from the [previous section](#bayesian-search-with-tpe), which costs 60 fits, and scores two settings on the search folds and on the unused months: the winner, and `make_hgb()` with its default settings. The defaults were never chosen, so their score falls only by whatever the two months themselves do. Comparing the two gaps separates the shift that both settings share between the month pairs from the part that the search added. Each gap is the search-fold score minus the unused-month score, and the curse measure is the winner's gap minus the defaults' gap.

Every interval in the comparison examples comes from 2000 bootstrap resamples, the count printed on each example's first line. The intervals are [bootstrap intervals as chapter 2 defines them](#a-score-with-an-interval), and the differences are [paired comparisons on the same calls](#compare-on-the-same-calls).

Example `winners-curse` (Python 3.13.16 · numpy 2.6.0 · optuna 5.1.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Check a TPE search's best setting on two forward months that no search scored, against the defaults and the logistic regression.

The search keeps the setting that scored best on its own two months, so that score tends to run high. The example prints the curse measure as a gap, the winner's search-minus-unused difference less the defaults', with the interval for that gap. The unused months are
March and April 2009. The curse measure is the winner's gap between search and unused months minus the defaults' gap,
and the defaults were never chosen. The paired difference from the logistic regression applies the carry-forward rule.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before the libraries below)
from lib import report
from lib.leaks import within_month_draws
from lib.models import make_hgb
from lib.search import (SEARCH_MONTHS, FitCounter, best_scores, later_scores, load_development, month_scores,
                        optuna_study, print_carried, print_curse, print_paired, print_trials, print_within,
                        run_tpe, unused_scores, winner_settings)

data = load_development()
counter = FitCounter()
study = run_tpe(data, counter, optuna_study(), n=30)  # 60 fits
winner = winner_settings(study)
y_s, m_s, defaults = month_scores(make_hgb, data, SEARCH_MONTHS, counter)  # 2 fits
unused = unused_scores(winner, data, counter)  # 8 fits
y_u, m_u, s_winner, _, s_logistic, s_default_logistic = unused
search_draws = within_month_draws(y_s, m_s, n=settings.BOOTSTRAP)  # one set of resamples per set of calls
unused_draws = within_month_draws(y_u, m_u, n=settings.BOOTSTRAP)
report.show("bootstrap resamples per interval", str(settings.BOOTSTRAP))
print_trials(study, counter)
print_curse(winner, (y_s, m_s, best_scores(counter, study), defaults), unused, search_draws, unused_draws)
print_within("final logistic regression, same months, within-month ROC AUC", y_u, m_u, s_logistic, unused_draws)
print_within("logistic regression, alpha 1.0 (not chosen on these calls), same months, within-month ROC AUC",
             y_u, m_u, s_default_logistic, unused_draws)
difference, low, high = print_paired("winner minus final logistic regression, unused months", y_u, m_u,
                                     s_winner, s_logistic, unused_draws)
print_paired("winner minus logistic regression, alpha 1.0 (not chosen on these calls), unused months", y_u, m_u,
             s_winner, s_default_logistic, unused_draws)
print_carried(difference, low, high, winner)
y_later, m_later, s_later_winner, s_later_logistic, s_later_default = later_scores(winner, data, counter)  # 3 fits
later_draws = within_month_draws(y_later, m_later, n=settings.BOOTSTRAP)
print_within("later calls, winner refitted on all development calls (not like-for-like with the search means)",
             y_later, m_later, s_later_winner, later_draws)
print_within("later calls, final logistic regression refitted on all development calls", y_later, m_later,
             s_later_logistic, later_draws)
print_within("later calls, logistic regression, alpha 1.0 (not chosen on these calls), refitted on all development calls",
             y_later, m_later, s_later_default, later_draws)
print_paired("later calls, winner minus final logistic regression", y_later, m_later, s_later_winner,
             s_later_logistic, later_draws)
print_paired("later calls, winner minus logistic regression, alpha 1.0 (not chosen on these calls)", y_later, m_later,
             s_later_winner, s_later_default, later_draws)
report.show("fits, whole example", str(counter.fits))
```

Output:

```text
bootstrap resamples per interval: 2000
best trial, counted from 1: 4
best trial was a random startup trial: yes
best TPE-proposed score (trials 11 to 30, counted from 1): 0.591
winner settings: l2_regularization=1.296, learning_rate=0.02532, max_iter=181, max_leaf_nodes=4, min_samples_leaf=106
winner, mean search-fold ROC AUC: 0.594
defaults, mean search-fold ROC AUC: 0.553
winner, search minus unused months: 0.033
defaults, search minus unused months: -0.001
curse measure, winner's gap minus defaults' gap: 0.034 (95% interval -0.013 to 0.079; resampled within each month)
scope of the curse interval: one search with one seed; the calls are resampled, the search is not
winner, unused months 2009-03 and 2009-04, within-month ROC AUC: 0.564 (95% interval 0.537 to 0.589; 2,740 calls)
defaults, same months, within-month ROC AUC: 0.563 (95% interval 0.536 to 0.589; 2,740 calls)
final logistic regression, same months, within-month ROC AUC: 0.680 (95% interval 0.654 to 0.704; 2,740 calls)
logistic regression, alpha 1.0 (not chosen on these calls), same months, within-month ROC AUC: 0.592 (95% interval 0.566 to 0.619; 2,740 calls)
winner minus final logistic regression, unused months: -0.116 (95% interval -0.144 to -0.088; 2,740 calls)
verdict: established: the paired interval excludes 0
winner minus logistic regression, alpha 1.0 (not chosen on these calls), unused months: -0.028 (95% interval -0.049 to -0.008; 2,740 calls)
verdict: established: the paired interval excludes 0
carry-forward rule: boosting is carried only if the winner beats the logistic regression by an established paired difference on the unused months; a tie carries the logistic regression
carried model: final logistic regression
note on the logistic penalty: FINAL_ALPHA was chosen on calls that include the unused months, so the logistic regression is not unselected on them
later calls, winner refitted on all development calls (not like-for-like with the search means): 0.655 (95% interval 0.640 to 0.673; 4,249 calls)
later calls, final logistic regression refitted on all development calls: 0.666 (95% interval 0.650 to 0.683; 4,249 calls)
later calls, logistic regression, alpha 1.0 (not chosen on these calls), refitted on all development calls: 0.671 (95% interval 0.656 to 0.688; 4,249 calls)
later calls, winner minus final logistic regression: -0.010 (95% interval -0.023 to 0.002; 4,249 calls)
verdict: no difference that this data can show: the paired interval includes 0
later calls, winner minus logistic regression, alpha 1.0 (not chosen on these calls): -0.016 (95% interval -0.026 to -0.006; 4,249 calls)
verdict: established: the paired interval excludes 0
fits, whole example: 73
```

The first lines are the search-fold means. The winner scores 0.594 and the defaults score 0.553. These means give each month equal weight, as the search does.

The gaps come next. The winner's gap between search and unused months is 0.033, and the defaults' gap is -0.001. The curse measure, the difference of those two gaps, is 0.034 (95% interval -0.013 to 0.079; resampled within each month).

The measure points the way the curse predicts. The winner's score falls between its search months and the unused months, and the defaults' score does not. Its interval includes 0, though, so this data cannot establish that the search inflated the winner's score, let alone by how much. The output's scope line says what the interval covers: one search with one seed; the calls are resampled, the search is not. A second search or a second seed would add a spread of its own, so the real uncertainty is likely wider than the interval. The unused-month means behind the gaps are not printed. Each one is the search-fold mean minus its gap.

The unused-month lines weight each month by its number of calls, as the forward score does, so they are not the equal-month means behind the gaps. The winner scores 0.564 (95% interval 0.537 to 0.589; 2,740 calls) on those calls, and the defaults score 0.563 (95% interval 0.536 to 0.589; 2,740 calls). The two scores sit side by side with overlapping intervals. The lift that [what tuning buys](#what-tuning-buys) measures on the search months does not appear here, where the tuned and default settings score almost the same.

The chapter's question is which model to carry forward, and the unused months answer it. The logistic regression is scored on the same months. The final model, whose penalty `alpha` is 10,000, scores 0.680 (95% interval 0.654 to 0.704; 2,740 calls). The same model with `alpha` 1.0 scores 0.592 (95% interval 0.566 to 0.619; 2,740 calls). The penalty of 10,000 was chosen on calls that include the unused months, so the final model is not unselected there. The output gives that caveat a line of its own. The `alpha` 1.0 model's penalty was chosen on none of these calls, so it is the check on that choice.

Against the final logistic regression, the winner's paired difference on the unused months is -0.116 (95% interval -0.144 to -0.088; 2,740 calls), and the verdict is established. Against the `alpha` 1.0 model it is -0.028 (95% interval -0.049 to -0.008; 2,740 calls), also established. The first difference is not a measure of the winner's shortfall. The final model's penalty was chosen on calls that include these months, so its score here may carry a winner's curse of its own. The `alpha` 1.0 difference is free of that choice, and it is established too, so the decision does not rest on the penalty. On the months the search never scored, the winner trails both logistic regressions.

The last lines apply the carry-forward rule and print its answer: final logistic regression. The rule is stated in the last section of this chapter.

The later calls come last, and they are printed once. The winner refitted on all development calls scores 0.655 (95% interval 0.640 to 0.673; 4,249 calls). The final logistic regression, refitted the same way, scores 0.666 (95% interval 0.650 to 0.683; 4,249 calls), and the `alpha` 1.0 model scores 0.671 (95% interval 0.656 to 0.688; 4,249 calls). These are within-month scores on a later stretch of time, so they do not compare with the search means.

On the later calls, the winner minus the final logistic regression is -0.010 (95% interval -0.023 to 0.002; 4,249 calls), which is no difference that this data can show. The winner minus the `alpha` 1.0 model is -0.016 (95% interval -0.026 to -0.006; 4,249 calls), established. So on the later calls the `alpha` 1.0 logistic regression is again ahead of the winner, with an established difference, and against the final logistic regression the difference is not established, so a tie goes to the simpler model. The rule reads only the unused months, because the book scores the later calls once, after the choice ([chapter 3](#choose-on-folds-score-once)).

## What tuning buys {#what-tuning-buys}

The [previous section](#the-best-score-is-optimistic) measured the gap between a setting's search-fold score and its unused-month score. This section measures what the search bought in the first place, on the search folds. It compares `make_hgb()` with its default settings, the winner of the TPE search, and the final logistic regression, all scored on the search months. The code reruns the TPE search for the winner, so it spends 60 fits there, plus 2 each for the defaults, the final logistic regression and the `alpha` 1.0 model, 66 in all.

Example `defaults-against-tuned` (Python 3.13.16 · numpy 2.6.0 · optuna 5.1.0 · pandas 3.1.2 · scikit-learn 1.10.0 · scipy 1.18.1 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""Score make_hgb() with its default settings, the best TPE setting and the final logistic regression on the two search months.

The tuned row is the best trial of a thirty-trial TPE search, scored on the same months as the other two rows, so each
paired difference is read on the same calls. The logistic regression is the simpler model that tuning has to beat.
"""
from lib import settings  # noqa: F401  (first: thread limits and warnings apply before the libraries below)
from lib import report
from lib.leaks import within_month_draws
from lib.linear import make_final_logistic
from lib.models import make_hgb
from lib.search import (SEARCH_MONTHS, FitCounter, best_scores, format_settings, load_development, make_default_logistic,
                        month_scores, optuna_study, print_paired, print_within, run_tpe, winner_settings)

data = load_development()
counter = FitCounter()
y, months, defaults = month_scores(make_hgb, data, SEARCH_MONTHS, counter)  # 2 fits
study = run_tpe(data, counter, optuna_study(), n=30)  # 60 fits
tuned = best_scores(counter, study)  # the best trial's scores, kept from its own search fit
_, _, logistic = month_scores(make_final_logistic, data, SEARCH_MONTHS, counter)  # 2 fits
_, _, default_logistic = month_scores(make_default_logistic, data, SEARCH_MONTHS, counter)  # 2 fits
draws = within_month_draws(y, months, n=settings.BOOTSTRAP)  # one set of resamples shared by every line below
report.show("bootstrap resamples per interval", str(settings.BOOTSTRAP))
report.show("tuned settings", format_settings(winner_settings(study)))
print_within("defaults, within-month ROC AUC on the search months", y, months, defaults, draws)
print_within("tuned, within-month ROC AUC on the search months", y, months, tuned, draws)
print_within("final logistic regression, within-month ROC AUC on the search months", y, months, logistic, draws)
print_paired("tuned minus defaults", y, months, tuned, defaults, draws)
print_within("logistic regression, alpha 1.0 (not chosen on these calls), within-month ROC AUC on the search months",
             y, months, default_logistic, draws)
print_paired("tuned minus final logistic regression", y, months, tuned, logistic, draws)
print_paired("tuned minus logistic regression, alpha 1.0 (not chosen on these calls)", y, months, tuned,
             default_logistic, draws)
report.show("fits, whole example", str(counter.fits))
```

Output:

```text
bootstrap resamples per interval: 2000
tuned settings: l2_regularization=1.296, learning_rate=0.02532, max_iter=181, max_leaf_nodes=4, min_samples_leaf=106
defaults, within-month ROC AUC on the search months: 0.538 (95% interval 0.515 to 0.562; 6,509 calls)
tuned, within-month ROC AUC on the search months: 0.589 (95% interval 0.566 to 0.613; 6,509 calls)
final logistic regression, within-month ROC AUC on the search months: 0.617 (95% interval 0.594 to 0.640; 6,509 calls)
tuned minus defaults: 0.051 (95% interval 0.026 to 0.077; 6,509 calls)
verdict: established: the paired interval excludes 0
logistic regression, alpha 1.0 (not chosen on these calls), within-month ROC AUC on the search months: 0.602 (95% interval 0.579 to 0.626; 6,509 calls)
tuned minus final logistic regression: -0.029 (95% interval -0.047 to -0.010; 6,509 calls)
verdict: established: the paired interval excludes 0
tuned minus logistic regression, alpha 1.0 (not chosen on these calls): -0.013 (95% interval -0.028 to 0.002; 6,509 calls)
verdict: no difference that this data can show: the paired interval includes 0
fits, whole example: 66
```

The scores here are call-weighted within-month ROC AUC, the forward score the book uses from [chapter 3](#forward-folds-by-month) on. The [previous section](#the-best-score-is-optimistic)'s search-fold means weight the two months equally, as the search objective does. The two averages come from the same two months. The defaults score 0.538 (95% interval 0.515 to 0.562; 6,509 calls) on this measure, and 0.553 as a search-fold mean in the previous section. The difference between those two numbers comes from the weighting, not from a different model. On this measure the tuned setting scores 0.589 (95% interval 0.566 to 0.613; 6,509 calls), and the final logistic regression scores 0.617 (95% interval 0.594 to 0.640; 6,509 calls).

Tuning moved boosting up on these months. The paired difference, tuned minus defaults, is 0.051 (95% interval 0.026 to 0.077; 6,509 calls), and it is established: the interval does not reach zero. That is the search at its best, on the folds that the setting was chosen on. On the unused months, the winner and the defaults score level ([the previous section](#the-best-score-is-optimistic)), so the lift did not carry to months that the search never scored. The winner's curse predicts that a gain measured there is the most inflated, which is why the unused months, in the [previous section](#the-best-score-is-optimistic), settle what to carry forward.

The tuned setting does not beat the logistic regression even on the months that tuned it. Tuned minus the final logistic regression is -0.029 (95% interval -0.047 to -0.010; 6,509 calls), established in the logistic regression's favour, though that model's penalty was also chosen on calls that include these months. Against the `alpha` 1.0 model, whose penalty was chosen on none of these calls, the difference is -0.013 (95% interval -0.028 to 0.002; 6,509 calls), which is no difference that this data can show. Under this chapter's rule, a tie goes to the simpler model.

So tuning lifted boosting by an established margin on these months, and the lifted boosting still ranks no higher than the logistic regression on the months that tuned it. The result that matters for the decision comes from the [previous section](#the-best-score-is-optimistic), on months the search never scored.

## What goes wrong when tuning {#tune-what-goes-wrong}

Four things go wrong when a search is run this way, and the chapter's decisions follow from them.

The search uses two of the four forward folds, May and June 2009. The other two, March and April, are the unused months, and the search never scores them. That split is the point of the design, and it costs something: the search judges every setting on two months only, so a setting that suits those two months may suit the next ones less. The objective weights the two months equally, so the smaller June fold counts for as much as May. A reader should know that choice was made.

The budget of thirty trials is small. In these runs the grid and TPE found their best within the first ten settings, and the random search was still improving at thirty. With one seed per searcher, a larger budget or another seed could still find a better setting. The search cannot promise the best setting in its space, only the best it saw.

The winner's curse is a bias, not a fault of one search. Any search that picks the best of many settings on the same months, and reports that best score as the model's score, carries it. The fix is not a different searcher. It is scoring the winner on calls the search never scored, and reading the gap.

The last failure is the one that changes the model. A search tuned on one set of months and judged on those months will tend to look better than it is. Whether boosting should be carried forward is a question for the unused months, and the later calls are read only once, after the decision is made.

So the decision follows: on this data the winner does not beat the logistic regression on the unused months. The paired difference is negative and established against both the final model and the `alpha` 1.0 model, so the rule carries the logistic regression, and `winners-curse` prints that as the carried model. Chapters 8 to 10 use that model, the final logistic regression. Where they show a tree model, it is `make_hgb()` with the settings from chapter 6, never the search's winner, because each of those examples would otherwise rerun a sixty-fit search.

The chapter's result is plain. Tuning lifted boosting on the months that it searched, by an established difference, and not on the two months that it never scored, where the winner and the defaults score level. The winner's score fell further than the defaults' between those months, as the winner's curse predicts, but the interval for that measure includes 0. The tuned model beats the logistic regression nowhere. It trails both logistic regressions on the unused months. Where the difference is not established, against the `alpha` 1.0 model on the search months and against the final model on the later calls, the rule's tie goes to the simpler model. A search can make boosting better on the months it sees and still not make it the model to use here.

Decisions made in this chapter:

- The search tunes on May and June 2009 and scores the winner on March and April 2009, which the search never scored.
- Each searcher gets a budget of thirty trials, which is sixty fits, and the objective weights its two months equally.
- The logistic regression is carried forward, because the winner does not beat it on the unused months by an established difference, and does not beat the `alpha` 1.0 version either, whose penalty was chosen on none of those calls.
- The later calls are scored once, here, and they do not choose the model.

**Working rule:** Carry the simpler model unless the search's winner beats it by an established paired difference on months that the search never scored. If the simpler model's own settings were chosen on those months, as the logistic regression's penalty was here, require the winner to beat an unselected version of it as well, such as the `alpha` 1.0 row. A tie carries the simpler model, which the team can read. Score the later calls once, after the choice, and never use them to make it.
