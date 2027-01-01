---
title: "Glossary"
book: "Experimentation and A/B Testing"
edition: "2027.01.1"
canonical: "https://rollingedition.com/experimentation-and-ab-testing/glossary"
---

# Glossary of *Experimentation and A/B Testing*

The 80 terms this book defines, as Edition 2027.01.1 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/experimentation-and-ab-testing/glossary

## 95% confidence interval

A 95% confidence interval comes from a procedure that, over re-runs of the test, covers the true effect 95% of the time.

- Also: 95% interval, confidence interval
- Close to: https://rollingedition.com/concepts/search-and-recommendation/confidence-interval
- Part of: Readout
- Computed from: Standard error
- Contrasts with: p-value
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/confidence-interval

## A/A test

An A/A split gives both arms no change, so every difference that it finds is chance, and the number of times it flags one shows how often the test makes a false win.

- Also: A/A split
- The same as: https://rollingedition.com/concepts/search-and-recommendation/aa-test
- Contrasts with: A/B test
- Defined in: [The unit of analysis](choose-and-compute-the-metrics.md#the-unit-of-analysis)
- Address: https://rollingedition.com/concepts/experimentation/a-a-test

## A/B test

An A/B test, or controlled experiment, assigns users at random to the unchanged app or to the change, and compares a metric chosen before the test starts.

- Also: controlled experiment
- The same as: https://rollingedition.com/concepts/search-and-recommendation/ab-test
- A kind of: Experiment
- Contrasts with: https://rollingedition.com/concepts/artificial-intelligence/paired-comparison
- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/experimentation/ab-test

## Alpha spending

The part of the level each look uses is its spend, and the rule for spending it across the looks is the alpha spending.

- Part of: Group-sequential test
- Computed from: Significance level
- Defined in: [Planned looks and alpha spending](stop-early-without-fooling-yourself.md#planned-looks-and-alpha-spending)
- Address: https://rollingedition.com/concepts/experimentation/alpha-spending

## Always-valid p-value

an always-valid p-value: for any day on which the reader stops, the chance that the p-value has fallen to a level s or lower is at most s

- A kind of: p-value
- Defined in: [Always-valid tests](stop-early-without-fooling-yourself.md#always-valid-tests)
- Address: https://rollingedition.com/concepts/experimentation/always-valid-p-value

## Arm

An arm is one of the groups that assignment puts users into.

- Part of: A/B test
- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/experimentation/arm

## Autonomy

Autonomy means respecting a person's right to make their own choice.

- Defined in: [Experiments on people](test-model-backed-features-and-make-the-call.md#experiments-on-people)
- Address: https://rollingedition.com/concepts/experimentation/autonomy

## Balance

Balance means the two arms are alike on each covariate.

- Part of: Readout
- Measured from: Covariate
- Measured from: https://rollingedition.com/concepts/causal-inference/standardised-mean-difference
- Defined in: [The readout](test-model-backed-features-and-make-the-call.md#the-readout)
- Address: https://rollingedition.com/concepts/experimentation/balance

## Block

A block is one city's day.

- A kind of: Unit
- Part of: Switchback
- Comes before: Carryover
- Defined in: [Switchbacks](find-what-time-and-users-do-to-a-test.md#switchbacks)
- Address: https://rollingedition.com/concepts/experimentation/block

## Bonferroni

Bonferroni keeps the family-wise error rate at 5% by multiplying each p-value by the number of tests

- The same as: https://rollingedition.com/concepts/search-and-recommendation/bonferroni-correction
- Computed from: p-value
- Implemented by: statsmodels 0.15.0
- Defined in: [Correcting for many tests](test-many-metrics-and-variants.md#correcting-for-many-tests)
- Address: https://rollingedition.com/concepts/experimentation/bonferroni

## Bucket

a bucket is the hash reduced to one of 10,000 numbers

- Computed from: Salt
- Comes before: Layer
- Comes before: Ramp-up
- Defined in: [Hash users into arms](assign-users-and-check-the-split.md#hash-users-into-arms)
- Address: https://rollingedition.com/concepts/experimentation/bucket

## Carryover

Carryover is one block's arm still acting in the next

- Comes before: Wash-out period
- Defined in: [Carryover and wash-out](find-what-time-and-users-do-to-a-test.md#carryover-and-wash-out)
- Address: https://rollingedition.com/concepts/experimentation/carryover

## Chance to beat control

the chance to beat control, which is the posterior probability that the treatment's share is higher than control's

- Computed from: Posterior
- Defined in: [Reading the odds](stop-early-without-fooling-yourself.md#reading-the-odds)
- Address: https://rollingedition.com/concepts/experimentation/chance-to-beat-control

## Cluster randomisation

Cluster randomisation assigns whole groups, such as cities

- Contrasts with: https://rollingedition.com/concepts/causal-inference/difference-in-differences
- Contrasts with: https://rollingedition.com/concepts/causal-inference/staggered-adoption
- Defined in: [Cities as clusters](find-what-time-and-users-do-to-a-test.md#cities-as-clusters)
- Address: https://rollingedition.com/concepts/experimentation/cluster-randomisation

## Control

The control is the arm that keeps the app as it is

- Also: control arm
- Close to: https://rollingedition.com/concepts/search-and-recommendation/control
- A kind of: Arm
- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/experimentation/control

## Covariate

A covariate is a measurement of each user used in the analysis besides the arm.

- Defined in: [A covariate measured before the test](reduce-variance-with-what-you-knew.md#a-covariate-measured-before-the-test)
- Address: https://rollingedition.com/concepts/experimentation/covariate

## Coverage

Coverage is the share of re-runs whose interval contains the true effect.

- Measured from: 95% confidence interval
- Defined in: [How often the interval covers the truth](tell-a-difference-from-noise.md#how-often-the-interval-covers-the-truth)
- Address: https://rollingedition.com/concepts/experimentation/coverage

## CUPED

CUPED subtracts θ times each user's centred pre-test value from their outcome, with θ chosen to remove the most variance.

- Computed from: Covariate
- Implemented by: tea-tasting 2.0.0
- Defined in: [Adjust with CUPED](reduce-variance-with-what-you-knew.md#adjust-with-cuped)
- Address: https://rollingedition.com/concepts/experimentation/cuped

## Decision rule

A decision rule is the line in the plan that says what the team does for each outcome: ship, iterate or stop.

- Part of: Readout
- Defined in: [What the first readout shows](test-one-change-on-the-app.md#what-the-first-readout-shows)
- Address: https://rollingedition.com/concepts/experimentation/decision-rule

## Expected loss

the expected loss of choosing the treatment, which is the average amount, over the posterior, by which that choice would be wrong

- Computed from: Posterior
- Defined in: [Reading the odds](stop-early-without-fooling-yourself.md#reading-the-odds)
- Address: https://rollingedition.com/concepts/experimentation/expected-loss

## Experiment

An experiment is a planned test of one change, written down before its data, in which who gets the change is left to chance.

- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/experimentation/experiment

## Exposed

A user is exposed when the app first logs that they saw their arm.

- Defined in: [Who counts as in the test](assign-users-and-check-the-split.md#who-counts-as-in-the-test)
- Address: https://rollingedition.com/concepts/experimentation/exposed

## False discovery rate

the false discovery rate, which is the expected share of false wins among the wins

- Contrasts with: Family-wise error rate
- Defined in: [Correcting for many tests](test-many-metrics-and-variants.md#correcting-for-many-tests)
- Address: https://rollingedition.com/concepts/experimentation/false-discovery-rate

## Family-wise error rate

The family-wise error rate is the chance of at least one false win among the tests read.

- Comes before: Bonferroni
- Defined in: [Twenty metrics give false wins](test-many-metrics-and-variants.md#twenty-metrics-give-false-wins)
- Address: https://rollingedition.com/concepts/experimentation/family-wise-error-rate

## Global effect

The global effect is the difference between everyone treated and everyone in control.

- Measured from: Cluster randomisation
- Measured from: Switchback
- Defined in: [The user-level estimate](find-what-time-and-users-do-to-a-test.md#the-user-level-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/global-effect

## Group-sequential test

A group-sequential test fixes a few looks and gives each one a boundary: a critical value that the test statistic has to pass for the test to stop there.

- Defined in: [Planned looks and alpha spending](stop-early-without-fooling-yourself.md#planned-looks-and-alpha-spending)
- Address: https://rollingedition.com/concepts/experimentation/group-sequential-test

## Guardrail metric

A guardrail metric is one that must not get worse by more than its margin

- A kind of: Metric
- Comes before: Decision rule
- Defined in: [What the first readout shows](test-one-change-on-the-app.md#what-the-first-readout-shows)
- Address: https://rollingedition.com/concepts/experimentation/guardrail-metric

## Heterogeneous treatment effect

A heterogeneous treatment effect is one that differs between groups of users.

- Contrasts with: https://rollingedition.com/concepts/causal-inference/average-treatment-effect
- Defined in: [Effects in segments](test-many-metrics-and-variants.md#effects-in-segments)
- Address: https://rollingedition.com/concepts/experimentation/heterogeneous-treatment-effect

## Holdout

A holdout keeps a small share of users off a launched change for months

- Contrasts with: Surrogate metric
- Defined in: [Holdouts and surrogates](find-what-time-and-users-do-to-a-test.md#holdouts-and-surrogates)
- Address: https://rollingedition.com/concepts/experimentation/holdout

## ICC

The ICC is the share of variance in a user's orders that lies between cities.

- Also: intracluster correlation
- Comes before: Cluster randomisation
- Defined in: [Cities as clusters](find-what-time-and-users-do-to-a-test.md#cities-as-clusters)
- Address: https://rollingedition.com/concepts/experimentation/icc

## Intent-to-treat estimate

The intent-to-treat estimate, which counts all assigned users and gives a crashed user zero orders

- Close to: https://rollingedition.com/concepts/causal-inference/intention-to-treat-effect
- Defined in: [The planted crash](assign-users-and-check-the-split.md#the-planted-crash)
- Address: https://rollingedition.com/concepts/experimentation/intent-to-treat-estimate

## Interference

Interference is one user's arm changing another user's outcome

- Defined in: [Users who share couriers](find-what-time-and-users-do-to-a-test.md#users-who-share-couriers)
- Address: https://rollingedition.com/concepts/causal-inference/interference

## Layer

A layer is a set of experiments that share one salt and take separate ranges of its buckets, so no user is in two of them.

- Defined in: [Who counts as in the test](assign-users-and-check-the-split.md#who-counts-as-in-the-test)
- Address: https://rollingedition.com/concepts/experimentation/layer

## Margin

A margin is how far a guardrail may move the wrong way before the team treats the change as harm.

- Part of: Guardrail metric
- Defined in: [Name one primary metric before the test](choose-and-compute-the-metrics.md#one-primary-metric-decided-first)
- Address: https://rollingedition.com/concepts/experimentation/margin

## Metric

A metric is a number that a test computes for each arm, from a definition written down before the test.

- Measured from: Arm
- Defined in: [Name one primary metric before the test](choose-and-compute-the-metrics.md#one-primary-metric-decided-first)
- Address: https://rollingedition.com/concepts/experimentation/metric

## Minimum detectable effect

The minimum detectable effect (MDE) is the smallest true effect that a test is sized to detect at its power and level.

- Also: MDE
- Implemented by: tea-tasting 2.0.0
- Defined in: [What a test must detect](size-a-test-before-it-starts.md#what-a-test-must-detect)
- Address: https://rollingedition.com/concepts/experimentation/minimum-detectable-effect

## Multi-armed bandit

A multi-armed bandit shifts traffic toward the arm that looks best as data arrives

- Contrasts with: A/B test
- Defined in: [Bandits against a fixed split](test-many-metrics-and-variants.md#bandits-against-a-fixed-split)
- Address: https://rollingedition.com/concepts/experimentation/multi-armed-bandit

## Non-inferiority test

A non-inferiority test passes when the interval rules out harm larger than the guardrail's margin.

- Computed from: 95% confidence interval
- Computed from: Margin
- Defined in: [Guardrails as non-inferiority](test-many-metrics-and-variants.md#guardrails-as-non-inferiority)
- Address: https://rollingedition.com/concepts/experimentation/non-inferiority-test

## Novelty effect

A novelty effect starts high and fades as users get used to a change

- Measured from: Exposed
- Defined in: [Novelty and primacy](find-what-time-and-users-do-to-a-test.md#novelty-and-primacy)
- Address: https://rollingedition.com/concepts/experimentation/novelty-effect

## Null hypothesis

The null hypothesis is the assumption that the change does nothing to the metric.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/null-hypothesis
- Comes before: p-value
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/null-hypothesis

## O'Brien-Fleming-type spending

An O'Brien-Fleming-type spending keeps the early boundaries very strict and leaves most of the level for the end.

- A kind of: Alpha spending
- Contrasts with: Pocock-type spending
- Defined in: [Planned looks and alpha spending](stop-early-without-fooling-yourself.md#planned-looks-and-alpha-spending)
- Address: https://rollingedition.com/concepts/experimentation/obrien-fleming-spending

## Offline evaluation

Offline evaluation scores a model on logged cases with known answers, held out from its training, with no users involved.

- Contrasts with: Online evaluation
- Defined in: [Offline accuracy against online effect](test-model-backed-features-and-make-the-call.md#offline-accuracy-against-online-effect)
- Address: https://rollingedition.com/concepts/model-evaluation/offline-evaluation

## Online evaluation

Online evaluation runs the model on users, assigned at random, and reads what they do.

- A kind of: A/B test
- Defined in: [Offline accuracy against online effect](test-model-backed-features-and-make-the-call.md#offline-accuracy-against-online-effect)
- Address: https://rollingedition.com/concepts/model-evaluation/online-evaluation

## p-value

The p-value is the probability, if the null hypothesis and the test's assumptions hold, of a difference at least as large as the one measured, in either direction.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/p-value
- Comes before: Significant
- Comes before: Permutation test
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/p-value

## Peeking

Peeking is the habit of looking at a running test.

- Comes before: Group-sequential test
- Defined in: [Peeking at an A/A test](stop-early-without-fooling-yourself.md#peeking-at-an-a-a-test)
- Address: https://rollingedition.com/concepts/experimentation/peeking

## Permutation test

A permutation test gets a p-value from the data alone.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/permutation-test
- Implemented by: scipy 1.18.1
- Defined in: [A test without a formula: the permutation test](tell-a-difference-from-noise.md#a-test-without-a-formula)
- Address: https://rollingedition.com/concepts/experimentation/permutation-test

## Pocock-type spending

A Pocock-type spending keeps every boundary near the others.

- A kind of: Alpha spending
- Defined in: [Planned looks and alpha spending](stop-early-without-fooling-yourself.md#planned-looks-and-alpha-spending)
- Address: https://rollingedition.com/concepts/experimentation/pocock-spending

## Post-stratification

Post-stratification splits the test's users by a measure that the change cannot move, here the city, compares treatment and control inside each group, and averages the group differences, weighted by each group's share of the test's users.

- Computed from: Covariate
- Defined in: [Stratify by city](reduce-variance-with-what-you-knew.md#stratify-by-city)
- Address: https://rollingedition.com/concepts/experimentation/post-stratification

## Posterior

The posterior is the prior updated by the data.

- Contrasts with: p-value
- Defined in: [Reading the odds](stop-early-without-fooling-yourself.md#reading-the-odds)
- Address: https://rollingedition.com/concepts/experimentation/posterior

## Potential outcome

Each user has two potential outcomes: the orders the user would place with the button, and the orders the user would place without it.

- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/causal-inference/potential-outcome

## Power

Power is the chance that a test detects a true effect of a given size.

- The same as: https://rollingedition.com/concepts/search-and-recommendation/power
- Computed from: Type II error
- Defined in: [What a test must detect](size-a-test-before-it-starts.md#what-a-test-must-detect)
- Address: https://rollingedition.com/concepts/experimentation/power

## Primary metric

The primary metric is the one that the decision rests on.

- A kind of: Metric
- Comes before: Decision rule
- Defined in: [What the first readout shows](test-one-change-on-the-app.md#what-the-first-readout-shows)
- Address: https://rollingedition.com/concepts/experimentation/primary-metric

## Ramp-up

A ramp-up gives the change to a growing share of users in steps, checking each step before the next.

- Defined in: [Ramp up in steps](assign-users-and-check-the-split.md#ramp-up-in-steps)
- Address: https://rollingedition.com/concepts/experimentation/ramp-up

## Ratio metric

A ratio metric gives each user two numbers, the cents they spent and the orders they placed, and the metric is the first total over the second.

- Close to: https://rollingedition.com/concepts/data-warehousing/ratio-metric
- A kind of: Metric
- Implemented by: tea-tasting 2.0.0
- Defined in: [Ratio metrics and the delta method](choose-and-compute-the-metrics.md#ratio-metrics-and-the-delta-method)
- Address: https://rollingedition.com/concepts/experimentation/ratio-metric

## Readout

A test ends in a readout, the record that the team decides from.

- Part of: A/B test
- Defined in: [What the first readout shows](test-one-change-on-the-app.md#what-the-first-readout-shows)
- Address: https://rollingedition.com/concepts/experimentation/readout

## Regression adjustment

Regression adjustment is an ordinary least squares fit of the outcome on the arm and on the centred covariate, with standard errors that stay valid when users' outcomes vary by different amounts

- Close to: https://rollingedition.com/concepts/causal-inference/regression-adjustment
- Computed from: Covariate
- Implemented by: statsmodels 0.15.0
- Defined in: [Check the adjustment with a regression](reduce-variance-with-what-you-knew.md#regression-adjustment)
- Address: https://rollingedition.com/concepts/experimentation/regression-adjustment

## Regret

regret is the outcome lost to worse arms on the way

- Measured from: Arm
- Defined in: [Bandits against a fixed split](test-many-metrics-and-variants.md#bandits-against-a-fixed-split)
- Address: https://rollingedition.com/concepts/experimentation/regret

## Salt

A salt is a string hashed with each ID, one per experiment, or one per layer when experiments share a layer

- Contrasts with: https://rollingedition.com/concepts/data-engineering/hmac
- Defined in: [Hash users into arms](assign-users-and-check-the-split.md#hash-users-into-arms)
- Address: https://rollingedition.com/concepts/experimentation/salt

## Sample size

The sample size is the number of users per arm that gives the test that power at that MDE.

- Computed from: Minimum detectable effect
- Computed from: Power
- Computed from: Significance level
- Implemented by: statsmodels 0.15.0
- Defined in: [What a test must detect](size-a-test-before-it-starts.md#what-a-test-must-detect)
- Address: https://rollingedition.com/concepts/experimentation/sample-size

## Sample-ratio mismatch

A sample-ratio mismatch is a split whose counts differ from the planned shares by more than chance allows.

- Also: SRM
- Close to: https://rollingedition.com/concepts/search-and-recommendation/sample-ratio-mismatch
- Measured from: Exposed
- Measured from: Unit
- Comes before: Ramp-up
- Defined in: [Check the split](assign-users-and-check-the-split.md#check-the-split)
- Address: https://rollingedition.com/concepts/experimentation/sample-ratio-mismatch

## Sampling distribution

The sampling distribution is the distribution of an estimate over re-runs of the same test on the same population.

- Comes before: Standard error
- Defined in: [Re-running the test shows how far an estimate moves](tell-a-difference-from-noise.md#the-spread-of-an-estimate)
- Address: https://rollingedition.com/concepts/experimentation/sampling-distribution

## Semantic layer

A semantic layer writes down the joins, grains and ratios once, so that every query computes a ratio the same way.

- The same as: https://rollingedition.com/concepts/data-warehousing/semantic-layer
- Defined in: [Metrics as code](choose-and-compute-the-metrics.md#metrics-as-code)
- Address: https://rollingedition.com/concepts/experimentation/semantic-layer

## Sharp null

the sharp null, which says that the change has no effect at any time point

- A kind of: Null hypothesis
- Defined in: [Switchbacks](find-what-time-and-users-do-to-a-test.md#switchbacks)
- Address: https://rollingedition.com/concepts/causal-inference/sharp-null

## Significance level

The significance level, written α (alpha), is the share of no-change tests we accept calling a difference, and this book sets it at 0.05.

- Also: alpha, α
- Comes before: Significant
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/significance-level

## Significant

A result is significant when its p-value is below α, and we always give its interval beside it.

- Also: statistically significant
- Comes before: Type M error
- Comes before: Type S error
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/significant

## Standard error

The standard error is the standard deviation of an estimate's sampling distribution; for a difference of two arm means, the square root of the sum of each arm's variance divided by its number of users.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/standard-error
- Defined in: [Standard error and the Welch test by hand](tell-a-difference-from-noise.md#standard-error-and-the-welch-test)
- Address: https://rollingedition.com/concepts/experimentation/standard-error

## Surrogacy

surrogacy: the primary outcome must be independent of the treatment once the surrogates are known

- Comes before: Surrogate metric
- Defined in: [Holdouts and surrogates](find-what-time-and-users-do-to-a-test.md#holdouts-and-surrogates)
- Address: https://rollingedition.com/concepts/experimentation/surrogacy

## Surrogate metric

a surrogate metric is a short-term measure chosen because it predicts a long-term one

- A kind of: Metric
- Defined in: [Holdouts and surrogates](find-what-time-and-users-do-to-a-test.md#holdouts-and-surrogates)
- Address: https://rollingedition.com/concepts/experimentation/surrogate-metric

## Switchback

A switchback treats each city on some of its days and not others, so every city has both arms.

- Defined in: [Switchbacks](find-what-time-and-users-do-to-a-test.md#switchbacks)
- Address: https://rollingedition.com/concepts/experimentation/switchback

## Treatment

the treatment is the arm that gets the change

- Also: treatment arm
- Close to: https://rollingedition.com/concepts/search-and-recommendation/treatment
- A kind of: Arm
- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/experimentation/treatment

## Trigger

A trigger is a condition that limits analysis to users the change can affect.

- Defined in: [Who counts as in the test](assign-users-and-check-the-split.md#who-counts-as-in-the-test)
- Address: https://rollingedition.com/concepts/experimentation/trigger

## Triggered analysis

A triggered analysis keeps only users the change could affect

- Computed from: Trigger
- Contrasts with: Intent-to-treat estimate
- Defined in: [Trigger the analysis on the stock-out](test-model-backed-features-and-make-the-call.md#trigger-on-the-stock-out)
- Address: https://rollingedition.com/concepts/experimentation/triggered-analysis

## Type I error

A type I error calls a difference that isn't there

- Measured from: A/A test
- Comes before: Family-wise error rate
- Contrasts with: Type II error
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/type-i-error

## Type II error

A type I error calls a difference that isn't there; a type II error misses one that is.

- Also: type II error rate
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/type-ii-error

## Type M error

Among significant results, a type M error is an estimate that exaggerates the true effect

- Also: exaggeration
- Defined in: [Underpowered tests exaggerate](size-a-test-before-it-starts.md#underpowered-tests-exaggerate)
- Address: https://rollingedition.com/concepts/experimentation/type-m-error

## Type S error

Among significant results, a type M error is an estimate that exaggerates the true effect, and a type S error one with the wrong sign.

- Defined in: [Underpowered tests exaggerate](size-a-test-before-it-starts.md#underpowered-tests-exaggerate)
- Address: https://rollingedition.com/concepts/experimentation/type-s-error

## Unit

The unit is the thing the test assigns.

- Also: unit of randomisation, randomisation unit
- Comes before: Cluster randomisation
- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/experimentation/unit

## Variant

A variant is any changed arm of a test with more than one.

- A kind of: Arm
- Defined in: [Three variants at once](test-many-metrics-and-variants.md#three-variants-at-once)
- Address: https://rollingedition.com/concepts/experimentation/variant

## Wash-out period

a wash-out period is the start of each block left out of the analysis

- Part of: Block
- Defined in: [Carryover and wash-out](find-what-time-and-users-do-to-a-test.md#carryover-and-wash-out)
- Address: https://rollingedition.com/concepts/experimentation/wash-out-period

## Winner's curse

Among many tests, the largest raw effects are, on average, too large, because a large raw effect is often one whose noise was also large.

- Close to: https://rollingedition.com/concepts/model-evaluation/winners-curse
- Defined in: [A prior from many tests](stop-early-without-fooling-yourself.md#a-prior-from-many-tests)
- Address: https://rollingedition.com/concepts/experimentation/winners-curse
