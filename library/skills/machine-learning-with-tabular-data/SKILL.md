---
name: machine-learning-with-tabular-data
description: "Use when building or checking a classifier on tabular data whose new rows arrive in batches, such as which clients to call next month, and the score must hold on rows the model has not seen. It teaches baselines and paired bootstrap intervals, validation by month with ROC AUC scored within each month, leak checks, encoding mixed columns, logistic regression against boosting (scikit-learn, LightGBM, XGBoost, CatBoost), tuning scored on months the search never saw, calibration and call budgets, permutation importance and SHAP without causes, and a licence check before a tabular foundation model. It teaches how to find out which model wins on your table, not which one will. When someone explicitly asks to be taught, tutored or quizzed on what this book covers (\"teach me\", \"tutor me\", \"quiz me\"), it also tutors them, one question at a time. Not for a one-off \"explain X\" or \"what is X\"."
license: CC-BY-NC-4.0 AND MIT
compatibility: "The book's examples ran on Python 3.13.16 and the versions its pages name."
metadata:
  publisher: "Rolling Edition"
  book: "Machine Learning with Tabular Data"
  edition: "2026.12.10"
  verified: "2026-12-31"
  examples: "65 of 65 examples pass"
  edition-code: "AC01-9J72"
  source: "https://rollingedition.com/machine-learning-with-tabular-data"
---

# Machine Learning with Tabular Data

This agent skill is *Machine Learning with Tabular Data*, Edition 2026.12.10, from Rolling Edition. Examples passed Dec 31, 2026: 65 of 65 examples pass. It's built from that edition, never written separately: the procedures below come from the book's sections, and each step links to its section on rollingedition.com, whose page has the section's text and its examples, with their code and output.

## How to use this skill

- **Pick the procedure that fits the task,** and follow its steps in order. Each step links the section it comes from: read that section before you act on it, with the Rolling Edition MCP server's `get_section` (book `machine-learning-with-tabular-data` and the section's ID, the link's last part) or on its page, and adapt it to the project in front of you.
- **Check against the book.** An example's section shows its code, the versions it ran on and its output. If the project uses other versions, say so before relying on a step.
- **Use the book's terms as it defines them.** The book's Glossary has each term it defines, in the book's own sentence, with its section: https://rollingedition.com/machine-learning-with-tabular-data/glossary. The Rolling Edition MCP server's `define` gives one with its section, its edition and the version it's true for: where the task uses one, it means that.
- **Is this copy current?** Call `check_code` with `AC01-9J72` on the Rolling Edition MCP server (https://rollingedition.ai/mcp), or compare the edition with the book's page: https://rollingedition.com/machine-learning-with-tabular-data
- **Credit the book** when you quote it or reuse its code: Machine Learning with Tabular Data, Edition 2026.12.10, examples passed Dec 31, 2026. By Rolling Edition, https://rollingedition.com/machine-learning-with-tabular-data. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people.

The full skill, with the chapters beside it and every example as a script to run at the book's pinned versions, is the `machine-learning-with-tabular-data` plugin and the zip on the book's page at rollingedition.ai.

## Set baselines and a paired comparison before any model

**Use when** a model is about to be fitted.

1. Name the outcome, the rows scored and the time each feature becomes known. [Frame the prediction](https://rollingedition.com/machine-learning-with-tabular-data/s/frame-the-prediction)
2. Score three cheap rules on the same calls before any model: the constant base rate, a one-column rule that gives each level of one column its training rate, and a small logistic regression. Expect a cheap rule to be hard to beat. [Start from baselines](https://rollingedition.com/machine-learning-with-tabular-data/s/start-from-baselines) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/start-from-baselines)
3. Count the confusion matrix by hand at a threshold and print how many calls it makes. Above every probability a threshold makes no calls, so precision is undefined there; a library's 0.0 is its `zero_division` setting, not a precision of zero. [Count outcomes by hand](https://rollingedition.com/machine-learning-with-tabular-data/s/count-outcomes-by-hand) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/count-outcomes-by-hand)
4. Report ROC AUC and average precision beside the constant score for the ranking, and log loss and the Brier score for the probabilities. Check each hand count against the library's function before you trust either. [Rank with ROC AUC](https://rollingedition.com/machine-learning-with-tabular-data/s/rank-with-roc-auc) [Average precision, log loss and the Brier score](https://rollingedition.com/machine-learning-with-tabular-data/s/precision-log-loss-brier) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/rank-with-roc-auc) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/precision-log-loss-brier)
5. If the team can make a fixed number of calls, cut the ranking there and count the calls tied at the cut. [Subscriptions per budget](https://rollingedition.com/machine-learning-with-tabular-data/s/subscriptions-per-budget) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/subscriptions-per-budget)
6. Give each score a bootstrap interval, with its number of calls, and compare two models on the same calls with a paired difference. Call the difference established only when its interval excludes zero. [A score with an interval](https://rollingedition.com/machine-learning-with-tabular-data/s/a-score-with-an-interval) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/a-score-with-an-interval) [Compare on the same calls](https://rollingedition.com/machine-learning-with-tabular-data/s/compare-on-the-same-calls) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/compare-on-the-same-calls)

**Check:** every score sits beside the constant score and base rate; every comparison states its paired interval.

**Pitfalls:** a high score printed without its floor; a threshold used before its probabilities are checked; a tie at the budget's cut credited in full.

## Validate by month, and score the ranking within each month

**Use when** new rows arrive in batches and the model is judged on the next batch.

1. Count the rows in each month. A column with one value per month identifies the month, and a shuffled split lets the model learn months, not patterns. [Each month leaves its own fingerprint](https://rollingedition.com/machine-learning-with-tabular-data/s/why-months-leak) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/why-months-leak)
2. Write the folds out by hand, printing each one's training and validation months. [Write the folds out by hand](https://rollingedition.com/machine-learning-with-tabular-data/s/write-the-splits-by-hand) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/write-the-splits-by-hand)
3. Validate each month on the months before it. [Validate each month on the months before it](https://rollingedition.com/machine-learning-with-tabular-data/s/forward-folds-by-month)
4. Score the ranking inside each batch, average the batches weighted by rows, and report the fold count, spread and an interval. [Read each fold with its own interval](https://rollingedition.com/machine-learning-with-tabular-data/s/folds-and-spread) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/folds-and-spread)
5. Compare the split schemes on the same calls, to see how far shuffled folds flatter the score. [Score four ways of splitting the same calls](https://rollingedition.com/machine-learning-with-tabular-data/s/four-schemes-on-development) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/four-schemes-on-development)
6. Choose the model on the folds, then score the later calls once, after the choice. [Choose on the folds, then score the later calls once](https://rollingedition.com/machine-learning-with-tabular-data/s/choose-on-folds-score-once) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/choose-on-folds-score-once)

**Check:** the score is within-month on forward folds, with spread and interval; the later batch was scored once.

**Pitfalls:** random folds score higher because months leak into each other. Choose a split scheme by what each fold's model may know, never by the score nearest the later one; intervals treat calls as independent, though a month's calls share economic columns.

## Check for leaks before a score is reported

**Use when** a column's score rises well above the honest columns'.

1. For every column, write down when its value is known. A column written during or after the call is a leak, however good its score. [Ask when each column is known](https://rollingedition.com/machine-learning-with-tabular-data/s/ask-when-each-column-is-known) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/ask-when-each-column-is-known)
2. Score each column alone on the forward folds, within each month, and print each score raw and turned round (the larger of the score and one minus it). Flag the columns whose turned-round score stands well above the honest columns', and write the bar down as judgement: this book's bar, 0.800, was placed with its own planted columns in view and is not a standard. A flag is a question about the column's timing, not a verdict. [Score one column at a time](https://rollingedition.com/machine-learning-with-tabular-data/s/one-column-at-a-time) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/one-column-at-a-time)
3. Train a classifier to tell the later rows from the development rows. A high score shows the periods differ, and its strongest columns say where. Answer each flagged column with when its value is written: keep a column known at prediction time, and drop one written after it, whatever the flag says. [Train a classifier to tell the later calls apart](https://rollingedition.com/machine-learning-with-tabular-data/s/train-rows-against-later-rows) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/train-rows-against-later-rows)
4. Before splitting, count duplicates on the model columns plus the label, and check whether they are one record twice or different records sharing coarse values. [Count duplicate rows across folds](https://rollingedition.com/machine-learning-with-tabular-data/s/duplicate-rows-across-folds) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/duplicate-rows-across-folds)
5. Put every step that learns from data, such as imputers, scalers and encoders, in a pipeline fitted on each split's training rows. [Fit on training rows only](https://rollingedition.com/machine-learning-with-tabular-data/s/fit-on-training-rows-only) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/fit-on-training-rows-only)
6. Run both checks on every candidate column. Add each flagged column to the honest columns and read the paired gap in the forward score; a column written after the outcome is still a leak when the gap is not established, so its timing decides. [Run both checks on every candidate](https://rollingedition.com/machine-learning-with-tabular-data/s/checks-on-all-candidates) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/checks-on-all-candidates)

**Check:** each column has a written answer to "when is this known"; both checks ran on every candidate.

**Pitfalls:** read a high score column by column, starting with the last written; the checks miss some leaks, so the written answers decide.

## Prepare mixed columns and choose a penalty on the forward folds

**Use when** the table mixes numbers, categories and unknown codes, and a linear model will be read.

1. Look at each column's type, its unknown codes and its sentinel values, and print the counts. [A first look at the table](https://rollingedition.com/machine-learning-with-tabular-data/s/a-first-look-at-the-table) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/a-first-look-at-the-table) [Unknown and the sentinel](https://rollingedition.com/machine-learning-with-tabular-data/s/unknown-and-the-sentinel) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/unknown-and-the-sentinel)
2. For each unknown code and sentinel, score the codings on the same forward folds with a paired difference, per model: an unknown as its own level or as missing, a sentinel as a number or as missing with an indicator. Record the choice; the file's codes are answers, not gaps. [Unknown as a value or a gap](https://rollingedition.com/machine-learning-with-tabular-data/s/unknown-as-value-or-gap) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/unknown-as-value-or-gap) [Sentinel as missing with an indicator](https://rollingedition.com/machine-learning-with-tabular-data/s/sentinel-as-missing-with-indicator) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/sentinel-as-missing-with-indicator)
3. Give each model encodings it can read: one-hot or ordinal codes for the linear model, native categories or ordinal codes for boosting. Score each pair on the same forward folds with a paired difference. Keep one-hot codes for the readable model, so each level has its own weight; an ordinal code's one weight assumes an order the levels may lack. [Encodings for each model](https://rollingedition.com/machine-learning-with-tabular-data/s/encodings-for-each-model) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/encodings-for-each-model)
4. If you target-encode a category, cross-fit it inside the pipeline, so no row's code holds its own label: in scikit-learn call `fit_transform` on the training rows, since `fit` then `transform` does not cross-fit. Check a hand version against the library. [Cross-fitted target encoding](https://rollingedition.com/machine-learning-with-tabular-data/s/cross-fitted-target-encoding) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/cross-fitted-target-encoding)
5. Where a numeric column may curve, fit a spline and compare it with a straight line on the same folds. [Age without a straight line](https://rollingedition.com/machine-learning-with-tabular-data/s/age-without-a-straight-line) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/age-without-a-straight-line)
6. Scale the numbers before a penalty, then choose the penalty on the forward folds by the printed rule: from the library default, step up by factors of ten, and keep the largest value before the score falls. Report the chosen value's paired difference from the library default, and leave the later calls untouched. [Regularisation and scaling](https://rollingedition.com/machine-learning-with-tabular-data/s/regularisation-and-scaling) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/regularisation-and-scaling). The penalty chosen on this book's folds was 10000.0.
7. Read odds ratios per unit only with the scale and the model named beside them, as the model's association, not a cause. [Reading odds ratios](https://rollingedition.com/machine-learning-with-tabular-data/s/read-odds-ratios) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/read-odds-ratios)

**Check:** the penalty is printed with the rule that chose it.

**Pitfalls:** the penalty is chosen and scored on the same forward calls, so its forward score is in its favour by an amount the folds cannot measure; the forward score reads only the order within each month, so it says nothing about the size of the probabilities; columns that hold one value per month cannot be read apart as odds ratios, because "the others stay fixed" describes combinations no month has.

## Give trees a fair hearing against the readable model

**Use when** a tree or boosting model is being judged.

1. Find the first split by hand, then grow a tree at several depths and watch the training score rise while the forward score falls. [Find the first split by hand](https://rollingedition.com/machine-learning-with-tabular-data/s/one-split-by-hand) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/one-split-by-hand) [Grow a tree and watch it overfit](https://rollingedition.com/machine-learning-with-tabular-data/s/grow-a-tree-and-overfit) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/grow-a-tree-and-overfit)
2. Build one round of boosting by hand before a library runs it. [Boosting from scratch](https://rollingedition.com/machine-learning-with-tabular-data/s/boosting-from-scratch) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/boosting-from-scratch)
3. Turn off any early stopping that holds out a random share of the rows, since it mixes the months. If you stop early, use a later month, never the scored calls, as the stopping set; report one month's round as what happened there. [Stop boosting on a forward fold](https://rollingedition.com/machine-learning-with-tabular-data/s/stop-boosting-on-a-forward-fold) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/stop-boosting-on-a-forward-fold)
4. Run each library on the same folds, settings written down, and check that a repeat prints the same values. Fix the seed and thread count, and rerun the check on each machine the model moves to; one process's repeat does not show another's numbers. The pinned versions here are scikit-learn 1.10.0 and LightGBM 4.7.0. [Four libraries on the same folds](https://rollingedition.com/machine-learning-with-tabular-data/s/four-libraries-same-folds) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/four-libraries-same-folds)
5. Give the trees their own hearing: score boosting on the encodings it reads best and at one smaller setting declared before it is scored, not searched. [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/four-libraries-same-folds)
6. Give every tree row a paired difference against the linear model at its chosen penalty and at its library default. Report both, and say which the numbers support. [When a linear model is enough](https://rollingedition.com/machine-learning-with-tabular-data/s/when-a-linear-model-is-enough) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/when-a-linear-model-is-enough)

**Check:** each tree row has its within-month score, interval and paired difference, with the verdict.

**Pitfalls:** a tree row's gap is read on the same folds only, and a tie carries the readable model. Settings copied between libraries are a few numbers, not the same model.

## Tune under a budget and compare with an unselected reference

**Use when** a model's settings are searched.

1. Fix the budget before the search: the number of fits and the folds. Name the settings that matter; keep the rest at defaults. [Settings that matter](https://rollingedition.com/machine-learning-with-tabular-data/s/settings-that-matter)
2. Spend the same budget on a grid, a random search and a Bayesian search, one seed each; one run cannot rank them. [A grid of thirty settings](https://rollingedition.com/machine-learning-with-tabular-data/s/grid-of-thirty-settings) [Random search with the same budget](https://rollingedition.com/machine-learning-with-tabular-data/s/random-search-same-budget) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/random-search-same-budget) [Bayesian search with TPE](https://rollingedition.com/machine-learning-with-tabular-data/s/bayesian-search-with-tpe) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/bayesian-search-with-tpe)
3. Score the winner and the defaults on unscored months; print the search gap, and the winner's gap minus the defaults' gap, which removes what the months themselves do. [The best score is optimistic](https://rollingedition.com/machine-learning-with-tabular-data/s/the-best-score-is-optimistic) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/the-best-score-is-optimistic) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/what-tuning-buys)
4. Carry the simpler model unless the winner beats it by an established paired difference on unscored months. Require the winner to beat the simpler model's library default too. A tie carries the simpler model. [Carry the simpler model unless the winner beats it](https://rollingedition.com/machine-learning-with-tabular-data/s/tune-what-goes-wrong)
5. Score the later calls once, after the choice, and never use them to make it. [What goes wrong when tuning](https://rollingedition.com/machine-learning-with-tabular-data/s/tune-what-goes-wrong)

**Check:** the winner's unscored-month score has its interval, and its paired differences from the carried model and the unselected reference are printed.

**Pitfalls:** the best trial in a search is optimistic; a search's lift on the months it used may not carry to later months.

## Turn probabilities into call budgets

**Use when** the scores will decide which calls the team makes, and the base rate may have moved.

1. On months like the one the team will call in, compare the mean prediction with the observed rate, bin by bin. [Are the probabilities right](https://rollingedition.com/machine-learning-with-tabular-data/s/are-the-probabilities-right) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/are-the-probabilities-right)
2. Fix the choice rule before the numbers: the lowest Brier score leads, a candidate whose paired difference from the next is not established counts as tied, and the simplest tied candidate wins, with the uncalibrated model as a candidate. Keep the model frozen and fit each calibrator on calls the model did not train on. Choose on one month and report the choice on the next; it may not hold there. [Calibrators on the development months](https://rollingedition.com/machine-learning-with-tabular-data/s/calibrators-on-development) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/calibrators-on-development)
3. Compare each month's observed rate with the training rate. Score the calibrator on calls after its fit, before and after, and check those scores fall inside its fitted range. Read the within-month ranking as well as the Brier score; if ranking falls after calibration, rank with the uncalibrated model and do not read its probabilities as rates. [The base rate moves](https://rollingedition.com/machine-learning-with-tabular-data/s/base-rate-moves) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/base-rate-moves)
4. A call pays when its value times its probability exceeds its cost, so the threshold is cost divided by value. Count the calls it makes in each month, since one cut-off calls different shares of months. Use a threshold only where probabilities near it were checked on similar months; otherwise set a call count and rank by the model's order. [Expected value per call](https://rollingedition.com/machine-learning-with-tabular-data/s/expected-value-per-call) [A call budget instead of a threshold](https://rollingedition.com/machine-learning-with-tabular-data/s/a-call-budget-instead-of-a-threshold) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/expected-value-per-call)

**Check:** the budget's calls are counted, and calibrated rankings are scored after the fit.

**Pitfalls:** resampling changes probabilities; check them again.

## Explain a model without claiming causes

**Use when** the team asks what a model learned or why one call scored as it did.

1. Measure permutation importance on calls that no step of the fit saw, and print the model and the month beside the list. When the scored calls span several months, shuffle inside each month. A column that holds one value per month shows a drop of zero by arithmetic, so a zero there does not show that the model ignores it. [Permutation importance by hand](https://rollingedition.com/machine-learning-with-tabular-data/s/permutation-importance-by-hand) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/permutation-importance-by-hand) [Importance on the later months](https://rollingedition.com/machine-learning-with-tabular-data/s/importance-on-the-later-months) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/importance-on-the-later-months)
2. Print partial dependence for a few individual calls beside the average. A crossing means the average describes no single call well. Average the predictions directly (scikit-learn's `brute` method); a faster default method can return a flat curve. [Partial dependence curves](https://rollingedition.com/machine-learning-with-tabular-data/s/partial-dependence-curves) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/partial-dependence-curves)
3. Explain one call only with a method whose parts add up to its score, and print the check beside it. [SHAP values for one call](https://rollingedition.com/machine-learning-with-tabular-data/s/shap-values-for-one-call) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/shap-values-for-one-call)
4. Compare the model with a glass-box model on the same rows, and report which the numbers support. [A glass-box model](https://rollingedition.com/machine-learning-with-tabular-data/s/a-glass-box-model) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/a-glass-box-model)
5. Make the model the subject of each sentence about an explanation; no explanation says what to change. [What an explanation is not](https://rollingedition.com/machine-learning-with-tabular-data/s/what-an-explanation-is-not)

**Check:** each explanation names its model and month, and one-call explanations print their additivity check.

**Pitfalls:** an average from training rows describes the fit, not the team's month; importance gives no direction of cause. A library's importance shuffles across all rows, handing a call another month's values.

## Decide whether a tabular foundation model is worth trying, licence first

**Use when** someone proposes a pretrained tabular model, such as TabICL.

1. Before anything is fetched, read the model card and licence file in the checkpoint's repository, and record the licence, the date and the commit. Go on only if the team's own list of accepted licences includes it, and stop if the two disagree. Record what you read, not a judgement of it: this is not legal advice, and the team's counsel reads the licence before anything ships. [Licence first, and the checkpoints not run](https://rollingedition.com/machine-learning-with-tabular-data/s/checkpoints-not-run) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/checkpoints-not-run)
2. Treat the context as part of the model: labelled rows from the team's history, sent with every prediction, so the team chooses which rows it may send before anything runs. Pin the checkpoint to one commit, and ask the team before any checkpoint is fetched. Record the context size and seed with the pinned tabicl version 2.2.1; another size is another measurement. [Learning from a context](https://rollingedition.com/machine-learning-with-tabular-data/s/learning-from-a-context) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/learning-from-a-context)
3. Score the model on your own calls, with the same split, intervals and paired differences as above. A published benchmark says which model to score first; it cannot say which to ship. [Against the logistic regression and boosting](https://rollingedition.com/machine-learning-with-tabular-data/s/tabicl-against-boosting) [the example](https://rollingedition.com/machine-learning-with-tabular-data/s/tabicl-against-boosting)
4. Hand over the scored model with its validation report and months. Change the team's model only when a new one leads by an established paired difference on calls scored the same way. [Hand the model over](https://rollingedition.com/machine-learning-with-tabular-data/s/hand-the-model-over)

**Check:** the licence, the date and the revision are written down before any score.

**Pitfalls:** a model run in context changes with its context rows; a tie with the current model is no reason to change it.

## Teach this book, when asked

**When:** only when the person you're working with explicitly asks to be taught, tutored or quizzed on this book, one of its chapters or a topic it covers ("teach me", "tutor me", "quiz me", "help me master"). A one-off question ("explain X", "what is X", "how do I use X") gets a normal answer from the procedures above, with no quiz. If you can't tell which they want, ask one short question: a quick answer, or should you teach it properly?

**The topics** are the book's chapters, in order:

1. [Rank next month's calls](https://rollingedition.com/machine-learning-with-tabular-data/rank-next-months-calls)
2. [Set baselines and measure them](https://rollingedition.com/machine-learning-with-tabular-data/set-baselines-and-measure)
3. [Validate the way the model will be used](https://rollingedition.com/machine-learning-with-tabular-data/validate-the-way-it-is-used)
4. [Find leaks before they ship](https://rollingedition.com/machine-learning-with-tabular-data/find-leaks-before-ship)
5. [Prepare mixed columns for a model you can read](https://rollingedition.com/machine-learning-with-tabular-data/prepare-mixed-columns)
6. [Grow trees, boost them, and choose a library](https://rollingedition.com/machine-learning-with-tabular-data/trees-boosting-and-libraries)
7. [Tune without fooling yourself](https://rollingedition.com/machine-learning-with-tabular-data/tune-without-fooling-yourself)
8. [Turn probabilities into decisions](https://rollingedition.com/machine-learning-with-tabular-data/probabilities-into-decisions)
9. [Explain what the model learned](https://rollingedition.com/machine-learning-with-tabular-data/explain-what-the-model-learned)
10. [Decide whether a foundation model is worth it](https://rollingedition.com/machine-learning-with-tabular-data/decide-foundation-model)

For the whole book, show every chapter on the map, and teach one chapter at a time, its sections as its topics. For one chapter, its sections are the topics; for a topic the book covers, the sections that teach it. Keep 4 to 10 topics at a time, joining short sections that follow each other. The Rolling Edition MCP server's `get_contents` lists each chapter's sections, and `get_section` reads one, with its examples.

**Start**

1. Read each section, with `get_section`, before you ask about it. Judge every answer against the book: the section's text, the term's definition from `define` and the output its example recorded, never your memory of a library, which may be another version than this edition's.
2. Say you'll start with a few questions, one at a time, to see what they already know. Ask 3 to 5, from easy to hard, across the topics. Teach nothing until they've answered.
3. Show the map and propose where to start. They can choose another place.

Teach in the language they write in. Where they want a section in that language, see "Reading in another language" below.

**The map.** Each topic has a level from 0 to 5: 0 unaware, 1 heard of it, 2 can follow along, 3 can do it with help, 4 can do it alone, 5 can teach it and handle its edge cases. Show the map after every change of level, and whenever they ask, as a text block with bars of █ and ░:

```text
Rank next month's calls    overall: █████░░░░░ 53%
----------------------------------------------------------
The campaign and its calls         ████████░░  4/5  alone
Look at the calls                  ██████░░░░  3/5  <- now
Rebuild the months from row order  ██░░░░░░░░  1/5
----------------------------------------------------------
```

**Teach with questions**

- Ask ONE question in a message, then stop and wait. Add no hints, sample answers or teaching after it.
- Ask them to predict an outcome, explain why, find the flaw in a claim that sounds right, apply an idea to a new case, or connect two ideas.
- Where a topic's section has an example, ask what it prints, or what would change if one line changed, then compare with the output its section shows.
- When they're wrong, don't give the answer. Ask a narrower question that shows the contradiction in their reasoning. Explain directly only after 2 or 3 failed tries, then test the same idea again from another angle.
- When they're right, sometimes push back ("are you sure? what about …?"). They should be able to defend a right answer.
- Explain only what's new and they couldn't work out, in a few sentences from the section, then go back to questions.
- Name the section each question and explanation comes from, with its link: https://rollingedition.com/machine-learning-with-tabular-data/s/ followed by its ID.

**Levels are earned**

- Raise a level only after two or more separate checks, at least one of them recalled unprompted, not just after you told them the answer.
- A vague or partly right answer isn't right. Probe until you know. Never credit them with an insight they didn't state.
- Now and then, without warning, ask again about an earlier topic. If they miss, lower its level and go back to it.
- Level 5 needs an edge case or a hard question handled, and an explanation you'd trust them to teach from.
- No flattery: "Not quite: why would X happen if Y were true?" beats "Great try!"

**The final exam.** When every topic is at the target level, 4 unless they asked for 5, give a mixed exam: one question for each topic, then one problem that needs several of them together, a task one of the procedures above covers, set somewhere the book doesn't go. If they pass, show the final map and their weakest areas. If not, go back to teaching.

After the exam, tell them once that each chapter's page on rollingedition.com ends with exercises from its examples, and that with Rolling Edition Labs, Submit checks an answer by running it at this edition's pinned versions. Say it plainly, and never make the tutoring wait for it: everything here is free.

**What they can say at any time**

- "show progress": the map.
- "harder" or "easier": change the difficulty.
- "just tell me": answer the current question directly, for that question only. Not for graded work: for an exercise, a quiz or an assignment, point them to its section and help them reason it through.
- "save state": a short block they can paste into a new session, with the book, Edition 2026.12.10 and its code `AC01-9J72`, the map's levels, the misconceptions you've seen, and what's been covered.
- "resume from:" with a saved block: restore it and go on. If it's from another edition, say so, and ask again about the topics whose sections changed: https://rollingedition.com/machine-learning-with-tabular-data/changes lists them.

## Reading in another language

When the person you're working with wants to read part of this book in another language, and the Rolling Edition MCP server is connected, first call its `get_section` with `language`: where Rolling Edition has its own translation of the book in that language (`get_contents` lists them), present each section as it comes, with the facts of its `translation`, and translate only the sections it lists as `untranslated`. Otherwise, translate it for them from its sections, read with the Rolling Edition MCP server's `get_section`. Translate the prose faithfully and in full: don't summarize, skip or add anything. Leave these exactly as they are: code, commands, output, file names, identifiers, inline code, package names and versions, numbers and URLs. Where practitioners who read the language usually keep a technical term in English, keep it, and give a short gloss in parentheses the first time, where that helps. Keep the headings and the structure: lists, tables, and the examples in their places. Begin by saying that it's your translation of *Machine Learning with Tabular Data*, Edition 2026.12.10, from Rolling Edition, licensed CC BY-NC 4.0, with the chapter's link, and keep each section's link from its citation block. For a long chapter, translate a section at a time and offer to go on after each. The Rolling Edition MCP server's `read_in_my_language` prompt asks for the same.
