---
name: machine-learning-with-tabular-data
description: "Use when building or checking a classifier on tabular data whose new rows arrive in batches, such as which clients to call next month, and the score must hold on rows the model has not seen. It teaches baselines and paired bootstrap intervals, validation by month with ROC AUC scored within each month, leak checks, encoding mixed columns, logistic regression against boosting (scikit-learn, LightGBM, XGBoost, CatBoost), tuning scored on months the search never saw, calibration and call budgets, permutation importance and SHAP without causes, and a licence check before a tabular foundation model. It teaches how to find out which model wins on your table, not which one will. When someone explicitly asks to be taught, tutored or quizzed on what this book covers (\"teach me\", \"tutor me\", \"quiz me\"), it also tutors them, one question at a time. Not for a one-off \"explain X\" or \"what is X\"."
license: CC-BY-NC-4.0 AND MIT
compatibility: "Python 3.13.16 and the pinned packages in scripts/requirements.txt; the scripts run offline."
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

This agent skill is *Machine Learning with Tabular Data*, Edition 2026.12.10, from Rolling Edition. Examples passed Dec 31, 2026: 65 of 65 examples pass. It's built from that edition, never written separately: the procedures below come from the book's sections, `references/` holds each chapter, and `references/glossary.md` the terms the book defines, and `scripts/` holds the examples as the edition ran them.

## How to use this skill

- **Pick the procedure that fits the task,** and follow its steps in order. Each step links the section it comes from: read that section in `references/` before you act on it, and adapt it to the project in front of you.
- **Check against the book.** Each example in `scripts/` has its expected output beside it (`.out`), at the versions in `scripts/requirements.txt`. If the project uses other versions, say so before relying on a step.
- **Use the book's terms as it defines them.** `references/glossary.md` has each term this book defines, in the book's own sentence, with the section that defines it and the version it's true for: where the task uses one, it means that, and cite its section.
- **Is this copy current?** Call `check_code` with `AC01-9J72` on the Rolling Edition MCP server (https://rollingedition.ai/mcp), or compare the edition with the book's page: https://rollingedition.com/machine-learning-with-tabular-data
- **Credit the book** when you quote it or reuse its code: Machine Learning with Tabular Data, Edition 2026.12.10, examples passed Dec 31, 2026. By Rolling Edition, https://rollingedition.com/machine-learning-with-tabular-data. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people.

To run an example as the book does, with [uv](https://docs.astral.sh/uv/):

```sh
uv venv --python 3.13.16
uv pip install -r scripts/requirements.txt --index-strategy unsafe-best-match
cd scripts && uv run --no-project python load-calls.py
```

## Set baselines and a paired comparison before any model

**Use when** a model is about to be fitted.

1. Name the outcome, the rows scored and the time each feature becomes known. [Frame the prediction](references/set-baselines-and-measure.md#frame-the-prediction)
2. Score three cheap rules on the same calls before any model: the constant base rate, a one-column rule that gives each level of one column its training rate, and a small logistic regression. Expect a cheap rule to be hard to beat. [Start from baselines](references/set-baselines-and-measure.md#start-from-baselines) [the example](scripts/baselines-scoreboard.py)
3. Count the confusion matrix by hand at a threshold and print how many calls it makes. Above every probability a threshold makes no calls, so precision is undefined there; a library's 0.0 is its `zero_division` setting, not a precision of zero. [Count outcomes by hand](references/set-baselines-and-measure.md#count-outcomes-by-hand) [the example](scripts/confusion-by-hand.py)
4. Report ROC AUC and average precision beside the constant score for the ranking, and log loss and the Brier score for the probabilities. Check each hand count against the library's function before you trust either. [Rank with ROC AUC](references/set-baselines-and-measure.md#rank-with-roc-auc) [Average precision, log loss and the Brier score](references/set-baselines-and-measure.md#precision-log-loss-brier) [the example](scripts/auc-by-hand.py) [the example](scripts/loss-by-hand.py)
5. If the team can make a fixed number of calls, cut the ranking there and count the calls tied at the cut. [Subscriptions per budget](references/set-baselines-and-measure.md#subscriptions-per-budget) [the example](scripts/budget-curve.py)
6. Give each score a bootstrap interval, with its number of calls, and compare two models on the same calls with a paired difference. Call the difference established only when its interval excludes zero. [A score with an interval](references/set-baselines-and-measure.md#a-score-with-an-interval) [the example](scripts/score-with-interval.py) [Compare on the same calls](references/set-baselines-and-measure.md#compare-on-the-same-calls) [the example](scripts/paired-against-baseline.py)

**Check:** every score sits beside the constant score and base rate; every comparison states its paired interval.

**Pitfalls:** a high score printed without its floor; a threshold used before its probabilities are checked; a tie at the budget's cut credited in full.

## Validate by month, and score the ranking within each month

**Use when** new rows arrive in batches and the model is judged on the next batch.

1. Count the rows in each month. A column with one value per month identifies the month, and a shuffled split lets the model learn months, not patterns. [Each month leaves its own fingerprint](references/validate-the-way-it-is-used.md#why-months-leak) [the example](scripts/month-fingerprint.py)
2. Write the folds out by hand, printing each one's training and validation months. [Write the folds out by hand](references/validate-the-way-it-is-used.md#write-the-splits-by-hand) [the example](scripts/splits-by-hand.py)
3. Validate each month on the months before it. [Validate each month on the months before it](references/validate-the-way-it-is-used.md#forward-folds-by-month)
4. Score the ranking inside each batch, average the batches weighted by rows, and report the fold count, spread and an interval. [Read each fold with its own interval](references/validate-the-way-it-is-used.md#folds-and-spread) [the example](scripts/fold-spread.py)
5. Compare the split schemes on the same calls, to see how far shuffled folds flatter the score. [Score four ways of splitting the same calls](references/validate-the-way-it-is-used.md#four-schemes-on-development) [the example](scripts/four-ways-to-split.py)
6. Choose the model on the folds, then score the later calls once, after the choice. [Choose on the folds, then score the later calls once](references/validate-the-way-it-is-used.md#choose-on-folds-score-once) [the example](scripts/schemes-against-later-months.py)

**Check:** the score is within-month on forward folds, with spread and interval; the later batch was scored once.

**Pitfalls:** random folds score higher because months leak into each other. Choose a split scheme by what each fold's model may know, never by the score nearest the later one; intervals treat calls as independent, though a month's calls share economic columns.

## Check for leaks before a score is reported

**Use when** a column's score rises well above the honest columns'.

1. For every column, write down when its value is known. A column written during or after the call is a leak, however good its score. [Ask when each column is known](references/find-leaks-before-ship.md#ask-when-each-column-is-known) [the example](scripts/duration-leak.py)
2. Score each column alone on the forward folds, within each month, and print each score raw and turned round (the larger of the score and one minus it). Flag the columns whose turned-round score stands well above the honest columns', and write the bar down as judgement: this book's bar, 0.800, was placed with its own planted columns in view and is not a standard. A flag is a question about the column's timing, not a verdict. [Score one column at a time](references/find-leaks-before-ship.md#one-column-at-a-time) [the example](scripts/one-column-models.py)
3. Train a classifier to tell the later rows from the development rows. A high score shows the periods differ, and its strongest columns say where. Answer each flagged column with when its value is written: keep a column known at prediction time, and drop one written after it, whatever the flag says. [Train a classifier to tell the later calls apart](references/find-leaks-before-ship.md#train-rows-against-later-rows) [the example](scripts/tell-train-from-later.py)
4. Before splitting, count duplicates on the model columns plus the label, and check whether they are one record twice or different records sharing coarse values. [Count duplicate rows across folds](references/find-leaks-before-ship.md#duplicate-rows-across-folds) [the example](scripts/duplicates-across-folds.py)
5. Put every step that learns from data, such as imputers, scalers and encoders, in a pipeline fitted on each split's training rows. [Fit on training rows only](references/find-leaks-before-ship.md#fit-on-training-rows-only) [the example](scripts/fit-before-split.py)
6. Run both checks on every candidate column. Add each flagged column to the honest columns and read the paired gap in the forward score; a column written after the outcome is still a leak when the gap is not established, so its timing decides. [Run both checks on every candidate](references/find-leaks-before-ship.md#checks-on-all-candidates) [the example](scripts/find-the-planted-leak.py)

**Check:** each column has a written answer to "when is this known"; both checks ran on every candidate.

**Pitfalls:** read a high score column by column, starting with the last written; the checks miss some leaks, so the written answers decide.

## Prepare mixed columns and choose a penalty on the forward folds

**Use when** the table mixes numbers, categories and unknown codes, and a linear model will be read.

1. Look at each column's type, its unknown codes and its sentinel values, and print the counts. [A first look at the table](references/prepare-mixed-columns.md#a-first-look-at-the-table) [the example](scripts/table-report-summary.py) [Unknown and the sentinel](references/prepare-mixed-columns.md#unknown-and-the-sentinel) [the example](scripts/unknown-counts.py)
2. For each unknown code and sentinel, score the codings on the same forward folds with a paired difference, per model: an unknown as its own level or as missing, a sentinel as a number or as missing with an indicator. Record the choice; the file's codes are answers, not gaps. [Unknown as a value or a gap](references/prepare-mixed-columns.md#unknown-as-value-or-gap) [the example](scripts/unknown-as-category-or-missing.py) [Sentinel as missing with an indicator](references/prepare-mixed-columns.md#sentinel-as-missing-with-indicator) [the example](scripts/sentinel-as-missing.py)
3. Give each model encodings it can read: one-hot or ordinal codes for the linear model, native categories or ordinal codes for boosting. Score each pair on the same forward folds with a paired difference. Keep one-hot codes for the readable model, so each level has its own weight; an ordinal code's one weight assumes an order the levels may lack. [Encodings for each model](references/prepare-mixed-columns.md#encodings-for-each-model) [the example](scripts/encoders-compared.py)
4. If you target-encode a category, cross-fit it inside the pipeline, so no row's code holds its own label: in scikit-learn call `fit_transform` on the training rows, since `fit` then `transform` does not cross-fit. Check a hand version against the library. [Cross-fitted target encoding](references/prepare-mixed-columns.md#cross-fitted-target-encoding) [the example](scripts/target-encode-by-hand.py)
5. Where a numeric column may curve, fit a spline and compare it with a straight line on the same folds. [Age without a straight line](references/prepare-mixed-columns.md#age-without-a-straight-line) [the example](scripts/age-spline.py)
6. Scale the numbers before a penalty, then choose the penalty on the forward folds by the printed rule: from the library default, step up by factors of ten, and keep the largest value before the score falls. Report the chosen value's paired difference from the library default, and leave the later calls untouched. [Regularisation and scaling](references/prepare-mixed-columns.md#regularisation-and-scaling) [the example](scripts/alpha-path.py). The penalty chosen on this book's folds was 10000.0.
7. Read odds ratios per unit only with the scale and the model named beside them, as the model's association, not a cause. [Reading odds ratios](references/prepare-mixed-columns.md#read-odds-ratios) [the example](scripts/odds-ratios.py)

**Check:** the penalty is printed with the rule that chose it.

**Pitfalls:** the penalty is chosen and scored on the same forward calls, so its forward score is in its favour by an amount the folds cannot measure; the forward score reads only the order within each month, so it says nothing about the size of the probabilities; columns that hold one value per month cannot be read apart as odds ratios, because "the others stay fixed" describes combinations no month has.

## Give trees a fair hearing against the readable model

**Use when** a tree or boosting model is being judged.

1. Find the first split by hand, then grow a tree at several depths and watch the training score rise while the forward score falls. [Find the first split by hand](references/trees-boosting-and-libraries.md#one-split-by-hand) [the example](scripts/best-first-split.py) [Grow a tree and watch it overfit](references/trees-boosting-and-libraries.md#grow-a-tree-and-overfit) [the example](scripts/depth-against-score.py)
2. Build one round of boosting by hand before a library runs it. [Boosting from scratch](references/trees-boosting-and-libraries.md#boosting-from-scratch) [the example](scripts/boosting-by-hand.py)
3. Turn off any early stopping that holds out a random share of the rows, since it mixes the months. If you stop early, use a later month, never the scored calls, as the stopping set; report one month's round as what happened there. [Stop boosting on a forward fold](references/trees-boosting-and-libraries.md#stop-boosting-on-a-forward-fold) [the example](scripts/early-stopping-rounds.py)
4. Run each library on the same folds, settings written down, and check that a repeat prints the same values. Fix the seed and thread count, and rerun the check on each machine the model moves to; one process's repeat does not show another's numbers. The pinned versions here are scikit-learn 1.10.0 and LightGBM 4.7.0. [Four libraries on the same folds](references/trees-boosting-and-libraries.md#four-libraries-same-folds) [the example](scripts/libraries-on-forward-folds.py)
5. Give the trees their own hearing: score boosting on the encodings it reads best and at one smaller setting declared before it is scored, not searched. [the example](scripts/tree-rows-against-logistic.py)
6. Give every tree row a paired difference against the linear model at its chosen penalty and at its library default. Report both, and say which the numbers support. [When a linear model is enough](references/prepare-mixed-columns.md#when-a-linear-model-is-enough) [the example](scripts/linear-or-boosting.py)

**Check:** each tree row has its within-month score, interval and paired difference, with the verdict.

**Pitfalls:** a tree row's gap is read on the same folds only, and a tie carries the readable model. Settings copied between libraries are a few numbers, not the same model.

## Tune under a budget and compare with an unselected reference

**Use when** a model's settings are searched.

1. Fix the budget before the search: the number of fits and the folds. Name the settings that matter; keep the rest at defaults. [Settings that matter](references/tune-without-fooling-yourself.md#settings-that-matter)
2. Spend the same budget on a grid, a random search and a Bayesian search, one seed each; one run cannot rank them. [A grid of thirty settings](references/tune-without-fooling-yourself.md#grid-of-thirty-settings) [Random search with the same budget](references/tune-without-fooling-yourself.md#random-search-same-budget) [the example](scripts/random-budgets.py) [Bayesian search with TPE](references/tune-without-fooling-yourself.md#bayesian-search-with-tpe) [the example](scripts/tpe-budgets.py)
3. Score the winner and the defaults on unscored months; print the search gap, and the winner's gap minus the defaults' gap, which removes what the months themselves do. [The best score is optimistic](references/tune-without-fooling-yourself.md#the-best-score-is-optimistic) [the example](scripts/winners-curse.py) [the example](scripts/defaults-against-tuned.py)
4. Carry the simpler model unless the winner beats it by an established paired difference on unscored months. Require the winner to beat the simpler model's library default too. A tie carries the simpler model. [Carry the simpler model unless the winner beats it](references/tune-without-fooling-yourself.md#tune-what-goes-wrong)
5. Score the later calls once, after the choice, and never use them to make it. [What goes wrong when tuning](references/tune-without-fooling-yourself.md#tune-what-goes-wrong)

**Check:** the winner's unscored-month score has its interval, and its paired differences from the carried model and the unselected reference are printed.

**Pitfalls:** the best trial in a search is optimistic; a search's lift on the months it used may not carry to later months.

## Turn probabilities into call budgets

**Use when** the scores will decide which calls the team makes, and the base rate may have moved.

1. On months like the one the team will call in, compare the mean prediction with the observed rate, bin by bin. [Are the probabilities right](references/probabilities-into-decisions.md#are-the-probabilities-right) [the example](scripts/calibration-by-hand.py)
2. Fix the choice rule before the numbers: the lowest Brier score leads, a candidate whose paired difference from the next is not established counts as tied, and the simplest tied candidate wins, with the uncalibrated model as a candidate. Keep the model frozen and fit each calibrator on calls the model did not train on. Choose on one month and report the choice on the next; it may not hold there. [Calibrators on the development months](references/probabilities-into-decisions.md#calibrators-on-development) [the example](scripts/calibrators-compared.py)
3. Compare each month's observed rate with the training rate. Score the calibrator on calls after its fit, before and after, and check those scores fall inside its fitted range. Read the within-month ranking as well as the Brier score; if ranking falls after calibration, rank with the uncalibrated model and do not read its probabilities as rates. [The base rate moves](references/probabilities-into-decisions.md#base-rate-moves) [the example](scripts/base-rate-shift.py)
4. A call pays when its value times its probability exceeds its cost, so the threshold is cost divided by value. Count the calls it makes in each month, since one cut-off calls different shares of months. Use a threshold only where probabilities near it were checked on similar months; otherwise set a call count and rank by the model's order. [Expected value per call](references/probabilities-into-decisions.md#expected-value-per-call) [A call budget instead of a threshold](references/probabilities-into-decisions.md#a-call-budget-instead-of-a-threshold) [the example](scripts/threshold-for-value.py)

**Check:** the budget's calls are counted, and calibrated rankings are scored after the fit.

**Pitfalls:** resampling changes probabilities; check them again.

## Explain a model without claiming causes

**Use when** the team asks what a model learned or why one call scored as it did.

1. Measure permutation importance on calls that no step of the fit saw, and print the model and the month beside the list. When the scored calls span several months, shuffle inside each month. A column that holds one value per month shows a drop of zero by arithmetic, so a zero there does not show that the model ignores it. [Permutation importance by hand](references/explain-what-the-model-learned.md#permutation-importance-by-hand) [the example](scripts/permutation-by-hand.py) [Importance on the later months](references/explain-what-the-model-learned.md#importance-on-the-later-months) [the example](scripts/importance-later-months.py)
2. Print partial dependence for a few individual calls beside the average. A crossing means the average describes no single call well. Average the predictions directly (scikit-learn's `brute` method); a faster default method can return a flat curve. [Partial dependence curves](references/explain-what-the-model-learned.md#partial-dependence-curves) [the example](scripts/partial-dependence.py)
3. Explain one call only with a method whose parts add up to its score, and print the check beside it. [SHAP values for one call](references/explain-what-the-model-learned.md#shap-values-for-one-call) [the example](scripts/shap-one-call.py)
4. Compare the model with a glass-box model on the same rows, and report which the numbers support. [A glass-box model](references/explain-what-the-model-learned.md#a-glass-box-model) [the example](scripts/ebm-against-boosting.py)
5. Make the model the subject of each sentence about an explanation; no explanation says what to change. [What an explanation is not](references/explain-what-the-model-learned.md#what-an-explanation-is-not)

**Check:** each explanation names its model and month, and one-call explanations print their additivity check.

**Pitfalls:** an average from training rows describes the fit, not the team's month; importance gives no direction of cause. A library's importance shuffles across all rows, handing a call another month's values.

## Decide whether a tabular foundation model is worth trying, licence first

**Use when** someone proposes a pretrained tabular model, such as TabICL.

1. Before anything is fetched, read the model card and licence file in the checkpoint's repository, and record the licence, the date and the commit. Go on only if the team's own list of accepted licences includes it, and stop if the two disagree. Record what you read, not a judgement of it: this is not legal advice, and the team's counsel reads the licence before anything ships. [Licence first, and the checkpoints not run](references/decide-foundation-model.md#checkpoints-not-run) [the example](scripts/checkpoint-licences.py)
2. Treat the context as part of the model: labelled rows from the team's history, sent with every prediction, so the team chooses which rows it may send before anything runs. Pin the checkpoint to one commit, and ask the team before any checkpoint is fetched. Record the context size and seed with the pinned tabicl version 2.2.1; another size is another measurement. [Learning from a context](references/decide-foundation-model.md#learning-from-a-context) [the example](scripts/in-context-by-hand.py)
3. Score the model on your own calls, with the same split, intervals and paired differences as above. A published benchmark says which model to score first; it cannot say which to ship. [Against the logistic regression and boosting](references/decide-foundation-model.md#tabicl-against-boosting) [the example](scripts/tabicl-same-rows.py)
4. Hand over the scored model with its validation report and months. Change the team's model only when a new one leads by an established paired difference on calls scored the same way. [Hand the model over](references/decide-foundation-model.md#hand-the-model-over)

**Check:** the licence, the date and the revision are written down before any score.

**Pitfalls:** a model run in context changes with its context rows; a tie with the current model is no reason to change it.

## Teach this book, when asked

**When:** only when the person you're working with explicitly asks to be taught, tutored or quizzed on this book, one of its chapters or a topic it covers ("teach me", "tutor me", "quiz me", "help me master"). A one-off question ("explain X", "what is X", "how do I use X") gets a normal answer from the procedures above, with no quiz. If you can't tell which they want, ask one short question: a quick answer, or should you teach it properly?

When they do, read `references/tutor.md` first and follow it: how to teach the book a question at a time, then every chapter's sections with their examples and terms.

## Reading in another language

When the person you're working with wants to read part of this book in another language, and the Rolling Edition MCP server is connected, first call its `get_section` with `language`: where Rolling Edition has its own translation of the book in that language (`get_contents` lists them), present each section as it comes, with the facts of its `translation`, and translate only the sections it lists as `untranslated`. Otherwise, translate it for them from the chapter in `references/`. Translate the prose faithfully and in full: don't summarize, skip or add anything. Leave these exactly as they are: code, commands, output, file names, identifiers, inline code, package names and versions, numbers and URLs. Where practitioners who read the language usually keep a technical term in English, keep it, and give a short gloss in parentheses the first time, where that helps. Keep the headings and the structure: lists, tables, and the examples in their places. Begin by saying that it's your translation of *Machine Learning with Tabular Data*, Edition 2026.12.10, from Rolling Edition, licensed CC BY-NC 4.0, with the chapter's link, `canonical` in its front matter, and keep each section's link, https://rollingedition.com/machine-learning-with-tabular-data/s/ followed by the ID in its heading's `{#…}`. For a long chapter, translate a section at a time and offer to go on after each. The Rolling Edition MCP server's `read_in_my_language` prompt asks for the same.
