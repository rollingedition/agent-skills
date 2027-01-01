---
title: "Glossary"
book: "Machine Learning with Tabular Data"
edition: "2027.01.1"
canonical: "https://rollingedition.com/machine-learning-with-tabular-data/glossary"
---

# Glossary of *Machine Learning with Tabular Data*

The 72 terms this book defines, as Edition 2027.01.1 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/machine-learning-with-tabular-data/glossary

## adversarial validation

Adversarial validation is a way to check whether two sets of rows differ, such as training data and the data that a model will be used on. A classifier is trained to tell them apart. If it beats guessing on rows it wasn't trained on, they differ, and the columns that it relies on show where.

- Defined in: [Train a classifier to tell the later calls apart](find-leaks-before-ship.md#train-rows-against-later-rows)
- Address: https://rollingedition.com/concepts/model-evaluation/adversarial-validation

## average precision

Average precision is a score for a ranked list. At each positive case, take the share of positive cases among all the cases down to that point, then average those shares over the positive cases. It is high when the positive cases come first.

- True for: scikit-learn 1.10.0
- Contrasts with: ROC AUC
- Computed from: precision
- Implemented by: scikit-learn 1.10.0
- Defined in: [Rank with ROC AUC](set-baselines-and-measure.md#rank-with-roc-auc)
- Address: https://rollingedition.com/concepts/model-evaluation/average-precision

## base rate

The base rate is the share of all cases in which an outcome happens, before any model is used. It is the mark for a model's picks to beat: if 5% of customers buy, a list picked at random is about 5% buyers.

- Measured from: label
- Defined in: [Look at the calls](rank-next-months-calls.md#look-at-the-calls)
- Address: https://rollingedition.com/concepts/supervised-learning/base-rate

## baseline

A baseline is a simple method, or the system already in use, scored on the same data with the same measure as anything new. The comparison shows whether the new one is worth its cost.

- Close to: https://rollingedition.com/concepts/time-series-forecasting/baseline
- Defined in: [Start from baselines](set-baselines-and-measure.md#start-from-baselines)
- Address: https://rollingedition.com/concepts/supervised-learning/baseline

## bootstrap interval

A bootstrap interval is a confidence interval found by resampling: draw many samples from your own data with replacement, each as large as the original, recompute the score on each, and keep the middle 95%. It shows how much a score could move by chance.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/bootstrap
- Close to: https://rollingedition.com/concepts/artificial-intelligence/percentile-bootstrap
- Close to: https://rollingedition.com/concepts/prompt-engineering/bootstrap-interval
- Comes before: paired comparison
- Defined in: [A score with an interval](set-baselines-and-measure.md#a-score-with-an-interval)
- Address: https://rollingedition.com/concepts/model-evaluation/bootstrap-interval

## Brier score

The Brier score is a score for predicted probabilities: the average squared difference between each probability and what happened, counted as 1 if the event occurred and 0 if not. It runs from 0 for a perfect forecast to 1 for the worst possible one.

- Measured from: label
- Contrasts with: ROC AUC
- Implemented by: scikit-learn 1.10.0
- Defined in: [Average precision, log loss and the Brier score](set-baselines-and-measure.md#precision-log-loss-brier)
- Address: https://rollingedition.com/concepts/model-evaluation/brier-score

## calibrated

A calibrated model is one whose stated probabilities match what happens: of the cases it gives a 70% chance, about 70% turn out true. A model can rank cases well and still be badly calibrated.

- Also: calibration
- The same as: https://rollingedition.com/concepts/artificial-intelligence/calibrated
- Measured from: log loss
- Measured from: Brier score
- Comes before: calibrator
- Defined in: [Are the probabilities right](probabilities-into-decisions.md#are-the-probabilities-right)
- Address: https://rollingedition.com/concepts/model-evaluation/calibrated

## calibrator

A calibrator is a small second model that takes another model's score or probability and returns a corrected probability, with the aim that events given a 70% chance happen about 70% of the time. It is fitted on data that the first model was not trained on.

- Implemented by: scikit-learn 1.10.0
- Defined in: [Calibrators on the development months](probabilities-into-decisions.md#calibrators-on-development)
- Address: https://rollingedition.com/concepts/model-evaluation/calibrator

## call budget

In this book, a call budget is the number or share of people on a list that a team can phone. When a model ranks the list, the team calls from the top until the budget runs out, so the budget sets the cut-off.

- Comes before: lift
- Defined in: [Subscriptions per budget](set-baselines-and-measure.md#subscriptions-per-budget)
- Address: https://rollingedition.com/concepts/model-evaluation/call-budget

## categorical column

A categorical column holds names from a fixed set, such as a job title, rather than quantities.

- A kind of: feature
- Defined in: [Look at the calls](rank-next-months-calls.md#look-at-the-calls)
- Address: https://rollingedition.com/concepts/feature-engineering/categorical-column

## class imbalance

Class imbalance is when the classes that a model has to tell apart are far from equal in number, such as a few fraudulent payments among thousands of honest ones. A model that never predicts the rare class is then right most of the time.

- Measured from: label
- Comes before: class weights
- Comes before: SMOTENC
- Defined in: [Resampling and the probabilities](probabilities-into-decisions.md#imbalance-and-resampling)
- Address: https://rollingedition.com/concepts/supervised-learning/class-imbalance

## class weights

Class weights are numbers that make some classes count more than others in the loss that a model is trained on. They are used when one class is rare, so that the model does not learn to ignore it.

- Defined in: [Resampling and the probabilities](probabilities-into-decisions.md#imbalance-and-resampling)
- Address: https://rollingedition.com/concepts/supervised-learning/class-weights

## classification

Classification, in machine learning, is predicting which of a fixed set of classes a case belongs to, such as whether an email is spam. It is a kind of supervised learning, because the model learns from cases whose class is known.

- A kind of: supervised learning
- Defined in: [Look at the calls](rank-next-months-calls.md#look-at-the-calls)
- Address: https://rollingedition.com/concepts/supervised-learning/classification

## confusion matrix

A confusion matrix is a table of counts that compares two sets of labels for the same items, usually the true class against the predicted one. The diagonal counts agreements, and every other cell counts one kind of disagreement.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/confusion-matrix
- Measured from: label
- Defined in: [Count outcomes by hand](set-baselines-and-measure.md#count-outcomes-by-hand)
- Address: https://rollingedition.com/concepts/model-evaluation/confusion-matrix

## context size

Context size, for a tabular foundation model, is the number of labelled rows given to the model with the rows it predicts. The model reads them at prediction time instead of being trained on them.

- Defined in: [Learning from a context](decide-foundation-model.md#learning-from-a-context)
- Address: https://rollingedition.com/concepts/supervised-learning/context-size

## cross-validation

Cross-validation is a way to estimate how well a model will do on new data. In its usual form, it splits the data into parts, trains on all but one, scores the part left out, repeats for each part and averages the scores.

- The same as: https://rollingedition.com/concepts/search-and-recommendation/cross-validation
- Defined in: [Random folds score higher](validate-the-way-it-is-used.md#random-folds)
- Address: https://rollingedition.com/concepts/model-evaluation/cross-validation

## decision tree

A decision tree is a model that predicts by asking a sequence of yes-or-no questions, each about one column of the data, such as whether a customer's age is over 30. Rows that give the same answers get the same prediction.

- Part of: random forest
- Part of: gradient boosting
- Contrasts with: logistic regression
- Implemented by: scikit-learn 1.10.0
- Defined in: [Find the first split by hand](trees-boosting-and-libraries.md#one-split-by-hand)
- Address: https://rollingedition.com/concepts/supervised-learning/decision-tree

## distribution shift

Distribution shift is a change between the data that a model learned from and the data it is used on: in the inputs, in how common an outcome is, or in how the outcome depends on the inputs. Scores from the old data may then no longer hold.

- Measured from: adversarial validation
- Defined in: [Each month leaves its own fingerprint](validate-the-way-it-is-used.md#why-months-leak)
- Address: https://rollingedition.com/concepts/model-evaluation/distribution-shift

## early stopping

Early stopping is a way to limit overfitting in a model trained in rounds: after each round, score it on data kept out of training, stop once the score no longer improves, and keep the model from the best round.

- Close to: https://rollingedition.com/concepts/deep-learning/early-stopping
- The same as: https://rollingedition.com/concepts/search-and-recommendation/early-stopping
- Defined in: [Stop boosting on a forward fold](trees-boosting-and-libraries.md#stop-boosting-on-a-forward-fold)
- Address: https://rollingedition.com/concepts/supervised-learning/early-stopping

## expected value

Expected value is the average result of a decision over many repeats: the value of each possible outcome times its probability, added up. For a sales offer, it is the chance of a sale times the profit, minus the cost of the offer.

- Defined in: [Expected value per call](probabilities-into-decisions.md#expected-value-per-call)
- Address: https://rollingedition.com/concepts/model-evaluation/expected-value

## feature

A feature is an input value a model reads to make a prediction, such as a customer's age, the hour of the day or a product's price. In a table, each feature is usually one column.

- Also: features
- Close to: https://rollingedition.com/concepts/search-and-recommendation/feature
- Comes before: supervised learning
- Comes before: prediction time
- Defined in: [Look at the calls](rank-next-months-calls.md#look-at-the-calls)
- Address: https://rollingedition.com/concepts/feature-engineering/feature

## forward folds

In this book, forward folds are a form of cross-validation for data with a time order: each fold trains only on earlier rows and validates on the period that follows. This keeps the future out of training, as it will be in real use.

- A kind of: cross-validation
- Defined in: [Validate each month on the months before it](validate-the-way-it-is-used.md#forward-folds-by-month)
- Address: https://rollingedition.com/concepts/model-evaluation/forward-folds

## forward score

The forward score is this book's name for how well a model ranks cases within a month (ROC AUC), when each month is scored by a model trained only on the months before it and the months' scores are averaged, each weighted by its number of cases.

- Computed from: within-month ROC AUC
- Computed from: forward folds
- Defined in: [Validate each month on the months before it](validate-the-way-it-is-used.md#forward-folds-by-month)
- Address: https://rollingedition.com/concepts/model-evaluation/forward-score

## gains curve

A gains curve shows how well a model ranks cases: working down the list from the highest score, it plots the share of all positive cases found against the share of the list covered. On average, a random order gives a straight diagonal line.

- Computed from: recall
- Computed from: call budget
- Defined in: [Gains against random](rank-next-months-calls.md#gains-against-random)
- Address: https://rollingedition.com/concepts/model-evaluation/gains-curve

## glass-box model

A glass-box model is one whose workings a person can read directly, such as a sum with one weight for each input. No second method is then needed to estimate how it reached a prediction.

- Kinds: logistic regression
- Contrasts with: gradient boosting
- Implemented by: interpret-core 0.7.8
- Defined in: [A glass-box model](explain-what-the-model-learned.md#a-glass-box-model)
- Address: https://rollingedition.com/concepts/supervised-learning/glass-box-model

## gradient boosting

Gradient boosting builds a model from many small decision trees, added one after another so that each corrects what the ones before it got wrong. What is wrong is read from the gradient of the loss, the slope that shows which way each prediction should move.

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

Gradient descent is a way to train a model: work out how the error changes as each weight changes, move every weight a small step in the direction that lowers the error, and repeat until the error stops falling.

- The same as: https://rollingedition.com/concepts/deep-learning/gradient-descent
- Defined in: [A linear model you can read](prepare-mixed-columns.md#a-linear-model-you-can-read)
- Address: https://rollingedition.com/concepts/supervised-learning/gradient-descent

## held-out set

A held-out set, also called a test split, is the part of a dataset kept out of training and every tuning decision, then scored once at the end. Because nothing was chosen on it, its score fairly estimates performance on new data like it.

- The same as: https://rollingedition.com/concepts/llm-evaluation/held-out
- The same as: https://rollingedition.com/concepts/document-parsing/held-out-set
- The same as: https://rollingedition.com/concepts/prompt-engineering/held-out
- Contrasts with: validation set
- Defined in: [Score the next months](rank-next-months-calls.md#score-the-next-months)
- Address: https://rollingedition.com/concepts/model-evaluation/held-out-set

## histogram binning

Histogram binning, in training decision trees, is a way to save time: it groups each column's values into a limited number of ranges, often no more than 255. The trees then look for cuts only between ranges, not between every two neighbouring values.

- True for: scikit-learn 1.10.0
- Part of: gradient boosting
- Defined in: [Boosting from scratch](trees-boosting-and-libraries.md#boosting-from-scratch)
- Address: https://rollingedition.com/concepts/supervised-learning/histogram-binning

## hyperparameter

A hyperparameter is a setting of a model that is chosen before training, such as the learning rate or the depth of a decision tree, and not learned from the data. Trying different values to find good ones is called tuning.

- Comes before: search space
- Defined in: [Settings that matter](tune-without-fooling-yourself.md#settings-that-matter)
- Address: https://rollingedition.com/concepts/supervised-learning/hyperparameter

## in-context learning

In-context learning is a model doing a task from examples placed in its input, with no training on them. Its weights don't change, so it lasts only while the examples are in the input.

- Comes before: tabular foundation model
- Comes before: context size
- Close to: https://rollingedition.com/concepts/prompt-engineering/in-context-learning
- Defined in: [Learning from a context](decide-foundation-model.md#learning-from-a-context)
- Address: https://rollingedition.com/concepts/supervised-learning/in-context-learning

## isotonic method

The isotonic method, or isotonic regression, is a way to correct a model's probabilities: it fits a step function that never falls, from the model's scores to how often the outcome happened. It assumes no other shape, so it needs more data than a simple curve.

- Also: isotonic regression
- True for: scikit-learn 1.10.0
- A kind of: calibrator
- Contrasts with: sigmoid method
- Defined in: [Calibrators on the development months](probabilities-into-decisions.md#calibrators-on-development)
- Address: https://rollingedition.com/concepts/model-evaluation/isotonic-method

## label

A label, or target, is the value that a model learns to predict, known for each row of its training data. The model predicts it from other columns, the features.

- The same as: https://rollingedition.com/concepts/feature-engineering/target
- Comes before: supervised learning
- Defined in: [Look at the calls](rank-next-months-calls.md#look-at-the-calls)
- Address: https://rollingedition.com/concepts/supervised-learning/label

## leakage

Leakage is the use, in training or testing a model, of information that would not be available at the moment of prediction, such as readings from after a forecast was made. It can make a test score look better than the model will do in use.

- Also: leak
- Defined in: [Ask when each column is known](find-leaks-before-ship.md#ask-when-each-column-is-known)
- Address: https://rollingedition.com/concepts/model-evaluation/leakage

## learning rate

The learning rate is the number that sets how far each step of training moves a model. In gradient boosting, it scales what each new tree adds, so a small rate needs more trees to reach the same fit.

- Close to: https://rollingedition.com/concepts/deep-learning/step-size
- A kind of: hyperparameter
- Part of: gradient boosting
- Defined in: [Boosting from scratch](trees-boosting-and-libraries.md#boosting-from-scratch)
- Address: https://rollingedition.com/concepts/supervised-learning/learning-rate

## lift

Lift measures how much richer in positive cases a model's top picks are than cases chosen at random: the share of positives among the picks divided by the share overall. A lift of 3 means that the picks hold about three times as many positive cases as a random pick of the same size.

- Computed from: precision
- Computed from: base rate
- Defined in: [Subscriptions per budget](set-baselines-and-measure.md#subscriptions-per-budget)
- Address: https://rollingedition.com/concepts/model-evaluation/lift

## log loss

Log loss is a score for predicted probabilities: the average of the negative logarithm of the probability that the model gave to what happened. Lower is better, and a confident wrong prediction costs far more than a hesitant one.

- Measured from: label
- Contrasts with: ROC AUC
- Close to: https://rollingedition.com/concepts/natural-language-processing/cross-entropy
- Implemented by: scikit-learn 1.10.0
- Defined in: [Average precision, log loss and the Brier score](set-baselines-and-measure.md#precision-log-loss-brier)
- Address: https://rollingedition.com/concepts/model-evaluation/log-loss

## logistic regression

Logistic regression is a model for yes-or-no outcomes: it multiplies each input by a learned weight, adds them up and turns the sum into a probability between 0 and 1. Each weight shows which way its input pushes the prediction.

- Computed from: https://rollingedition.com/concepts/artificial-intelligence/logistic-function
- Implemented by: scikit-learn 1.10.0
- Defined in: [A linear model you can read](prepare-mixed-columns.md#a-linear-model-you-can-read)
- Address: https://rollingedition.com/concepts/supervised-learning/logistic-regression

## missing value

A missing value, in a table of data, is a cell in which nothing was recorded, such as an age that a customer did not give. Before a model reads the column, the gap can be filled with a typical value or kept as a value of its own.

- Defined in: [Unknown and the sentinel](prepare-mixed-columns.md#unknown-and-the-sentinel)
- Address: https://rollingedition.com/concepts/feature-engineering/missing-value

## odds ratio

An odds ratio is the odds of an outcome in one case divided by its odds in another, where the odds are the chance that it happens divided by the chance that it doesn't. For a logistic regression, it is the factor by which the odds change when one input rises by one unit and the others stay fixed. Above 1 the outcome becomes more likely, below 1 less likely.

- Also: odds ratios
- Computed from: logistic regression
- Defined in: [Reading odds ratios](prepare-mixed-columns.md#read-odds-ratios)
- Address: https://rollingedition.com/concepts/supervised-learning/odds-ratio

## one-hot encoding

One-hot encoding turns a category into numbers: each possible value gets its own position, which holds 1 for the value present and 0 for all the others. A model can then use the category without treating it as an amount.

- Also: one-hot
- The same as: https://rollingedition.com/concepts/natural-language-processing/one-hot-encoding
- Computed from: categorical column
- Defined in: [Encodings for each model](prepare-mixed-columns.md#encodings-for-each-model)
- Address: https://rollingedition.com/concepts/feature-engineering/one-hot-encoding

## ordinal encoding

Ordinal encoding turns a column of categories into numbers by giving each category an integer, such as low 0, medium 1, high 2. The integers carry an order, so a linear model reads an order into the categories even when they have none.

- Computed from: categorical column
- Contrasts with: one-hot encoding
- Defined in: [Encodings for each model](prepare-mixed-columns.md#encodings-for-each-model)
- Address: https://rollingedition.com/concepts/feature-engineering/ordinal-encoding

## overfitting

Overfitting is when a model fits its training data so closely, noise included, that it does worse on new data. The usual sign is a score that keeps improving on the training data while it gets worse on data held back.

- The same as: https://rollingedition.com/concepts/artificial-intelligence/overfitting
- Defined in: [Grow a tree and watch it overfit](trees-boosting-and-libraries.md#grow-a-tree-and-overfit)
- Address: https://rollingedition.com/concepts/supervised-learning/overfitting

## paired comparison

A paired comparison scores two systems on the same items and works on the difference for each item, or for each random sample of the items, not on two separate scores. Both face the same items, the hard ones included, so a real difference between them is easier to see.

- Close to: https://rollingedition.com/concepts/artificial-intelligence/paired-comparison
- Close to: https://rollingedition.com/concepts/llm-observability/paired-comparison
- Close to: https://rollingedition.com/concepts/prompt-engineering/paired-comparison
- Defined in: [Compare on the same calls](set-baselines-and-measure.md#compare-on-the-same-calls)
- Address: https://rollingedition.com/concepts/model-evaluation/paired-comparison

## partial dependence

Partial dependence is a model's average prediction when one input is set to a given value in every row and the other inputs are left as they are. Plotted over many values, it shows how the model responds to that input on average.

- Contrasts with: permutation importance
- Implemented by: scikit-learn 1.10.0
- Defined in: [Partial dependence curves](explain-what-the-model-learned.md#partial-dependence-curves)
- Address: https://rollingedition.com/concepts/supervised-learning/partial-dependence

## permutation importance

Permutation importance is a measure of how much a model relies on one column: shuffle that column's values across the rows and see how far the model's score drops. A bigger drop means that the score depends more on that column.

- Contrasts with: https://rollingedition.com/concepts/search-and-recommendation/feature-importance
- Implemented by: scikit-learn 1.10.0
- Defined in: [Permutation importance by hand](explain-what-the-model-learned.md#permutation-importance-by-hand)
- Address: https://rollingedition.com/concepts/supervised-learning/permutation-importance

## pipeline

A pipeline, in machine learning, is a chain of data preparation steps and a model, fitted together as one. When it's fitted on the training rows alone, nothing about the rows held back for testing reaches the model through its preparation.

- True for: scikit-learn 1.10.0
- Implemented by: scikit-learn 1.10.0
- Defined in: [Fit on training rows only](find-leaks-before-ship.md#fit-on-training-rows-only)
- Address: https://rollingedition.com/concepts/feature-engineering/pipeline

## precision

Precision is the share of a model's positive predictions that are correct: of everything it flagged, how much was what it said. High precision means few false alarms; it says nothing about the cases the model missed, which recall measures.

- Close to: https://rollingedition.com/concepts/data-governance/precision
- Computed from: confusion matrix
- Defined in: [Call the top tenth](rank-next-months-calls.md#call-the-top-tenth)
- Address: https://rollingedition.com/concepts/model-evaluation/precision

## prediction time

Prediction time is the moment when a model is used to make a real prediction. Only information available by then may be a feature, because anything recorded later will be missing when the model is used.

- Comes before: leakage
- Close to: https://rollingedition.com/concepts/time-series-forecasting/cutoff
- Defined in: [Frame the prediction](set-baselines-and-measure.md#frame-the-prediction)
- Address: https://rollingedition.com/concepts/feature-engineering/prediction-time

## random forest

A random forest is a model that averages the predictions of many decision trees, each grown on a random sample of the rows, with a random subset of the columns tried at each split. The trees make different errors, and averaging cancels much of them.

- Implemented by: scikit-learn 1.10.0
- Defined in: [Forests and native categories](trees-boosting-and-libraries.md#forests-and-native-categories)
- Address: https://rollingedition.com/concepts/supervised-learning/random-forest

## random search

Random search is a way to choose a model's settings: try combinations drawn at random from the allowed ranges and keep the one that scores best. With several numeric settings, it tests more different values of each than a grid with the same number of trials.

- Defined in: [Random search with the same budget](tune-without-fooling-yourself.md#random-search-same-budget)
- Address: https://rollingedition.com/concepts/model-evaluation/random-search

## recall

Recall is the share of all the true cases in a dataset that a model or detector finds. A fraud detector that catches 80 of 100 real frauds has a recall of 80%, however many false alarms it raises.

- Close to: https://rollingedition.com/concepts/data-governance/recall
- Computed from: confusion matrix
- Defined in: [Count outcomes by hand](set-baselines-and-measure.md#count-outcomes-by-hand)
- Address: https://rollingedition.com/concepts/model-evaluation/recall

## regularisation

Regularisation is a limit on a model's complexity during training, most often a penalty that grows with the size of its weights. A weight stays large only if the data supports it well, which can reduce overfitting.

- Also: regularization
- True for: scikit-learn 1.10.0
- Close to: https://rollingedition.com/concepts/artificial-intelligence/regularization
- Defined in: [Regularisation and scaling](prepare-mixed-columns.md#regularisation-and-scaling)
- Address: https://rollingedition.com/concepts/supervised-learning/regularisation

## ROC AUC

ROC AUC is a score for how well a model ranks cases: the chance that a randomly chosen positive case gets a higher score than a randomly chosen negative one, with a tie counting half. At 0.5 the ranking is no better than guessing, and at 1.0 it is perfect.

- Measured from: label
- Implemented by: scikit-learn 1.10.0
- Defined in: [Rank with ROC AUC](set-baselines-and-measure.md#rank-with-roc-auc)
- Address: https://rollingedition.com/concepts/model-evaluation/roc-auc

## search space

A search space is everything that a tuning run may try for a model: which settings it may change, and the range or list of values allowed for each, such as a learning rate between 0.02 and 0.3.

- Comes before: random search
- Comes before: TPE
- Defined in: [Settings that matter](tune-without-fooling-yourself.md#settings-that-matter)
- Address: https://rollingedition.com/concepts/model-evaluation/search-space

## sentinel value

A sentinel value is an ordinary-looking value that stands for something else, such as 999 in a column of days since the last contact, for a customer who was never contacted. A model that takes it for a real number learns from a quantity that was never measured.

- Contrasts with: missing value
- Defined in: [Unknown and the sentinel](prepare-mixed-columns.md#unknown-and-the-sentinel)
- Address: https://rollingedition.com/concepts/feature-engineering/sentinel-value

## SHAP value

SHAP values explain one prediction by splitting it into contributions, one from each input. Added to a base value, the model's average output, they give the model's output for that case. Each contribution is that input's average effect on the output, over every order in which the inputs could be added.

- Also: SHAP values
- True for: shap 0.54.1
- Contrasts with: permutation importance
- Contrasts with: partial dependence
- Implemented by: shap 0.54.1
- Defined in: [SHAP values for one call](explain-what-the-model-learned.md#shap-values-for-one-call)
- Address: https://rollingedition.com/concepts/supervised-learning/shap-value

## sigmoid method

The sigmoid method, or Platt scaling, is a way to correct a classifier's probabilities: it fits a logistic curve from the model's scores to how often the outcome happened. With only two parameters, it needs little data.

- Also: Platt's method, Platt scaling
- True for: scikit-learn 1.10.0
- A kind of: calibrator
- Defined in: [Calibrators on the development months](probabilities-into-decisions.md#calibrators-on-development)
- Address: https://rollingedition.com/concepts/model-evaluation/sigmoid-method

## SMOTENC

SMOTENC is a method for training data where one class is rare: it creates artificial examples of that class from similar real ones. It extends SMOTE, which handles only numeric columns, to tables that also have categorical ones.

- True for: imbalanced-learn 0.14.2
- Implemented by: imbalanced-learn 0.14.2
- Defined in: [Resampling and the probabilities](probabilities-into-decisions.md#imbalance-and-resampling)
- Address: https://rollingedition.com/concepts/supervised-learning/smotenc

## spline

A spline is a smooth curve made of simple pieces joined at points called knots. It lets a linear model follow an input whose effect bends, instead of adding the same amount for every extra unit.

- Implemented by: scikit-learn 1.10.0
- Defined in: [Age without a straight line](prepare-mixed-columns.md#age-without-a-straight-line)
- Address: https://rollingedition.com/concepts/feature-engineering/spline

## stratified folds

Stratified folds are the parts of a dataset used in cross-validation, split so that each has about the same share of every class as the whole. This matters when one class is rare and a random split could leave a fold with almost none.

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

A tabular foundation model is a model pretrained on many tables, often synthetic ones, so that it can predict on a new table without being trained on it. It reads the new table's labelled rows as examples and predicts the others from them.

- Implemented by: tabicl 2.2.1
- Close to: https://rollingedition.com/concepts/time-series-forecasting/foundation-model
- Contrasts with: logistic regression
- Defined in: [Learning from a context](decide-foundation-model.md#learning-from-a-context)
- Address: https://rollingedition.com/concepts/supervised-learning/tabular-foundation-model

## target encoding

Target encoding turns a column of categories into numbers by replacing each category with the average outcome of the training rows that have it. For a training row, that average should come from other rows only (cross-fitting), so that the row's own outcome never enters its number.

- True for: scikit-learn 1.10.0
- Computed from: categorical column
- Computed from: label
- Implemented by: scikit-learn 1.10.0
- Defined in: [Cross-fitted target encoding](prepare-mixed-columns.md#cross-fitted-target-encoding)
- Address: https://rollingedition.com/concepts/feature-engineering/target-encoding

## target leakage

Target leakage is a kind of leakage: a model learns from a column recorded after the outcome or because of it, such as a cancellation date in a model that predicts cancellations. The column gives the answer away in training and is missing when the prediction is made.

- A kind of: leakage
- Defined in: [Ask when each column is known](find-leaks-before-ship.md#ask-when-each-column-is-known)
- Address: https://rollingedition.com/concepts/model-evaluation/target-leakage

## temperature scaling

Temperature scaling is a way to correct a classifier's overconfident or underconfident probabilities: divide its raw scores by one number, fitted on data kept out of training, before turning them into probabilities. The class it finds likeliest does not change.

- True for: scikit-learn 1.10.0
- A kind of: calibrator
- Contrasts with: sigmoid method
- Defined in: [Calibrators on the development months](probabilities-into-decisions.md#calibrators-on-development)
- Address: https://rollingedition.com/concepts/model-evaluation/temperature-scaling

## TPE

TPE, short for tree-structured Parzen estimator, is a way to choose a model's settings by learning from the ones already tried. It works out how the settings that scored well differ from the rest, and next tries some that resemble them. It is a kind of Bayesian optimisation.

- Also: Bayesian optimisation (TPE)
- Contrasts with: random search
- Implemented by: optuna 5.1.0
- Defined in: [Bayesian search with TPE](tune-without-fooling-yourself.md#bayesian-search-with-tpe)
- Address: https://rollingedition.com/concepts/model-evaluation/tpe

## training set

A training set is the part of a dataset that a model learns from. The rows used to tune and test the model are kept out of it, because a model can do well on rows it has already seen and badly on new ones.

- Part of: cross-validation
- Comes before: overfitting
- Comes before: pipeline
- The same as: https://rollingedition.com/concepts/artificial-intelligence/training-split
- Defined in: [Random folds score higher](validate-the-way-it-is-used.md#random-folds)
- Address: https://rollingedition.com/concepts/model-evaluation/training-set

## validation set

A validation set is the part of a dataset kept out of training and used to compare models and choose settings. Because choices are made on it, its score tends to be optimistic, so a separate test set gives the final result.

- Part of: cross-validation
- Close to: https://rollingedition.com/concepts/artificial-intelligence/validation-split
- Defined in: [Random folds score higher](validate-the-way-it-is-used.md#random-folds)
- Address: https://rollingedition.com/concepts/model-evaluation/validation-set

## winner's curse

The winner's curse is the tendency of the best of many measured results to look better than it is, because the one that came out on top was probably also helped by luck. Measured again on new data, it tends to do worse.

- Close to: https://rollingedition.com/concepts/experimentation/winners-curse
- Defined in: [The best score is optimistic](tune-without-fooling-yourself.md#the-best-score-is-optimistic)
- Address: https://rollingedition.com/concepts/model-evaluation/winners-curse

## within-fold ROC AUC

Within-fold ROC AUC is how well a model ranks positives above negatives, measured inside each cross-validation fold and then averaged. Unlike one score over pooled predictions, it never compares a score from one fold's model with a score from another's.

- Computed from: ROC AUC
- Defined in: [Score four ways of splitting the same calls](validate-the-way-it-is-used.md#four-schemes-on-development)
- Address: https://rollingedition.com/concepts/model-evaluation/within-fold-roc-auc

## within-month ROC AUC

In this book, within-month ROC AUC is how well a model ranks cases against others from the same month, averaged over the months with each weighted by its number of cases. It leaves out the credit that ordinary ROC AUC gives a model for telling good months from bad ones.

- Computed from: ROC AUC
- Defined in: [Validate each month on the months before it](validate-the-way-it-is-used.md#forward-folds-by-month)
- Address: https://rollingedition.com/concepts/model-evaluation/within-month-roc-auc
