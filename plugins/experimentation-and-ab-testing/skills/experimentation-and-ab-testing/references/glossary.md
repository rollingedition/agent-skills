---
title: "Glossary"
book: "Experimentation and A/B Testing"
edition: "2027.01.3"
canonical: "https://rollingedition.com/experimentation-and-ab-testing/glossary"
---

# Glossary of *Experimentation and A/B Testing*

The 80 terms this book defines, as Edition 2027.01.3 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/experimentation-and-ab-testing/glossary

## 95% confidence interval

A 95% confidence interval is a range of values around an estimate, computed so that, if the experiment were repeated many times, 95% of the ranges would contain the true value. A narrow interval means a precise estimate; a wide one means the data leave much open.

- Also: 95% interval, confidence interval
- Close to: https://rollingedition.com/concepts/search-and-recommendation/confidence-interval
- Part of: Readout
- Computed from: Standard error
- Contrasts with: p-value
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/confidence-interval

## A/A test

An A/A test is an experiment in which both groups get the same version, so any difference it finds comes from chance or from a fault in the setup. Repeated, it shows how often the setup reports a winner when there is none.

- Also: A/A split
- The same as: https://rollingedition.com/concepts/search-and-recommendation/aa-test
- Contrasts with: A/B test
- Defined in: [The unit of analysis](choose-and-compute-the-metrics.md#the-unit-of-analysis)
- Address: https://rollingedition.com/concepts/experimentation/a-a-test

## A/B test

An A/B test, or controlled experiment, compares two versions of something, such as a web page, by giving each to a random share of the users and measuring the same thing for both. Because the shares are random, a difference larger than chance would explain can be put down to the change.

- Also: controlled experiment
- The same as: https://rollingedition.com/concepts/search-and-recommendation/ab-test
- A kind of: Experiment
- Contrasts with: https://rollingedition.com/concepts/artificial-intelligence/paired-comparison
- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/experimentation/ab-test

## Alpha spending

Alpha spending is a rule for experiments whose results are checked more than once: it divides the allowed false positive rate among the checks. Each look uses up a share, so looking early doesn't raise the overall chance of a false positive.

- Part of: Group-sequential test
- Computed from: Significance level
- Defined in: [Planned looks and alpha spending](stop-early-without-fooling-yourself.md#planned-looks-and-alpha-spending)
- Address: https://rollingedition.com/concepts/experimentation/alpha-spending

## Always-valid p-value

An always-valid p-value is a p-value that stays correct however often you look at a running test and whenever you stop. If there's no real effect, the chance that it ever falls to 0.05 or below is at most 5%.

- A kind of: p-value
- Defined in: [Always-valid tests](stop-early-without-fooling-yourself.md#always-valid-tests)
- Address: https://rollingedition.com/concepts/experimentation/always-valid-p-value

## Arm

An arm is one of the versions being compared in an experiment, such as the current version or a proposed change, together with the users or items that get it.

- Part of: A/B test
- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/experimentation/arm

## Autonomy

Autonomy, in the ethics of experiments on people, is the principle that a person's right to make their own choices should be respected. A test puts it at risk when people don't know that they are in it or can't opt out.

- Defined in: [Experiments on people](test-model-backed-features-and-make-the-call.md#experiments-on-people)
- Address: https://rollingedition.com/concepts/experimentation/autonomy

## Balance

Balance is how alike an experiment's groups are on characteristics measured before it starts, such as age or past activity. Random assignment gives it on average, so a gap too large for chance is a sign that something went wrong in the assignment.

- Part of: Readout
- Measured from: Covariate
- Measured from: https://rollingedition.com/concepts/causal-inference/standardised-mean-difference
- Defined in: [The readout](test-model-backed-features-and-make-the-call.md#the-readout)
- Address: https://rollingedition.com/concepts/experimentation/balance

## Block

A block, in an experiment that switches whole markets between versions over time, is the unit that gets one version, such as one city for one day. All users in it see the same thing, which limits how much users of one version affect users of the other.

- A kind of: Unit
- Part of: Switchback
- Comes before: Carryover
- Defined in: [Switchbacks](find-what-time-and-users-do-to-a-test.md#switchbacks)
- Address: https://rollingedition.com/concepts/experimentation/block

## Bonferroni

The Bonferroni correction is an adjustment for running several significance tests at once: divide the significance threshold by the number of tests, or multiply each p-value by it. It keeps the chance of any false positive across all the tests within the chosen level.

- The same as: https://rollingedition.com/concepts/search-and-recommendation/bonferroni-correction
- Computed from: p-value
- Implemented by: statsmodels 0.15.0
- Defined in: [Correcting for many tests](test-many-metrics-and-variants.md#correcting-for-many-tests)
- Address: https://rollingedition.com/concepts/experimentation/bonferroni

## Bucket

A bucket is one of a fixed number of slots that users are sorted into by hashing their ID. An experiment gives each version a range of buckets, so a user always gets the same version without the assignment being stored.

- Computed from: Salt
- Comes before: Layer
- Comes before: Ramp-up
- Defined in: [Hash users into arms](assign-users-and-check-the-split.md#hash-users-into-arms)
- Address: https://rollingedition.com/concepts/experimentation/bucket

## Carryover

Carryover is the effect of one condition of an experiment lasting into the period when the next one is being measured. It matters in experiments that switch the same place or person back and forth, because it blurs the difference between the two.

- Comes before: Wash-out period
- Defined in: [Carryover and wash-out](find-what-time-and-users-do-to-a-test.md#carryover-and-wash-out)
- Address: https://rollingedition.com/concepts/experimentation/carryover

## Chance to beat control

Chance to beat control is the probability, given the data and a prior belief, that the treatment in an experiment is better than the control. It comes from a Bayesian analysis, and a p-value doesn't measure it.

- Computed from: Posterior
- Defined in: [Reading the odds](stop-early-without-fooling-yourself.md#reading-the-odds)
- Address: https://rollingedition.com/concepts/experimentation/chance-to-beat-control

## Cluster randomisation

Cluster randomisation is an experiment design that assigns whole groups, such as cities or schools, to treatment or control instead of assigning individuals. It is used when people in the same group could affect each other's results.

- Contrasts with: https://rollingedition.com/concepts/causal-inference/difference-in-differences
- Contrasts with: https://rollingedition.com/concepts/causal-inference/staggered-adoption
- Defined in: [Cities as clusters](find-what-time-and-users-do-to-a-test.md#cities-as-clusters)
- Address: https://rollingedition.com/concepts/experimentation/cluster-randomisation

## Control

The control is the group in an experiment that keeps the current version, while the treatment group gets the change. Comparing the two gives an estimate of what the change did.

- Also: control arm
- Close to: https://rollingedition.com/concepts/search-and-recommendation/control
- A kind of: Arm
- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/experimentation/control

## Covariate

A covariate is a measurement of each user or other unit, besides its group and its outcome, that an analysis takes into account, such as past spending. In an experiment, one taken before the start can reduce noise without biasing the result.

- Defined in: [A covariate measured before the test](reduce-variance-with-what-you-knew.md#a-covariate-measured-before-the-test)
- Address: https://rollingedition.com/concepts/experimentation/covariate

## Coverage

Coverage, for a confidence interval, is the share of repeated experiments whose interval would contain the true effect. A 95% interval should have 95% coverage; less means that it misses the truth more often than it claims.

- Measured from: 95% confidence interval
- Defined in: [How often the interval covers the truth](tell-a-difference-from-noise.md#how-often-the-interval-covers-the-truth)
- Address: https://rollingedition.com/concepts/experimentation/coverage

## CUPED

CUPED, short for controlled-experiment using pre-experiment data, is a way to make an A/B test more precise. It adjusts each user's outcome by what their earlier behaviour predicts, which removes variation the change didn't cause, so smaller effects can be detected.

- Computed from: Covariate
- Implemented by: tea-tasting 2.0.0
- Defined in: [Adjust with CUPED](reduce-variance-with-what-you-knew.md#adjust-with-cuped)
- Address: https://rollingedition.com/concepts/experimentation/cuped

## Decision rule

A decision rule is a statement, written before an experiment starts, of what the team will do for each possible result: ship the change, revise it or drop it. Writing it first stops the result from shaping the standard it's judged by.

- Part of: Readout
- Defined in: [What the first readout shows](test-one-change-on-the-app.md#what-the-first-readout-shows)
- Address: https://rollingedition.com/concepts/experimentation/decision-rule

## Expected loss

Expected loss, in a Bayesian test, is the average amount by which the chosen version would turn out worse than the other, given the data and a prior belief. Where the chosen version is the better one, the loss counts as zero.

- Computed from: Posterior
- Defined in: [Reading the odds](stop-early-without-fooling-yourself.md#reading-the-odds)
- Address: https://rollingedition.com/concepts/experimentation/expected-loss

## Experiment

An experiment, in product work, is a planned test in which a change is given to some users, or some cities, chosen at random. The groups then differ only by the change and by chance, so comparing them gives an estimate of what the change does.

- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/experimentation/experiment

## Exposed

Exposed, in an experiment, describes a user who reached the point where the versions differ, rather than one who was only assigned to a version. Counting only exposed users can remove noise from people the change couldn't have affected, but it skews the result if the change itself affects who is counted.

- Defined in: [Who counts as in the test](assign-users-and-check-the-split.md#who-counts-as-in-the-test)
- Address: https://rollingedition.com/concepts/experimentation/exposed

## False discovery rate

The false discovery rate is the expected share of false positives among all the results called significant. When many tests are run, holding it at 5% means that at most about one in twenty of the declared findings is expected to be false.

- Contrasts with: Family-wise error rate
- Defined in: [Correcting for many tests](test-many-metrics-and-variants.md#correcting-for-many-tests)
- Address: https://rollingedition.com/concepts/experimentation/false-discovery-rate

## Family-wise error rate

The family-wise error rate is the chance of at least one false positive among a group of significance tests that are read together. Unless each test is made stricter, it usually grows as more tests are read.

- Comes before: Bonferroni
- Defined in: [Twenty metrics give false wins](test-many-metrics-and-variants.md#twenty-metrics-give-false-wins)
- Address: https://rollingedition.com/concepts/experimentation/family-wise-error-rate

## Global effect

The global effect, in an experiment, is the difference between the average outcome if everyone got the change and the average if nobody did. It's what launching to everyone would do, and a test that treats only some users can miss it when users affect one another.

- Measured from: Cluster randomisation
- Measured from: Switchback
- Defined in: [The user-level estimate](find-what-time-and-users-do-to-a-test.md#the-user-level-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/global-effect

## Group-sequential test

A group-sequential test is a statistical test whose results are read at a few planned times, and that stops early if a reading passes the limit set for it. The limits keep the chance of a false positive, over all the readings together, at the chosen level.

- Defined in: [Planned looks and alpha spending](stop-early-without-fooling-yourself.md#planned-looks-and-alpha-spending)
- Address: https://rollingedition.com/concepts/experimentation/group-sequential-test

## Guardrail metric

A guardrail metric is a measure that an experiment watches for harm, such as cancellations, while another metric is the one meant to improve. If it gets worse by more than a margin agreed beforehand, the change normally isn't shipped.

- A kind of: Metric
- Comes before: Decision rule
- Defined in: [What the first readout shows](test-one-change-on-the-app.md#what-the-first-readout-shows)
- Address: https://rollingedition.com/concepts/experimentation/guardrail-metric

## Heterogeneous treatment effect

A heterogeneous treatment effect is an effect that isn't the same for everyone, such as a change that helps new users and does nothing for returning ones. A single average over all users hides it.

- Contrasts with: https://rollingedition.com/concepts/causal-inference/average-treatment-effect
- Defined in: [Effects in segments](test-many-metrics-and-variants.md#effects-in-segments)
- Address: https://rollingedition.com/concepts/experimentation/heterogeneous-treatment-effect

## Holdout

In product experiments, a holdout is a small share of users, chosen at random, who don't get a change after it launches to everyone else, often for months. Comparing them with the rest estimates the change's long-term effect.

- Contrasts with: Surrogate metric
- Defined in: [Holdouts and surrogates](find-what-time-and-users-do-to-a-test.md#holdouts-and-surrogates)
- Address: https://rollingedition.com/concepts/experimentation/holdout

## ICC

The intracluster correlation (ICC) is the share of a measure's total variation that lies between groups rather than within them, such as between schools. The higher it is, the less new information each extra member of a group adds.

- Also: intracluster correlation
- Comes before: Cluster randomisation
- Defined in: [Cities as clusters](find-what-time-and-users-do-to-a-test.md#cities-as-clusters)
- Address: https://rollingedition.com/concepts/experimentation/icc

## Intent-to-treat estimate

An intent-to-treat estimate is an experiment's result computed over everyone assigned to each group, whether or not they received or used the change. It keeps the groups comparable, but it dilutes the effect when many people never saw the change.

- Close to: https://rollingedition.com/concepts/causal-inference/intention-to-treat-effect
- Defined in: [The planted crash](assign-users-and-check-the-split.md#the-planted-crash)
- Address: https://rollingedition.com/concepts/experimentation/intent-to-treat-estimate

## Interference

Interference, in an experiment, is when one user's outcome depends on which version other users get, such as when they share the same couriers. Comparing the groups then may not show what giving the change to everyone would do.

- Defined in: [Users who share couriers](find-what-time-and-users-do-to-a-test.md#users-who-share-couriers)
- Address: https://rollingedition.com/concepts/causal-inference/interference

## Layer

A layer, in online experiments, is a group of tests that share out the users, so that no user is in two of them. Tests in different layers split the same users independently, so many can run at once.

- Defined in: [Who counts as in the test](assign-users-and-check-the-split.md#who-counts-as-in-the-test)
- Address: https://rollingedition.com/concepts/experimentation/layer

## Margin

A margin, in an experiment, is the largest worsening that a team will accept in a metric it watches for harm, such as page load time. It's set before the data arrive, so that the result can't influence it.

- Part of: Guardrail metric
- Defined in: [Name one primary metric before the test](choose-and-compute-the-metrics.md#one-primary-metric-decided-first)
- Address: https://rollingedition.com/concepts/experimentation/margin

## Metric

A metric, in an experiment, is a number computed in the same way for every group, such as orders per user, so that the groups can be compared on it. Its definition is written down before the test, so that the results can't shape what is measured.

- Measured from: Arm
- Defined in: [Name one primary metric before the test](choose-and-compute-the-metrics.md#one-primary-metric-decided-first)
- Address: https://rollingedition.com/concepts/experimentation/metric

## Minimum detectable effect

The minimum detectable effect (MDE) is the smallest real effect that a test, given its size and significance level, has a good chance of detecting, usually 80%. Choosing it first lets a team work out how many users the test needs.

- Also: MDE
- Implemented by: tea-tasting 2.0.0
- Defined in: [What a test must detect](size-a-test-before-it-starts.md#what-a-test-must-detect)
- Address: https://rollingedition.com/concepts/experimentation/minimum-detectable-effect

## Multi-armed bandit

A multi-armed bandit, in product testing, is a method that shifts users toward whichever version looks best so far, as results arrive. The aim is to lose less during the test than a fixed split would, but the final estimate is harder to trust.

- Contrasts with: A/B test
- Defined in: [Bandits against a fixed split](test-many-metrics-and-variants.md#bandits-against-a-fixed-split)
- Address: https://rollingedition.com/concepts/experimentation/multi-armed-bandit

## Non-inferiority test

A non-inferiority test checks that a change isn't worse than the current version by more than a small margin agreed beforehand. It passes when the confidence interval rules out any harm larger than that margin.

- Computed from: 95% confidence interval
- Computed from: Margin
- Defined in: [Guardrails as non-inferiority](test-many-metrics-and-variants.md#guardrails-as-non-inferiority)
- Address: https://rollingedition.com/concepts/experimentation/non-inferiority-test

## Novelty effect

A novelty effect is the part of a change's effect that comes from its being new: it starts high and fades as users get used to it. A test that ends too early can then overstate what the change will do in the long run.

- Measured from: Exposed
- Defined in: [Novelty and primacy](find-what-time-and-users-do-to-a-test.md#novelty-and-primacy)
- Address: https://rollingedition.com/concepts/experimentation/novelty-effect

## Null hypothesis

The null hypothesis is a statistical test's starting assumption, usually that there is no real effect or difference, such as between two versions of a page. The test measures how surprising the data would be if that were true.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/null-hypothesis
- Comes before: p-value
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/null-hypothesis

## O'Brien-Fleming-type spending

O'Brien-Fleming-type spending is a rule for sharing out a test's false positive rate when results are checked several times. It makes early stopping hard and keeps most of the rate for the final look, which stays close to an ordinary test.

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

Online evaluation measures a model by what real users do when it serves them, such as whether they buy. Comparing two models fairly takes randomisation, usually of users, as in an A/B test.

- A kind of: A/B test
- Defined in: [Offline accuracy against online effect](test-model-backed-features-and-make-the-call.md#offline-accuracy-against-online-effect)
- Address: https://rollingedition.com/concepts/model-evaluation/online-evaluation

## p-value

A p-value is the probability, if there were no real difference and the test's assumptions held, of measuring a difference at least as large as the one seen. A small one means that chance alone would rarely produce such a result.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/p-value
- Comes before: Significant
- Comes before: Permutation test
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/p-value

## Peeking

Peeking is checking an experiment's results while it is still running and stopping as soon as they look significant, with a test planned for a single look. Each extra look is another chance to be fooled by noise, so false positives become more common.

- Comes before: Group-sequential test
- Defined in: [Peeking at an A/A test](stop-early-without-fooling-yourself.md#peeking-at-an-a-a-test)
- Address: https://rollingedition.com/concepts/experimentation/peeking

## Permutation test

A permutation test is a significance test that shuffles which group each result belongs to, many times, and recomputes the difference each time. The p-value is the share of shuffles whose difference is at least as large as the one observed.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/permutation-test
- Implemented by: scipy 1.18.1
- Defined in: [A test without a formula: the permutation test](tell-a-difference-from-noise.md#a-test-without-a-formula)
- Address: https://rollingedition.com/concepts/experimentation/permutation-test

## Pocock-type spending

Pocock-type spending is a rule for dividing a test's false positive rate among several checks of its results. It sets a similar bar at every look, so stopping early is easier, but the final look is stricter than an ordinary test.

- A kind of: Alpha spending
- Defined in: [Planned looks and alpha spending](stop-early-without-fooling-yourself.md#planned-looks-and-alpha-spending)
- Address: https://rollingedition.com/concepts/experimentation/pocock-spending

## Post-stratification

Post-stratification is an analysis step that splits an experiment's users into groups by a trait the change can't affect, such as country, compares treatment and control within each group, then averages the differences, weighted by group size. It makes the estimate more precise when outcomes differ between the groups.

- Computed from: Covariate
- Defined in: [Stratify by city](reduce-variance-with-what-you-knew.md#stratify-by-city)
- Address: https://rollingedition.com/concepts/experimentation/post-stratification

## Posterior

The posterior is what a Bayesian analysis concludes about an unknown quantity after seeing the data. It is a probability distribution that combines the prior, what was believed beforehand, with the evidence.

- Contrasts with: p-value
- Defined in: [Reading the odds](stop-early-without-fooling-yourself.md#reading-the-odds)
- Address: https://rollingedition.com/concepts/experimentation/posterior

## Potential outcome

A potential outcome is the result a person would have under one condition, such as with a change or without it, whether or not that is the condition they got. Everyone has one for each condition, but only one is ever seen, so effects must be estimated from groups.

- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/causal-inference/potential-outcome

## Power

Power, in statistics, is the chance that a test detects a real effect of a given size. It grows with the number of independent observations, and a test with low power will often miss an effect that is there.

- The same as: https://rollingedition.com/concepts/search-and-recommendation/power
- Computed from: Type II error
- Defined in: [What a test must detect](size-a-test-before-it-starts.md#what-a-test-must-detect)
- Address: https://rollingedition.com/concepts/experimentation/power

## Primary metric

The primary metric is the one measure, chosen before an experiment starts, that the decision about the change rests on. Other metrics can show harm that stops a launch, or help explain the result, but a gain in one of them doesn't make the change a success.

- A kind of: Metric
- Comes before: Decision rule
- Defined in: [What the first readout shows](test-one-change-on-the-app.md#what-the-first-readout-shows)
- Address: https://rollingedition.com/concepts/experimentation/primary-metric

## Ramp-up

A ramp-up is the release of a change to a growing share of users in steps, such as 1%, then 5%, then half, with a check at each step before the next. A fault caught at an early step reaches few people.

- Defined in: [Ramp up in steps](assign-users-and-check-the-split.md#ramp-up-in-steps)
- Address: https://rollingedition.com/concepts/experimentation/ramp-up

## Ratio metric

A ratio metric is a metric that divides one total by another, such as revenue by orders. Because both amounts vary from user to user, its uncertainty can't be computed as if it were a plain average per user.

- Close to: https://rollingedition.com/concepts/data-warehousing/ratio-metric
- A kind of: Metric
- Implemented by: tea-tasting 2.0.0
- Defined in: [Ratio metrics and the delta method](choose-and-compute-the-metrics.md#ratio-metrics-and-the-delta-method)
- Address: https://rollingedition.com/concepts/experimentation/ratio-metric

## Readout

A readout is the written summary of a finished experiment: the plan, the results with their uncertainty, and the decision. The team decides from it whether to ship the change, and keeps it as a record of why.

- Part of: A/B test
- Defined in: [What the first readout shows](test-one-change-on-the-app.md#what-the-first-readout-shows)
- Address: https://rollingedition.com/concepts/experimentation/readout

## Regression adjustment

Regression adjustment is a way to estimate a treatment's effect: fit a regression of the outcome on the treatment and on characteristics measured before it. The treatment's coefficient then compares like with like on those characteristics, which can reduce bias in observational data and noise in experiments.

- Close to: https://rollingedition.com/concepts/causal-inference/regression-adjustment
- Computed from: Covariate
- Implemented by: statsmodels 0.15.0
- Defined in: [Check the adjustment with a regression](reduce-variance-with-what-you-knew.md#regression-adjustment)
- Address: https://rollingedition.com/concepts/experimentation/regression-adjustment

## Regret

Regret is the total outcome that a test loses by giving some users worse options, compared with giving everyone the best one from the start. Tests that shift users toward the better option as they learn aim to keep it low.

- Measured from: Arm
- Defined in: [Bandits against a fixed split](test-many-metrics-and-variants.md#bandits-against-a-fixed-split)
- Address: https://rollingedition.com/concepts/experimentation/regret

## Salt

A salt, in an experiment, is a string added to each user's ID before hashing it to decide which version the user gets. A different salt for each experiment keeps its split of users unrelated to the others'.

- Contrasts with: https://rollingedition.com/concepts/data-engineering/hmac
- Defined in: [Hash users into arms](assign-users-and-check-the-split.md#hash-users-into-arms)
- Address: https://rollingedition.com/concepts/experimentation/salt

## Sample size

The sample size is the number of users or items in an experiment, given for each group or in total, so check which. It should be chosen beforehand, large enough to give the test a good chance of detecting the smallest effect that would matter.

- Computed from: Minimum detectable effect
- Computed from: Power
- Computed from: Significance level
- Implemented by: statsmodels 0.15.0
- Defined in: [What a test must detect](size-a-test-before-it-starts.md#what-a-test-must-detect)
- Address: https://rollingedition.com/concepts/experimentation/sample-size

## Sample-ratio mismatch

A sample-ratio mismatch (SRM) is when an experiment's group sizes differ from the planned split by more than chance explains, such as 52/48 instead of 50/50 over many users. It signals a fault, so the results shouldn't be trusted until the cause is known.

- Also: SRM
- Close to: https://rollingedition.com/concepts/search-and-recommendation/sample-ratio-mismatch
- Measured from: Exposed
- Measured from: Unit
- Comes before: Ramp-up
- Defined in: [Check the split](assign-users-and-check-the-split.md#check-the-split)
- Address: https://rollingedition.com/concepts/experimentation/sample-ratio-mismatch

## Sampling distribution

A sampling distribution is the spread of values that an estimate would take over many repeats of the same study, with only chance differing between them. Its centre is the estimate's average, and its width shows how far from it a single run tends to land.

- Comes before: Standard error
- Defined in: [Re-running the test shows how far an estimate moves](tell-a-difference-from-noise.md#the-spread-of-an-estimate)
- Address: https://rollingedition.com/concepts/experimentation/sampling-distribution

## Semantic layer

A semantic layer is a shared set of definitions, kept between a data warehouse and the tools that query it, that states each metric, dimension and join once. Every report or agent then computes the same metric the same way.

- The same as: https://rollingedition.com/concepts/data-warehousing/semantic-layer
- Defined in: [Metrics as code](choose-and-compute-the-metrics.md#metrics-as-code)
- Address: https://rollingedition.com/concepts/experimentation/semantic-layer

## Sharp null

The sharp null is the hypothesis that a change has no effect on any single unit, not only that the average effect is zero. If it holds, every outcome would have been the same under any other assignment, and randomisation tests rely on that.

- A kind of: Null hypothesis
- Defined in: [Switchbacks](find-what-time-and-users-do-to-a-test.md#switchbacks)
- Address: https://rollingedition.com/concepts/causal-inference/sharp-null

## Significance level

The significance level, written α (alpha), is the chance you accept, before running a test, of calling a difference real when there is none. It's the limit that a test's p-value is compared with, often 0.05.

- Also: alpha, α
- Comes before: Significant
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/significance-level

## Significant

Significant, or statistically significant, describes a result that would be unlikely if there were no real effect: its p-value is below a limit set in advance, often 5%. It doesn't mean that the effect is large or important.

- Also: statistically significant
- Comes before: Type M error
- Comes before: Type S error
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/significant

## Standard error

A standard error is the standard deviation of an estimate across repeated samples: how far one estimate typically lands from the average of them all. For a mean of independent values, it's the standard deviation of the values divided by the square root of their number.

- Close to: https://rollingedition.com/concepts/search-and-recommendation/standard-error
- Defined in: [Standard error and the Welch test by hand](tell-a-difference-from-noise.md#standard-error-and-the-welch-test)
- Address: https://rollingedition.com/concepts/experimentation/standard-error

## Surrogacy

Surrogacy is the assumption that a treatment affects a long-term outcome only through earlier measurements, called surrogates. An effect on something quick to measure, such as first-month use, can stand in for the effect on yearly revenue only if the assumption holds.

- Comes before: Surrogate metric
- Defined in: [Holdouts and surrogates](find-what-time-and-users-do-to-a-test.md#holdouts-and-surrogates)
- Address: https://rollingedition.com/concepts/experimentation/surrogacy

## Surrogate metric

A surrogate metric is a short-term measure chosen to stand in for a long-term outcome that takes too long to observe, such as early activity for a year's spending. It's a sound guide only if a change's effect on it predicts the effect on the outcome.

- A kind of: Metric
- Defined in: [Holdouts and surrogates](find-what-time-and-users-do-to-a-test.md#holdouts-and-surrogates)
- Address: https://rollingedition.com/concepts/experimentation/surrogate-metric

## Switchback

A switchback is an experiment that turns a change on and off over time in the same place, such as a city, in random order, and compares the on and off periods. It's used when users in one place affect each other.

- Defined in: [Switchbacks](find-what-time-and-users-do-to-a-test.md#switchbacks)
- Address: https://rollingedition.com/concepts/experimentation/switchback

## Treatment

The treatment is the change that an experiment tests, such as a new checkout page, and also the group that gets it, which is compared with the control group.

- Also: treatment arm
- Close to: https://rollingedition.com/concepts/search-and-recommendation/treatment
- A kind of: Arm
- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/experimentation/treatment

## Trigger

A trigger, in an experiment, is a condition that users must meet to be counted in the analysis, such as opening the page that changed. It leaves out those whom the change couldn't have affected, whose results would only dilute the effect and add noise. The change mustn't affect who meets it.

- Defined in: [Who counts as in the test](assign-users-and-check-the-split.md#who-counts-as-in-the-test)
- Address: https://rollingedition.com/concepts/experimentation/trigger

## Triggered analysis

A triggered analysis of an experiment counts, in every group, only the users the change could have affected, such as those who reached the changed page. Leaving out everyone else removes noise, so smaller effects can be detected, as long as the change itself doesn't alter who is counted.

- Computed from: Trigger
- Contrasts with: Intent-to-treat estimate
- Defined in: [Trigger the analysis on the stock-out](test-model-backed-features-and-make-the-call.md#trigger-on-the-stock-out)
- Address: https://rollingedition.com/concepts/experimentation/triggered-analysis

## Type I error

A type I error is a false positive: a test finds a significant difference where there is none. When nothing has changed and the test's assumptions hold, the chance of one is the significance level, often 5%.

- Measured from: A/A test
- Comes before: Family-wise error rate
- Contrasts with: Type II error
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/type-i-error

## Type II error

A type II error is a false negative: a test finds no significant difference although there is one. It's more likely when the real difference is small or the data are few, so a result that isn't significant doesn't prove that nothing changed.

- Also: type II error rate
- Defined in: [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say)
- Address: https://rollingedition.com/concepts/experimentation/type-ii-error

## Type M error

A type M error, where M stands for magnitude, is a statistically significant estimate that exaggerates the true effect. The lower a test's power, the larger the exaggeration tends to be, so a win from a small test usually promises too much.

- Also: exaggeration
- Defined in: [Underpowered tests exaggerate](size-a-test-before-it-starts.md#underpowered-tests-exaggerate)
- Address: https://rollingedition.com/concepts/experimentation/type-m-error

## Type S error

A type S error, where S stands for sign, is a statistically significant estimate that points the wrong way, such as a gain from a change that does harm. It's rare when a test has enough users, and becomes more likely as the test's power falls.

- Defined in: [Underpowered tests exaggerate](size-a-test-before-it-starts.md#underpowered-tests-exaggerate)
- Address: https://rollingedition.com/concepts/experimentation/type-s-error

## Unit

The unit of randomisation, or unit, is what an experiment assigns to one group or another, such as a user, a session or a city. Counting a smaller unit as independent, such as each session of an assigned user, usually makes a result look more certain than it is.

- Also: unit of randomisation, randomisation unit
- Comes before: Cluster randomisation
- Defined in: [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question)
- Address: https://rollingedition.com/concepts/experimentation/unit

## Variant

A variant is one of the versions compared in an experiment, such as a page with a new button colour. It usually means a changed version, set against the unchanged one, the control, though some tools count the control as a variant too.

- A kind of: Arm
- Defined in: [Three variants at once](test-many-metrics-and-variants.md#three-variants-at-once)
- Address: https://rollingedition.com/concepts/experimentation/variant

## Wash-out period

A wash-out period is a stretch of time left out of an experiment's analysis right after a switch between treatment and control. It gives the effects of the previous condition time to fade, so less of them leaks into the next one.

- Part of: Block
- Defined in: [Carryover and wash-out](find-what-time-and-users-do-to-a-test.md#carryover-and-wash-out)
- Address: https://rollingedition.com/concepts/experimentation/wash-out-period

## Winner's curse

The winner's curse is the tendency of the best of many measured results to look better than it is, because the one that came out on top was probably also helped by luck. Measured again on new data, it usually drops.

- Close to: https://rollingedition.com/concepts/model-evaluation/winners-curse
- Defined in: [A prior from many tests](stop-early-without-fooling-yourself.md#a-prior-from-many-tests)
- Address: https://rollingedition.com/concepts/experimentation/winners-curse
