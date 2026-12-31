---
title: "Glossary"
book: "Machine Learning with Tabular Data"
edition: "2026.12.10"
canonical: "https://rollingedition.com/machine-learning-with-tabular-data/glossary"
---

# Glossary of *Machine Learning with Tabular Data*

The 72 terms this book defines, as Edition 2026.12.10 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/machine-learning-with-tabular-data/glossary

## adversarial validation

Adversarial validation trains a classifier to tell training rows from later rows; if it can, the two differ, and its strongest columns say where.

- Defined in: [Train a classifier to tell the later calls apart](find-leaks-before-ship.md#train-rows-against-later-rows)
- Address: https://rollingedition.com/concepts/model-evaluation/adversarial-validation

## average precision

Average precision goes down the list and, at each subscriber it reaches, takes the share of subscribers among the calls so far, then averages those shares over the subscribers; calls that share a score are reached together.

- True for: scikit-learn 1.10.0
- Contrasts with: ROC AUC
- Computed from: precision
- Implemented by: scikit-learn 1.10.0
- Defined in: [Rank with ROC AUC](set-baselines-and-measure.md#rank-with-roc-auc)
- Address: https://rollingedition.com/concepts/model-evaluation/average-precision

## base rate

The base rate is the share of calls in a named set whose client subscribed.

- Measured from: label
- Defined in: [Look at the calls](rank-next-months-calls.md#look-at-the-calls)
- Address: https://rollingedition.com/concepts/supervised-learning/base-rate

## baseline

A baseline is a rule or a simple model, scored on the same calls, that a model must beat to be worth its cost.

- Close to: https://rollingedition.com/concepts/time-series-forecasting/baseline
- Defined in: [Start from baselines](set-baselines-and-measure.md#start-from-baselines)
- Address: https://rollingedition.com/concepts/supervised-learning/baseline

## bootstrap interval

A bootstrap interval resamples the scored calls with replacement 2,000 times, recomputes the score each time, and keeps the middle 95% of the results.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/bootstrap
- Close to: https://rollingedition.com/concepts/artificial-intelligence/percentile-bootstrap
- Close to: https://rollingedition.com/concepts/prompt-engineering/bootstrap-interval
- Comes before: paired comparison
- Defined in: [A score with an interval](set-baselines-and-measure.md#a-score-with-an-interval)
- Address: https://rollingedition.com/concepts/model-evaluation/bootstrap-interval

## Brier score

The Brier score is the mean squared difference between the predicted probability and the outcome, 0 or 1.

- Measured from: label
- Contrasts with: ROC AUC
- Implemented by: scikit-learn 1.10.0
- Defined in: [Average precision, log loss and the Brier score](set-baselines-and-measure.md#precision-log-loss-brier)
- Address: https://rollingedition.com/concepts/model-evaluation/brier-score

## calibrated

A model is calibrated when, among the calls it gives a probability p, the share that subscribe is close to p.

- Also: calibration
- The same as: https://rollingedition.com/concepts/artificial-intelligence/calibrated
- Measured from: log loss
- Measured from: Brier score
- Comes before: calibrator
- Defined in: [Are the probabilities right](probabilities-into-decisions.md#are-the-probabilities-right)
- Address: https://rollingedition.com/concepts/model-evaluation/calibrated

## calibrator

A calibrator is a small second step that takes a model's probability and returns a corrected one, and it is fitted on calls that the model did not train on, so that its corrections reflect how the model errs on calls it has not seen.

- Implemented by: scikit-learn 1.10.0
- Defined in: [Calibrators on the development months](probabilities-into-decisions.md#calibrators-on-development)
- Address: https://rollingedition.com/concepts/model-evaluation/calibrator

## call budget

A call budget is the share of calls the team will make, taken from the top of the ranking.

- Comes before: lift
- Defined in: [Subscriptions per budget](set-baselines-and-measure.md#subscriptions-per-budget)
- Address: https://rollingedition.com/concepts/model-evaluation/call-budget

## categorical column

A categorical column holds labels from a fixed set, such as a job title, rather than quantities.

- A kind of: feature
- Defined in: [Look at the calls](rank-next-months-calls.md#look-at-the-calls)
- Address: https://rollingedition.com/concepts/feature-engineering/categorical-column

## class imbalance

Class imbalance is a label whose classes are far from equal in number.

- Measured from: label
- Comes before: class weights
- Comes before: SMOTENC
- Defined in: [Resampling and the probabilities](probabilities-into-decisions.md#imbalance-and-resampling)
- Address: https://rollingedition.com/concepts/supervised-learning/class-imbalance

## class weights

Class weights tell the fit to count each subscriber more heavily in the loss.

- Defined in: [Resampling and the probabilities](probabilities-into-decisions.md#imbalance-and-resampling)
- Address: https://rollingedition.com/concepts/supervised-learning/class-weights

## classification

a kind of supervised learning whose label is one of a fixed set of classes

- A kind of: supervised learning
- Defined in: [Look at the calls](rank-next-months-calls.md#look-at-the-calls)
- Address: https://rollingedition.com/concepts/supervised-learning/classification

## confusion matrix

A confusion matrix counts the calls in each pairing of what the model decided and what happened.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/confusion-matrix
- Measured from: label
- Defined in: [Count outcomes by hand](set-baselines-and-measure.md#count-outcomes-by-hand)
- Address: https://rollingedition.com/concepts/model-evaluation/confusion-matrix

## context size

The context size is the number of labelled rows that the model reads with each prediction

- Defined in: [Learning from a context](decide-foundation-model.md#learning-from-a-context)
- Address: https://rollingedition.com/concepts/supervised-learning/context-size

## cross-validation

Cross-validation scores a model on several splits of the same calls, scoring each validated call in exactly one split, and reads the scores together.

- The same as: https://rollingedition.com/concepts/search-and-recommendation/cross-validation
- Defined in: [Random folds score higher](validate-the-way-it-is-used.md#random-folds)
- Address: https://rollingedition.com/concepts/model-evaluation/cross-validation

## decision tree

A decision tree predicts by asking a sequence of questions, each about one column, and each a split of the rows at one cut.

- Part of: random forest
- Part of: gradient boosting
- Contrasts with: logistic regression
- Implemented by: scikit-learn 1.10.0
- Defined in: [Find the first split by hand](trees-boosting-and-libraries.md#one-split-by-hand)
- Address: https://rollingedition.com/concepts/supervised-learning/decision-tree

## distribution shift

Distribution shift is a change between the rows a model learns from and the rows it is used on, in how the columns or the outcome are spread, or how the outcome depends on the columns.

- Measured from: adversarial validation
- Defined in: [Each month leaves its own fingerprint](validate-the-way-it-is-used.md#why-months-leak)
- Address: https://rollingedition.com/concepts/model-evaluation/distribution-shift

## early stopping

Early stopping ends boosting at the round where the score on a set aside for it stopped improving.

- Close to: https://rollingedition.com/concepts/deep-learning/early-stopping
- The same as: https://rollingedition.com/concepts/search-and-recommendation/early-stopping
- Defined in: [Stop boosting on a forward fold](trees-boosting-and-libraries.md#stop-boosting-on-a-forward-fold)
- Address: https://rollingedition.com/concepts/supervised-learning/early-stopping

## expected value

The expected value of a call is the value of a subscription times its probability, minus the cost of the call.

- Defined in: [Expected value per call](probabilities-into-decisions.md#expected-value-per-call)
- Address: https://rollingedition.com/concepts/model-evaluation/expected-value

## feature

A feature is a column the model may read when it makes a prediction.

- Also: features
- Close to: https://rollingedition.com/concepts/search-and-recommendation/feature
- Comes before: supervised learning
- Comes before: prediction time
- Defined in: [Look at the calls](rank-next-months-calls.md#look-at-the-calls)
- Address: https://rollingedition.com/concepts/feature-engineering/feature

## forward folds

Forward folds validate each month on a model trained only on the months before it.

- A kind of: cross-validation
- Defined in: [Validate each month on the months before it](validate-the-way-it-is-used.md#forward-folds-by-month)
- Address: https://rollingedition.com/concepts/model-evaluation/forward-folds

## forward score

The book's forward score is the within-month ROC AUC on the forward folds, and the rest of the book calls it that.

- Computed from: within-month ROC AUC
- Computed from: forward folds
- Defined in: [Validate each month on the months before it](validate-the-way-it-is-used.md#forward-folds-by-month)
- Address: https://rollingedition.com/concepts/model-evaluation/forward-score

## gains curve

A gains curve plots, against the share of the list called from the top, the share of all subscriptions found by that point

- Computed from: recall
- Computed from: call budget
- Defined in: [Gains against random](rank-next-months-calls.md#gains-against-random)
- Address: https://rollingedition.com/concepts/model-evaluation/gains-curve

## glass-box model

A glass-box model is one that a person can read directly, from the model itself.

- Kinds: logistic regression
- Contrasts with: gradient boosting
- Implemented by: interpret-core 0.7.8
- Defined in: [A glass-box model](explain-what-the-model-learned.md#a-glass-box-model)
- Address: https://rollingedition.com/concepts/supervised-learning/glass-box-model

## gradient boosting

Gradient boosting corrects a flat prediction by adding small trees one after another, each fitted to the gradient of the loss of the model so far.

- The same as: https://rollingedition.com/concepts/search-and-recommendation/gradient-boosted-trees
- Implemented by: scikit-learn 1.10.0
- Implemented by: lightgbm 4.7.0
- Implemented by: xgboost-cpu 3.5.0
- Implemented by: catboost 1.2.10
- Comes before: early stopping
- Comes before: https://rollingedition.com/concepts/search-and-recommendation/lambdamart
- Defined in: [Boosting from scratch](trees-boosting-and-libraries.md#boosting-from-scratch)
- Address: https://rollingedition.com/concepts/supervised-learning/gradient-boosting

## gradient descent

Gradient descent improves the weights in small steps against the slope of the loss.

- The same as: https://rollingedition.com/concepts/deep-learning/gradient-descent
- Defined in: [A linear model you can read](prepare-mixed-columns.md#a-linear-model-you-can-read)
- Address: https://rollingedition.com/concepts/supervised-learning/gradient-descent

## held-out set

A held-out set is kept out of every choice and scored only to report a result

- The same as: https://rollingedition.com/concepts/llm-evaluation/held-out
- The same as: https://rollingedition.com/concepts/document-parsing/held-out-set
- The same as: https://rollingedition.com/concepts/prompt-engineering/held-out
- Contrasts with: validation set
- Defined in: [Score the next months](rank-next-months-calls.md#score-the-next-months)
- Address: https://rollingedition.com/concepts/model-evaluation/held-out-set

## histogram binning

Histogram binning sorts a column's values into at most 255 bins before the trees search for cuts

- True for: scikit-learn 1.10.0
- Part of: gradient boosting
- Defined in: [Boosting from scratch](trees-boosting-and-libraries.md#boosting-from-scratch)
- Address: https://rollingedition.com/concepts/supervised-learning/histogram-binning

## hyperparameter

A hyperparameter is a setting chosen before fitting, such as the learning rate, that the fit itself does not learn.

- Comes before: search space
- Defined in: [Settings that matter](tune-without-fooling-yourself.md#settings-that-matter)
- Address: https://rollingedition.com/concepts/supervised-learning/hyperparameter

## in-context learning

In-context learning predicts a row from a context of labelled rows given at prediction time, with no training on them.

- Comes before: tabular foundation model
- Comes before: context size
- Close to: https://rollingedition.com/concepts/prompt-engineering/in-context-learning
- Defined in: [Learning from a context](decide-foundation-model.md#learning-from-a-context)
- Address: https://rollingedition.com/concepts/supervised-learning/in-context-learning

## isotonic method

The isotonic method fits a step function that never falls.

- Also: isotonic regression
- True for: scikit-learn 1.10.0
- A kind of: calibrator
- Contrasts with: sigmoid method
- Defined in: [Calibrators on the development months](probabilities-into-decisions.md#calibrators-on-development)
- Address: https://rollingedition.com/concepts/model-evaluation/isotonic-method

## label

The label is the outcome the model learns to predict; here, whether the client subscribed.

- The same as: https://rollingedition.com/concepts/feature-engineering/target
- Comes before: supervised learning
- Defined in: [Look at the calls](rank-next-months-calls.md#look-at-the-calls)
- Address: https://rollingedition.com/concepts/supervised-learning/label

## leakage

Leakage is information in the training rows that would not be there at the moment of prediction, so the score promises more than use will give.

- Also: leak
- Defined in: [Ask when each column is known](find-leaks-before-ship.md#ask-when-each-column-is-known)
- Address: https://rollingedition.com/concepts/model-evaluation/leakage

## learning rate

The learning rate scales each new tree's contribution to the model, so a small rate takes small steps and needs more trees to reach the same fit.

- Close to: https://rollingedition.com/concepts/deep-learning/step-size
- A kind of: hyperparameter
- Part of: gradient boosting
- Defined in: [Boosting from scratch](trees-boosting-and-libraries.md#boosting-from-scratch)
- Address: https://rollingedition.com/concepts/supervised-learning/learning-rate

## lift

Lift at a budget is the precision of the calls made divided by the base rate of the same set

- Computed from: precision
- Computed from: base rate
- Defined in: [Subscriptions per budget](set-baselines-and-measure.md#subscriptions-per-budget)
- Address: https://rollingedition.com/concepts/model-evaluation/lift

## log loss

Log loss is the mean, over calls, of the negative log of the probability the model gave to what happened.

- Measured from: label
- Contrasts with: ROC AUC
- Close to: https://rollingedition.com/concepts/natural-language-processing/cross-entropy
- Implemented by: scikit-learn 1.10.0
- Defined in: [Average precision, log loss and the Brier score](set-baselines-and-measure.md#precision-log-loss-brier)
- Address: https://rollingedition.com/concepts/model-evaluation/log-loss

## logistic regression

Logistic regression scores a call by a weighted sum of its columns and turns the sum into a probability with the logistic function.

- Computed from: https://rollingedition.com/concepts/artificial-intelligence/logistic-function
- Implemented by: scikit-learn 1.10.0
- Defined in: [A linear model you can read](prepare-mixed-columns.md#a-linear-model-you-can-read)
- Address: https://rollingedition.com/concepts/supervised-learning/logistic-regression

## missing value

A missing value is a cell in which nothing was recorded.

- Defined in: [Unknown and the sentinel](prepare-mixed-columns.md#unknown-and-the-sentinel)
- Address: https://rollingedition.com/concepts/feature-engineering/missing-value

## odds ratio

An odds ratio is the factor by which the odds of subscribing change when one column rises by one unit and the others stay fixed.

- Also: odds ratios
- Computed from: logistic regression
- Defined in: [Reading odds ratios](prepare-mixed-columns.md#read-odds-ratios)
- Address: https://rollingedition.com/concepts/supervised-learning/odds-ratio

## one-hot encoding

One-hot encoding turns a categorical column into one 0-or-1 column per level.

- Also: one-hot
- The same as: https://rollingedition.com/concepts/natural-language-processing/one-hot-encoding
- Computed from: categorical column
- Defined in: [Encodings for each model](prepare-mixed-columns.md#encodings-for-each-model)
- Address: https://rollingedition.com/concepts/feature-engineering/one-hot-encoding

## ordinal encoding

Ordinal encoding replaces each level by an integer code.

- Computed from: categorical column
- Contrasts with: one-hot encoding
- Defined in: [Encodings for each model](prepare-mixed-columns.md#encodings-for-each-model)
- Address: https://rollingedition.com/concepts/feature-engineering/ordinal-encoding

## overfitting

Overfitting is fitting the training rows so closely, noise included, that the score on new rows falls.

- The same as: https://rollingedition.com/concepts/artificial-intelligence/overfitting
- Defined in: [Grow a tree and watch it overfit](trees-boosting-and-libraries.md#grow-a-tree-and-overfit)
- Address: https://rollingedition.com/concepts/supervised-learning/overfitting

## paired comparison

A paired comparison scores two models on the same resampled calls and takes their difference within each resample, so the interval is for the difference itself.

- Close to: https://rollingedition.com/concepts/artificial-intelligence/paired-comparison
- Close to: https://rollingedition.com/concepts/llm-observability/paired-comparison
- Close to: https://rollingedition.com/concepts/prompt-engineering/paired-comparison
- Defined in: [Compare on the same calls](set-baselines-and-measure.md#compare-on-the-same-calls)
- Address: https://rollingedition.com/concepts/model-evaluation/paired-comparison

## partial dependence

Partial dependence is the model's average prediction as one column is set to each value in turn for every call.

- Contrasts with: permutation importance
- Implemented by: scikit-learn 1.10.0
- Defined in: [Partial dependence curves](explain-what-the-model-learned.md#partial-dependence-curves)
- Address: https://rollingedition.com/concepts/supervised-learning/partial-dependence

## permutation importance

Permutation importance is the drop in a score when one column's values are shuffled across the scored calls.

- Contrasts with: https://rollingedition.com/concepts/search-and-recommendation/feature-importance
- Implemented by: scikit-learn 1.10.0
- Defined in: [Permutation importance by hand](explain-what-the-model-learned.md#permutation-importance-by-hand)
- Address: https://rollingedition.com/concepts/supervised-learning/permutation-importance

## pipeline

A pipeline chains preparation steps and a model, so that every step is fitted on each split's training rows only.

- True for: scikit-learn 1.10.0
- Implemented by: scikit-learn 1.10.0
- Defined in: [Fit on training rows only](find-leaks-before-ship.md#fit-on-training-rows-only)
- Address: https://rollingedition.com/concepts/feature-engineering/pipeline

## precision

precision is the share of the calls made whose client subscribed.

- Close to: https://rollingedition.com/concepts/data-governance/precision
- Computed from: confusion matrix
- Defined in: [Call the top tenth](rank-next-months-calls.md#call-the-top-tenth)
- Address: https://rollingedition.com/concepts/model-evaluation/precision

## prediction time

the moment of prediction is when the team picks whom to call, before the call is placed, and only what is known then may be a feature.

- Comes before: leakage
- Close to: https://rollingedition.com/concepts/time-series-forecasting/cutoff
- Defined in: [Frame the prediction](set-baselines-and-measure.md#frame-the-prediction)
- Address: https://rollingedition.com/concepts/feature-engineering/prediction-time

## random forest

A random forest averages many trees, each grown on a bootstrap sample of the rows with a random subset of columns tried at each split.

- Implemented by: scikit-learn 1.10.0
- Defined in: [Forests and native categories](trees-boosting-and-libraries.md#forests-and-native-categories)
- Address: https://rollingedition.com/concepts/supervised-learning/random-forest

## random search

A random search draws each setting at random from the search space, so each trial tests a new value of every setting.

- Defined in: [Random search with the same budget](tune-without-fooling-yourself.md#random-search-same-budget)
- Address: https://rollingedition.com/concepts/model-evaluation/random-search

## recall

Recall is the share of all subscriptions in the scored set that the calls made found.

- Close to: https://rollingedition.com/concepts/data-governance/recall
- Computed from: confusion matrix
- Defined in: [Count outcomes by hand](set-baselines-and-measure.md#count-outcomes-by-hand)
- Address: https://rollingedition.com/concepts/model-evaluation/recall

## regularisation

Regularisation adds a penalty on the size of the weights, set by alpha, so the model keeps a weight large only when the data pays for it.

- Also: regularization
- True for: scikit-learn 1.10.0
- Close to: https://rollingedition.com/concepts/artificial-intelligence/regularization
- Defined in: [Regularisation and scaling](prepare-mixed-columns.md#regularisation-and-scaling)
- Address: https://rollingedition.com/concepts/supervised-learning/regularisation

## ROC AUC

ROC AUC is the chance that a randomly chosen subscriber scores above a randomly chosen non-subscriber, with a tie counting half.

- Measured from: label
- Implemented by: scikit-learn 1.10.0
- Defined in: [Rank with ROC AUC](set-baselines-and-measure.md#rank-with-roc-auc)
- Address: https://rollingedition.com/concepts/model-evaluation/roc-auc

## search space

The set of ranges that a search draws from is its search space.

- Comes before: random search
- Comes before: TPE
- Defined in: [Settings that matter](tune-without-fooling-yourself.md#settings-that-matter)
- Address: https://rollingedition.com/concepts/model-evaluation/search-space

## sentinel value

A sentinel value is an ordinary-looking value that stands for something else, such as 999 for never contacted.

- Contrasts with: missing value
- Defined in: [Unknown and the sentinel](prepare-mixed-columns.md#unknown-and-the-sentinel)
- Address: https://rollingedition.com/concepts/feature-engineering/sentinel-value

## SHAP value

A call's SHAP values split its score, on the log-odds scale, into one contribution per column that add up, with a base value, to the score; each contribution is the column's average change to the score as it joins the other columns, over every order in which they could join.

- Also: SHAP values
- True for: shap 0.54.1
- Contrasts with: permutation importance
- Contrasts with: partial dependence
- Implemented by: shap 0.54.1
- Defined in: [SHAP values for one call](explain-what-the-model-learned.md#shap-values-for-one-call)
- Address: https://rollingedition.com/concepts/supervised-learning/shap-value

## sigmoid method

The sigmoid method fits a logistic curve to the scores

- Also: Platt's method, Platt scaling
- True for: scikit-learn 1.10.0
- A kind of: calibrator
- Defined in: [Calibrators on the development months](probabilities-into-decisions.md#calibrators-on-development)
- Address: https://rollingedition.com/concepts/model-evaluation/sigmoid-method

## SMOTENC

SMOTENC, from imbalanced-learn, creates synthetic subscribers, the idea that Chawla and colleagues (2002) introduced for SMOTE, and it handles numeric and categorical columns together.

- True for: imbalanced-learn 0.14.2
- Implemented by: imbalanced-learn 0.14.2
- Defined in: [Resampling and the probabilities](probabilities-into-decisions.md#imbalance-and-resampling)
- Address: https://rollingedition.com/concepts/supervised-learning/smotenc

## spline

A spline lets one column bend: it cuts the column's range at knots and joins smooth pieces between them.

- Implemented by: scikit-learn 1.10.0
- Defined in: [Age without a straight line](prepare-mixed-columns.md#age-without-a-straight-line)
- Address: https://rollingedition.com/concepts/feature-engineering/spline

## stratified folds

Stratified means each fold keeps the share of subscribers close to the whole's

- Also: stratified
- Close to: https://rollingedition.com/concepts/artificial-intelligence/stratified-split
- A kind of: cross-validation
- Implemented by: scikit-learn 1.10.0
- Defined in: [Random folds score higher](validate-the-way-it-is-used.md#random-folds)
- Address: https://rollingedition.com/concepts/model-evaluation/stratified-folds

## supervised learning

Supervised learning fits a model to rows whose outcome is known, so that it can predict the outcome of rows where it is not.

- Defined in: [Look at the calls](rank-next-months-calls.md#look-at-the-calls)
- Address: https://rollingedition.com/concepts/supervised-learning/supervised-learning

## tabular foundation model

A tabular foundation model is pretrained on many tables, often synthetic, and predicts on a new table by in-context learning.

- Implemented by: tabicl 2.2.1
- Close to: https://rollingedition.com/concepts/time-series-forecasting/foundation-model
- Contrasts with: logistic regression
- Defined in: [Learning from a context](decide-foundation-model.md#learning-from-a-context)
- Address: https://rollingedition.com/concepts/supervised-learning/tabular-foundation-model

## target encoding

Target encoding replaces each level by the label's mean among training rows with that level, cross-fitted so that a row's own label never enters its code.

- True for: scikit-learn 1.10.0
- Computed from: categorical column
- Computed from: label
- Implemented by: scikit-learn 1.10.0
- Defined in: [Cross-fitted target encoding](prepare-mixed-columns.md#cross-fitted-target-encoding)
- Address: https://rollingedition.com/concepts/feature-engineering/target-encoding

## target leakage

Target leakage is leakage through a column recorded after, or because of, the outcome.

- A kind of: leakage
- Defined in: [Ask when each column is known](find-leaks-before-ship.md#ask-when-each-column-is-known)
- Address: https://rollingedition.com/concepts/model-evaluation/target-leakage

## temperature scaling

The third method, temperature scaling, divides the model's logit, its log-odds, by one fitted number.

- True for: scikit-learn 1.10.0
- A kind of: calibrator
- Contrasts with: sigmoid method
- Defined in: [Calibrators on the development months](probabilities-into-decisions.md#calibrators-on-development)
- Address: https://rollingedition.com/concepts/model-evaluation/temperature-scaling

## TPE

TPE, a kind of Bayesian optimisation, proposes each next setting from a model of which settings have scored well so far.

- Also: Bayesian optimisation (TPE)
- Contrasts with: random search
- Implemented by: optuna 5.1.0
- Defined in: [Bayesian search with TPE](tune-without-fooling-yourself.md#bayesian-search-with-tpe)
- Address: https://rollingedition.com/concepts/model-evaluation/tpe

## training set

A training set is the rows a model learns from.

- Part of: cross-validation
- Comes before: overfitting
- Comes before: pipeline
- The same as: https://rollingedition.com/concepts/artificial-intelligence/training-split
- Defined in: [Random folds score higher](validate-the-way-it-is-used.md#random-folds)
- Address: https://rollingedition.com/concepts/model-evaluation/training-set

## validation set

A validation set is the rows that a model is scored on to check it.

- Part of: cross-validation
- Close to: https://rollingedition.com/concepts/artificial-intelligence/validation-split
- Defined in: [Random folds score higher](validate-the-way-it-is-used.md#random-folds)
- Address: https://rollingedition.com/concepts/model-evaluation/validation-set

## winner's curse

The winner's curse is the amount by which the best score in a search overstates the chosen setting's score on new calls.

- Close to: https://rollingedition.com/concepts/experimentation/winners-curse
- Defined in: [The best score is optimistic](tune-without-fooling-yourself.md#the-best-score-is-optimistic)
- Address: https://rollingedition.com/concepts/model-evaluation/winners-curse

## within-fold ROC AUC

The within-fold ROC AUC is the ROC AUC inside each fold, averaged over the folds with weights equal to each fold's calls.

- Computed from: ROC AUC
- Defined in: [Score four ways of splitting the same calls](validate-the-way-it-is-used.md#four-schemes-on-development)
- Address: https://rollingedition.com/concepts/model-evaluation/within-fold-roc-auc

## within-month ROC AUC

The within-month ROC AUC scores each month's calls on their own and averages the months' ROC AUCs, each weighted by its number of calls.

- Computed from: ROC AUC
- Defined in: [Validate each month on the months before it](validate-the-way-it-is-used.md#forward-folds-by-month)
- Address: https://rollingedition.com/concepts/model-evaluation/within-month-roc-auc
