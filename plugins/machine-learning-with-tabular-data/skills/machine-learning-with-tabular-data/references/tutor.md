---
title: "Tutor"
book: "Machine Learning with Tabular Data"
edition: "2026.12.10"
---

# Teaching *Machine Learning with Tabular Data*

How to teach *Machine Learning with Tabular Data*, Edition 2026.12.10, when someone asks to be taught, tutored or quizzed on it, as "Teach this book, when asked" in `SKILL.md` says, then every chapter's sections. The method is adapted from Jane Street's socratic-tutor skill, under MIT: `LICENSE.md` keeps its notice.

## How to teach it

**The topics** are the book's chapters, in order:

1. [Rank next month's calls](rank-next-months-calls.md)
2. [Set baselines and measure them](set-baselines-and-measure.md)
3. [Validate the way the model will be used](validate-the-way-it-is-used.md)
4. [Find leaks before they ship](find-leaks-before-ship.md)
5. [Prepare mixed columns for a model you can read](prepare-mixed-columns.md)
6. [Grow trees, boost them, and choose a library](trees-boosting-and-libraries.md)
7. [Tune without fooling yourself](tune-without-fooling-yourself.md)
8. [Turn probabilities into decisions](probabilities-into-decisions.md)
9. [Explain what the model learned](explain-what-the-model-learned.md)
10. [Decide whether a foundation model is worth it](decide-foundation-model.md)

For the whole book, show every chapter on the map, and teach one chapter at a time, its sections as its topics. For one chapter, its sections are the topics; for a topic the book covers, the sections that teach it. Keep 4 to 10 topics at a time, joining short sections that follow each other. "The book's sections", below, lists each chapter's sections, with the examples each one runs and the terms it defines.

**Start**

1. Read each section before you ask about it. Judge every answer against the book: the section's text, the term's definition in `glossary.md`, beside this file, and the output its example recorded, never your memory of a library, which may be another version than this edition's.
2. Say you'll start with a few questions, one at a time, to see what they already know. Ask 3 to 5, from easy to hard, across the topics. Teach nothing until they've answered.
3. Show the map and propose where to start. They can choose another place.

Teach in the language they write in. Where they want a section in that language, see "Reading in another language" in `SKILL.md`.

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
- Where a topic's section has an example, ask what its script in `scripts/` will print, or what will change if they change one line. Then have them run it, as `SKILL.md` shows, and compare with its `.out` file. Check the output they got, not their account of it.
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

**The final exam.** When every topic is at the target level, 4 unless they asked for 5, give a mixed exam: one question for each topic, then one problem that needs several of them together, a task one of the procedures in `SKILL.md` covers, set somewhere the book doesn't go. If they pass, show the final map and their weakest areas. If not, go back to teaching.

After the exam, tell them once that each chapter's page on rollingedition.com ends with exercises from its examples (a chapter's page is the `canonical` link in its front matter, beside this file), and that with Rolling Edition Labs, Submit checks an answer by running it at this edition's pinned versions. Say it plainly, and never make the tutoring wait for it: everything here is free.

**What they can say at any time**

- "show progress": the map.
- "harder" or "easier": change the difficulty.
- "just tell me": answer the current question directly, for that question only. Not for graded work: for an exercise, a quiz or an assignment, point them to its section and help them reason it through.
- "save state": a short block they can paste into a new session, with the book, Edition 2026.12.10 and its code `AC01-9J72`, the map's levels, the misconceptions you've seen, and what's been covered.
- "resume from:" with a saved block: restore it and go on. If it's from another edition, say so, and ask again about the topics whose sections changed: https://rollingedition.com/machine-learning-with-tabular-data/changes lists them.

## The book's sections

Each chapter of Edition 2026.12.10 and its sections, in order, with the examples each section runs and the terms it defines. Each section links to its place in the chapter beside this file, and each script is in `scripts/`. Read a section before you ask about it.

### 1. Rank next month's calls

[The chapter](rank-next-months-calls.md).

- [The campaign and its calls](rank-next-months-calls.md#the-campaign-and-its-calls).
- [Look at the calls](rank-next-months-calls.md#look-at-the-calls). Runs `scripts/load-calls.py`. Defines: base rate, categorical column, classification, feature, label, supervised learning.
- [Rebuild the months from row order](rank-next-months-calls.md#rebuild-months-from-row-order). Runs `scripts/rebuild-months.py`.
- [Drop duration](rank-next-months-calls.md#drop-duration).
- [Score the next months](rank-next-months-calls.md#score-the-next-months). Runs `scripts/first-model-next-months.py`. Defines: held-out set.
- [Call the top tenth](rank-next-months-calls.md#call-the-top-tenth). Runs `scripts/top-tenth-calls.py`. Defines: precision.
- [Gains against random](rank-next-months-calls.md#gains-against-random). Runs `scripts/rough-gains-curve.py`. Defines: gains curve.
- [Predicted and observed rate](rank-next-months-calls.md#predicted-and-observed-rate). Runs `scripts/predicted-against-observed.py`.
- [What goes wrong in this version](rank-next-months-calls.md#rank-calls-what-goes-wrong).

### 2. Set baselines and measure them

[The chapter](set-baselines-and-measure.md).

- [Frame the prediction](set-baselines-and-measure.md#frame-the-prediction). Defines: prediction time.
- [Start from baselines](set-baselines-and-measure.md#start-from-baselines). Runs `scripts/baselines-scoreboard.py`. Defines: baseline.
- [Count outcomes by hand](set-baselines-and-measure.md#count-outcomes-by-hand). Runs `scripts/confusion-by-hand.py`. Defines: confusion matrix, recall.
- [Rank with ROC AUC](set-baselines-and-measure.md#rank-with-roc-auc). Runs `scripts/auc-by-hand.py`. Defines: average precision, ROC AUC.
- [Average precision, log loss and the Brier score](set-baselines-and-measure.md#precision-log-loss-brier). Runs `scripts/loss-by-hand.py`. Defines: Brier score, log loss.
- [Subscriptions per budget](set-baselines-and-measure.md#subscriptions-per-budget). Runs `scripts/budget-curve.py`. Defines: call budget, lift.
- [A score with an interval](set-baselines-and-measure.md#a-score-with-an-interval). Runs `scripts/score-with-interval.py`. Defines: bootstrap interval.
- [Compare on the same calls](set-baselines-and-measure.md#compare-on-the-same-calls). Runs `scripts/paired-against-baseline.py`. Defines: paired comparison.
- [What goes wrong](set-baselines-and-measure.md#baselines-what-goes-wrong).

### 3. Validate the way the model will be used

[The chapter](validate-the-way-it-is-used.md).

- [Random folds score higher](validate-the-way-it-is-used.md#random-folds). Defines: cross-validation, stratified folds, training set, validation set.
- [Each month leaves its own fingerprint](validate-the-way-it-is-used.md#why-months-leak). Runs `scripts/month-fingerprint.py`. Defines: distribution shift.
- [Validate each month on the months before it](validate-the-way-it-is-used.md#forward-folds-by-month). Defines: forward folds, forward score, within-month ROC AUC.
- [Write the folds out by hand](validate-the-way-it-is-used.md#write-the-splits-by-hand). Runs `scripts/splits-by-hand.py`.
- [Score four ways of splitting the same calls](validate-the-way-it-is-used.md#four-schemes-on-development). Runs `scripts/four-ways-to-split.py`. Defines: within-fold ROC AUC.
- [Read each fold with its own interval](validate-the-way-it-is-used.md#folds-and-spread). Runs `scripts/fold-spread.py`.
- [Choose on the folds, then score the later calls once](validate-the-way-it-is-used.md#choose-on-folds-score-once). Runs `scripts/schemes-against-later-months.py`.
- [What goes wrong when validating](validate-the-way-it-is-used.md#validate-what-goes-wrong).

### 4. Find leaks before they ship

[The chapter](find-leaks-before-ship.md).

- [Ask when each column is known](find-leaks-before-ship.md#ask-when-each-column-is-known). Runs `scripts/duration-leak.py`. Defines: leakage, target leakage.
- [Fit on training rows only](find-leaks-before-ship.md#fit-on-training-rows-only). Runs `scripts/fit-before-split.py`. Defines: pipeline.
- [Count duplicate rows across folds](find-leaks-before-ship.md#duplicate-rows-across-folds). Runs `scripts/duplicates-across-folds.py`.
- [Score one column at a time](find-leaks-before-ship.md#one-column-at-a-time). Runs `scripts/one-column-models.py`.
- [Treat a too-good score as a question](find-leaks-before-ship.md#a-too-good-score).
- [The three planted columns](find-leaks-before-ship.md#planted-leaks).
- [Train a classifier to tell the later calls apart](find-leaks-before-ship.md#train-rows-against-later-rows). Runs `scripts/tell-train-from-later.py`. Defines: adversarial validation.
- [Run both checks on every candidate](find-leaks-before-ship.md#checks-on-all-candidates). Runs `scripts/find-the-planted-leak.py`.
- [What the checks miss, and what we decided](find-leaks-before-ship.md#leaks-what-goes-wrong).

### 5. Prepare mixed columns for a model you can read

[The chapter](prepare-mixed-columns.md).

- [A first look at the table](prepare-mixed-columns.md#a-first-look-at-the-table). Runs `scripts/table-report-summary.py`, `scripts/string-columns.py`.
- [A linear model you can read](prepare-mixed-columns.md#a-linear-model-you-can-read). Runs `scripts/logistic-by-hand.py`. Defines: gradient descent, logistic regression.
- [Regularisation and scaling](prepare-mixed-columns.md#regularisation-and-scaling). Runs `scripts/alpha-path.py`. Defines: regularisation.
- [Encodings for each model](prepare-mixed-columns.md#encodings-for-each-model). Runs `scripts/encoders-compared.py`. Defines: one-hot encoding, ordinal encoding.
- [Unknown and the sentinel](prepare-mixed-columns.md#unknown-and-the-sentinel). Runs `scripts/unknown-counts.py`. Defines: missing value, sentinel value.
- [Unknown as a value or a gap](prepare-mixed-columns.md#unknown-as-value-or-gap). Runs `scripts/unknown-as-category-or-missing.py`.
- [Sentinel as missing with an indicator](prepare-mixed-columns.md#sentinel-as-missing-with-indicator). Runs `scripts/sentinel-as-missing.py`.
- [Age without a straight line](prepare-mixed-columns.md#age-without-a-straight-line). Runs `scripts/age-spline.py`. Defines: spline.
- [Reading odds ratios](prepare-mixed-columns.md#read-odds-ratios). Runs `scripts/odds-ratios.py`. Defines: odds ratio.
- [Cross-fitted target encoding](prepare-mixed-columns.md#cross-fitted-target-encoding). Runs `scripts/target-encode-by-hand.py`. Defines: target encoding.
- [What the table vectorizer selects](prepare-mixed-columns.md#what-the-table-vectorizer-chooses). Runs `scripts/table-vectorizer-choices.py`.
- [When a linear model is enough](prepare-mixed-columns.md#when-a-linear-model-is-enough). Runs `scripts/linear-or-boosting.py`.
- [What goes wrong, and what we decided](prepare-mixed-columns.md#columns-what-goes-wrong).

### 6. Grow trees, boost them, and choose a library

[The chapter](trees-boosting-and-libraries.md).

- [Find the first split by hand](trees-boosting-and-libraries.md#one-split-by-hand). Runs `scripts/best-first-split.py`. Defines: decision tree.
- [Grow a tree and watch it overfit](trees-boosting-and-libraries.md#grow-a-tree-and-overfit). Runs `scripts/depth-against-score.py`. Defines: overfitting.
- [Forests and native categories](trees-boosting-and-libraries.md#forests-and-native-categories). Runs `scripts/forest-on-ordinal-codes.py`. Defines: random forest.
- [Boosting from scratch](trees-boosting-and-libraries.md#boosting-from-scratch). Runs `scripts/boosting-by-hand.py`. Defines: gradient boosting, histogram binning, learning rate.
- [Stop boosting on a forward fold](trees-boosting-and-libraries.md#stop-boosting-on-a-forward-fold). Runs `scripts/early-stopping-rounds.py`. Defines: early stopping.
- [Four libraries on the same folds](trees-boosting-and-libraries.md#four-libraries-same-folds). Runs `scripts/libraries-on-forward-folds.py`, `scripts/tree-rows-against-logistic.py`.
- [CatBoost and the months it had not seen](trees-boosting-and-libraries.md#catboost-on-fewer-rounds). Runs `scripts/catboost-forward-folds.py`.
- [Same output on every run](trees-boosting-and-libraries.md#same-output-on-every-run). Runs `scripts/threads-and-repeatability.py`.
- [What goes wrong, and the decisions made](trees-boosting-and-libraries.md#trees-what-goes-wrong).

### 7. Tune without fooling yourself

[The chapter](tune-without-fooling-yourself.md).

- [Settings that matter](tune-without-fooling-yourself.md#settings-that-matter). Defines: hyperparameter, search space.
- [A grid of thirty settings](tune-without-fooling-yourself.md#grid-of-thirty-settings). Runs `scripts/grid-budgets.py`.
- [Random search with the same budget](tune-without-fooling-yourself.md#random-search-same-budget). Runs `scripts/random-budgets.py`. Defines: random search.
- [Bayesian search with TPE](tune-without-fooling-yourself.md#bayesian-search-with-tpe). Runs `scripts/tpe-budgets.py`. Defines: TPE.
- [The best score is optimistic](tune-without-fooling-yourself.md#the-best-score-is-optimistic). Runs `scripts/winners-curse.py`. Defines: winner's curse.
- [What tuning buys](tune-without-fooling-yourself.md#what-tuning-buys). Runs `scripts/defaults-against-tuned.py`.
- [What goes wrong when tuning](tune-without-fooling-yourself.md#tune-what-goes-wrong).

### 8. Turn probabilities into decisions

[The chapter](probabilities-into-decisions.md).

- [Are the probabilities right](probabilities-into-decisions.md#are-the-probabilities-right). Runs `scripts/calibration-by-hand.py`. Defines: calibrated.
- [Calibrators on the development months](probabilities-into-decisions.md#calibrators-on-development). Runs `scripts/calibrators-compared.py`. Defines: calibrator, isotonic method, sigmoid method, temperature scaling.
- [The base rate moves](probabilities-into-decisions.md#base-rate-moves). Runs `scripts/base-rate-shift.py`.
- [Expected value per call](probabilities-into-decisions.md#expected-value-per-call). Runs `scripts/threshold-for-value.py`. Defines: expected value.
- [A call budget instead of a threshold](probabilities-into-decisions.md#a-call-budget-instead-of-a-threshold).
- [Resampling and the probabilities](probabilities-into-decisions.md#imbalance-and-resampling). Runs `scripts/resampling-and-probabilities.py`. Defines: class imbalance, class weights, SMOTENC.
- [What goes wrong, and the decisions made](probabilities-into-decisions.md#decisions-what-goes-wrong).

### 9. Explain what the model learned

[The chapter](explain-what-the-model-learned.md).

- [Permutation importance by hand](explain-what-the-model-learned.md#permutation-importance-by-hand). Runs `scripts/permutation-by-hand.py`. Defines: permutation importance.
- [Importance on the later months](explain-what-the-model-learned.md#importance-on-the-later-months). Runs `scripts/importance-later-months.py`.
- [Partial dependence curves](explain-what-the-model-learned.md#partial-dependence-curves). Runs `scripts/partial-dependence.py`. Defines: partial dependence.
- [SHAP values for one call](explain-what-the-model-learned.md#shap-values-for-one-call). Runs `scripts/shap-one-call.py`. Defines: SHAP value.
- [A glass-box model](explain-what-the-model-learned.md#a-glass-box-model). Runs `scripts/ebm-against-boosting.py`. Defines: glass-box model.
- [What an explanation is not](explain-what-the-model-learned.md#what-an-explanation-is-not).
- [What goes wrong, and the decisions made](explain-what-the-model-learned.md#explain-what-goes-wrong).

### 10. Decide whether a foundation model is worth it

[The chapter](decide-foundation-model.md).

- [Learning from a context](decide-foundation-model.md#learning-from-a-context). Runs `scripts/in-context-by-hand.py`. Defines: context size, in-context learning, tabular foundation model.
- [Licence first, and the checkpoints not run](decide-foundation-model.md#checkpoints-not-run). Runs `scripts/checkpoint-licences.py`.
- [Against the logistic regression and boosting](decide-foundation-model.md#tabicl-against-boosting). Runs `scripts/tabicl-same-rows.py`, `scripts/tabicl-live-small.py`.
- [When deep learning helps, as its authors report it](decide-foundation-model.md#when-deep-learning-helps).
- [Hand the model over](decide-foundation-model.md#hand-the-model-over).
- [What goes wrong, and the decisions made](decide-foundation-model.md#foundation-what-goes-wrong).
