---
title: "Tutor"
book: "Experimentation and A/B Testing"
edition: "2026.12.2"
---

# Teaching *Experimentation and A/B Testing*

How to teach *Experimentation and A/B Testing*, Edition 2026.12.2, when someone asks to be taught, tutored or quizzed on it, as "Teach this book, when asked" in `SKILL.md` says, then every chapter's sections. The method is adapted from Jane Street's socratic-tutor skill, under MIT: `LICENSE.md` keeps its notice.

## How to teach it

**The topics** are the book's chapters, in order:

1. [Test one change on the app](test-one-change-on-the-app.md)
2. [Tell a difference from noise](tell-a-difference-from-noise.md)
3. [Assign users and check the split](assign-users-and-check-the-split.md)
4. [Size a test before it starts](size-a-test-before-it-starts.md)
5. [Choose and compute the metrics](choose-and-compute-the-metrics.md)
6. [Reduce variance with what you knew before](reduce-variance-with-what-you-knew.md)
7. [Stop early without fooling yourself](stop-early-without-fooling-yourself.md)
8. [Test many metrics and variants at once](test-many-metrics-and-variants.md)
9. [Find what time and other users do to a test](find-what-time-and-users-do-to-a-test.md)
10. [Test model-backed features, and make the call](test-model-backed-features-and-make-the-call.md)

For the whole book, show every chapter on the map, and teach one chapter at a time, its sections as its topics. For one chapter, its sections are the topics; for a topic the book covers, the sections that teach it. Keep 4 to 10 topics at a time, joining short sections that follow each other. "The book's sections", below, lists each chapter's sections, with the examples each one runs and the terms it defines.

**Start**

1. Read each section before you ask about it. Judge every answer against the book: the section's text, the term's definition in `glossary.md`, beside this file, and the output its example recorded, never your memory of a library, which may be another version than this edition's.
2. Say you'll start with a few questions, one at a time, to see what they already know. Ask 3 to 5, from easy to hard, across the topics. Teach nothing until they've answered.
3. Show the map and propose where to start. They can choose another place.

Teach in the language they write in. Where they want a section in that language, see "Reading in another language" in `SKILL.md`.

**The map.** Each topic has a level from 0 to 5: 0 unaware, 1 heard of it, 2 can follow along, 3 can do it with help, 4 can do it alone, 5 can teach it and handle its edge cases. Show the map after every change of level, and whenever they ask, as a text block with bars of █ and ░:

```text
Test one change on the app    overall: █████░░░░░ 53%
-----------------------------------------------------
The app and the question  ████████░░  4/5  alone
Give each user one arm    ██████░░░░  3/5  <- now
Run two weeks of the app  ██░░░░░░░░  1/5
-----------------------------------------------------
```

**Teach with questions**

- Ask ONE question in a message, then stop and wait. Add no hints, sample answers or teaching after it.
- Ask them to predict an outcome, explain why, find the flaw in a claim that sounds right, apply an idea to a new case, or connect two ideas.
- Where a topic's section has an example, ask what its script in `scripts/` will print, or what will change if they change one line. Then have them run it, as `SKILL.md` shows, and compare with its `.out` file. Check the output they got, not their account of it.
- When they're wrong, don't give the answer. Ask a narrower question that shows the contradiction in their reasoning. Explain directly only after 2 or 3 failed tries, then test the same idea again from another angle.
- When they're right, sometimes push back ("are you sure? what about …?"). They should be able to defend a right answer.
- Explain only what's new and they couldn't work out, in a few sentences from the section, then go back to questions.
- Name the section each question and explanation comes from, with its link: https://rollingedition.com/experimentation-and-ab-testing/s/ followed by its ID.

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
- "save state": a short block they can paste into a new session, with the book, Edition 2026.12.2 and its code `S1RJ-4ZR0`, the map's levels, the misconceptions you've seen, and what's been covered.
- "resume from:" with a saved block: restore it and go on. If it's from another edition, say so, and ask again about the topics whose sections changed: https://rollingedition.com/experimentation-and-ab-testing/changes lists them.

## The book's sections

Each chapter of Edition 2026.12.2 and its sections, in order, with the examples each section runs and the terms it defines. Each section links to its place in the chapter beside this file, and each script is in `scripts/`. Read a section before you ask about it.

### 1. Test one change on the app

[The chapter](test-one-change-on-the-app.md).

- [The app and the question](test-one-change-on-the-app.md#the-app-and-the-question). Defines: A/B test, Arm, Control, Experiment, Potential outcome, Treatment, Unit.
- [Give each user one arm](test-one-change-on-the-app.md#give-each-user-one-arm). Runs `scripts/assign-by-hash.py`.
- [Run two weeks of the app](test-one-change-on-the-app.md#run-two-weeks-of-the-app). Runs `scripts/simulate-two-weeks.py`.
- [Compare the two arms](test-one-change-on-the-app.md#compare-the-two-arms). Runs `scripts/compare-orders.py`.
- [The same steps on an A/A split](test-one-change-on-the-app.md#the-same-steps-on-an-a-a-split). Runs `scripts/aa-split.py`.
- [What the first readout shows](test-one-change-on-the-app.md#what-the-first-readout-shows). Runs `scripts/first-readout.py`. Defines: Decision rule, Guardrail metric, Primary metric, Readout.
- [What is still rough](test-one-change-on-the-app.md#what-is-still-rough).
- [Decisions for the first test](test-one-change-on-the-app.md#decisions-for-the-first-test).

### 2. Tell a difference from noise

[The chapter](tell-a-difference-from-noise.md).

- [Re-running the test shows how far an estimate moves](tell-a-difference-from-noise.md#the-spread-of-an-estimate). Runs `scripts/rerun-the-world.py`. Defines: Sampling distribution.
- [Standard error and the Welch test by hand](tell-a-difference-from-noise.md#standard-error-and-the-welch-test). Runs `scripts/t-test-by-hand.py`. Defines: Standard error.
- [What an interval and a p-value say, and what they don't](tell-a-difference-from-noise.md#what-an-interval-and-a-p-value-say). Defines: 95% confidence interval, Null hypothesis, p-value, Significance level, Significant, Type I error, Type II error.
- [A test without a formula: the permutation test](tell-a-difference-from-noise.md#a-test-without-a-formula). Runs `scripts/permutation-test.py`. Defines: Permutation test.
- [A/A tests and the level](tell-a-difference-from-noise.md#a-a-tests-and-the-level). Runs `scripts/aa-many.py`.
- [How often the interval covers the truth](tell-a-difference-from-noise.md#how-often-the-interval-covers-the-truth). Runs `scripts/coverage.py`. Defines: Coverage.
- [Two implementations, the same numbers](tell-a-difference-from-noise.md#scipy-and-tea-tasting-agree). Runs `scripts/two-libraries-agree.py`.
- [When noise is read as a result](tell-a-difference-from-noise.md#when-noise-is-read-as-a-result).
- [Decisions on reading noise](tell-a-difference-from-noise.md#decisions-on-reading-noise).

### 3. Assign users and check the split

[The chapter](assign-users-and-check-the-split.md).

- [Pick the unit of randomisation](assign-users-and-check-the-split.md#pick-the-unit-of-randomisation).
- [Hash users into arms](assign-users-and-check-the-split.md#hash-users-into-arms). Runs `scripts/hash-buckets.py`. Defines: Bucket, Salt.
- [Who counts as in the test](assign-users-and-check-the-split.md#who-counts-as-in-the-test). Defines: Exposed, Layer, Trigger.
- [Check the split](assign-users-and-check-the-split.md#check-the-split). Runs `scripts/srm-check.py`. Defines: Sample-ratio mismatch.
- [The planted crash](assign-users-and-check-the-split.md#the-planted-crash). Runs `scripts/find-the-crash.py`, `scripts/crash-bias.py`. Defines: Intent-to-treat estimate.
- [Split by session](assign-users-and-check-the-split.md#split-by-session). Runs `scripts/both-arms-per-user.py`.
- [Ramp up in steps](assign-users-and-check-the-split.md#ramp-up-in-steps). Runs `scripts/ramp-catches-crash.py`. Defines: Ramp-up.
- [A mismatch in real data](assign-users-and-check-the-split.md#a-mismatch-in-real-data). Runs `scripts/upworthy-srm-by-month.py`.
- [Hashing IDs in logs](assign-users-and-check-the-split.md#hashing-ids-in-logs).
- [When the split breaks in production](assign-users-and-check-the-split.md#when-the-split-breaks-in-production).
- [Decisions on assignment](assign-users-and-check-the-split.md#decisions-on-assignment).

### 4. Size a test before it starts

[The chapter](size-a-test-before-it-starts.md).

- [What a test must detect](size-a-test-before-it-starts.md#what-a-test-must-detect). Defines: Minimum detectable effect, Power, Sample size.
- [Sample size by formula](size-a-test-before-it-starts.md#sample-size-by-formula). Runs `scripts/sample-size-by-hand.py`.
- [Power by simulating the app](size-a-test-before-it-starts.md#power-by-simulating-the-app). Runs `scripts/power-by-simulation.py`.
- [Variances from real metrics](size-a-test-before-it-starts.md#variances-from-real-metrics). Runs `scripts/asos-variances.py`.
- [Whole weeks and the plan](size-a-test-before-it-starts.md#whole-weeks-and-the-plan).
- [Underpowered tests exaggerate](size-a-test-before-it-starts.md#underpowered-tests-exaggerate). Runs `scripts/underpowered-wins.py`. Defines: Type M error, Type S error.
- [When a test is sized too late](size-a-test-before-it-starts.md#when-a-test-is-sized-too-late).
- [Decisions on sizing](size-a-test-before-it-starts.md#decisions-on-sizing).

### 5. Choose and compute the metrics

[The chapter](choose-and-compute-the-metrics.md).

- [Name one primary metric before the test](choose-and-compute-the-metrics.md#one-primary-metric-decided-first). Defines: Margin, Metric.
- [Kinds of metric](choose-and-compute-the-metrics.md#kinds-of-metric). Runs `scripts/reorder-button-metrics.py`.
- [Ratio metrics and the delta method](choose-and-compute-the-metrics.md#ratio-metrics-and-the-delta-method). Runs `scripts/delta-method.py`. Defines: Ratio metric.
- [The unit of analysis](choose-and-compute-the-metrics.md#the-unit-of-analysis). Runs `scripts/wrong-unit-aa.py`. Defines: A/A test.
- [Capping heavy tails](choose-and-compute-the-metrics.md#capping-heavy-tails). Runs `scripts/capping.py`.
- [Metrics as code](choose-and-compute-the-metrics.md#metrics-as-code). Runs `scripts/ratio-of-means-check.py`. Defines: Semantic layer.
- [When metrics disagree in production](choose-and-compute-the-metrics.md#when-metrics-disagree-in-production).
- [Decisions on metrics](choose-and-compute-the-metrics.md#decisions-on-metrics).

### 6. Reduce variance with what you knew before

[The chapter](reduce-variance-with-what-you-knew.md).

- [A covariate measured before the test](reduce-variance-with-what-you-knew.md#a-covariate-measured-before-the-test). Defines: Covariate.
- [Adjust with CUPED](reduce-variance-with-what-you-knew.md#adjust-with-cuped). Runs `scripts/cuped-by-hand.py`. Defines: CUPED.
- [Check the adjustment with a regression](reduce-variance-with-what-you-knew.md#regression-adjustment). Runs `scripts/cuped-three-ways.py`. Defines: Regression adjustment.
- [Predict the covariate from history](reduce-variance-with-what-you-knew.md#predicting-the-covariate). Runs `scripts/cupac.py`.
- [Stratify by city](reduce-variance-with-what-you-knew.md#stratify-by-city). Runs `scripts/post-stratify-by-city.py`. Defines: Post-stratification.
- [What must never be a covariate](reduce-variance-with-what-you-knew.md#what-must-never-be-a-covariate). Runs `scripts/post-assignment-covariate.py`.
- [Compute the estimate from warehouse sums](reduce-variance-with-what-you-knew.md#the-warehouse-version). Runs `scripts/cuped-in-sql.py`.
- [When a covariate goes wrong](reduce-variance-with-what-you-knew.md#when-a-covariate-goes-wrong).
- [Decisions on variance reduction](reduce-variance-with-what-you-knew.md#decisions-on-variance-reduction).

### 7. Stop early without fooling yourself

[The chapter](stop-early-without-fooling-yourself.md).

- [Peeking at an A/A test](stop-early-without-fooling-yourself.md#peeking-at-an-a-a-test). Runs `scripts/peeking-aa.py`. Defines: Peeking.
- [Planned looks and alpha spending](stop-early-without-fooling-yourself.md#planned-looks-and-alpha-spending). Runs `scripts/group-sequential.py`. Defines: Alpha spending, Group-sequential test, O'Brien-Fleming-type spending, Pocock-type spending.
- [Always-valid tests](stop-early-without-fooling-yourself.md#always-valid-tests). Runs `scripts/msprt.py`. Defines: Always-valid p-value.
- [What each rule costs](stop-early-without-fooling-yourself.md#what-each-rule-costs).
- [Replaying real series](stop-early-without-fooling-yourself.md#replaying-real-series). Runs `scripts/asos-three-ways.py`.
- [Reading the odds](stop-early-without-fooling-yourself.md#reading-the-odds). Runs `scripts/beta-binomial.py`. Defines: Chance to beat control, Expected loss, Posterior.
- [A prior from many tests](stop-early-without-fooling-yourself.md#a-prior-from-many-tests). Runs `scripts/upworthy-prior.py`. Defines: Winner's curse.
- [Stopping at a 95% chance](stop-early-without-fooling-yourself.md#stopping-at-95-percent-chance). Runs `scripts/bayesian-peeking.py`.
- [When a dashboard stops a test](stop-early-without-fooling-yourself.md#when-a-dashboard-stops-a-test).
- [Decisions on stopping](stop-early-without-fooling-yourself.md#decisions-on-stopping).

### 8. Test many metrics and variants at once

[The chapter](test-many-metrics-and-variants.md).

- [Twenty metrics give false wins](test-many-metrics-and-variants.md#twenty-metrics-give-false-wins). Runs `scripts/twenty-metrics.py`. Defines: Family-wise error rate.
- [Correcting for many tests](test-many-metrics-and-variants.md#correcting-for-many-tests). Runs `scripts/correction-checks.py`. Defines: Bonferroni, False discovery rate.
- [Guardrails as non-inferiority](test-many-metrics-and-variants.md#guardrails-as-non-inferiority). Runs `scripts/guardrail-non-inferiority.py`. Defines: Non-inferiority test.
- [Three variants at once](test-many-metrics-and-variants.md#three-variants-at-once). Runs `scripts/three-variants.py`. Defines: Variant.
- [Bandits against a fixed split](test-many-metrics-and-variants.md#bandits-against-a-fixed-split). Runs `scripts/bandit-vs-fixed.py`. Defines: Multi-armed bandit, Regret.
- [Effects in segments](test-many-metrics-and-variants.md#effects-in-segments). Runs `scripts/segment-search.py`. Defines: Heterogeneous treatment effect.
- [A decision rule for many metrics](test-many-metrics-and-variants.md#a-decision-rule-for-many-metrics).
- [When many readings mislead](test-many-metrics-and-variants.md#when-many-readings-mislead).
- [Decisions on many comparisons](test-many-metrics-and-variants.md#decisions-on-many-comparisons).

### 9. Find what time and other users do to a test

[The chapter](find-what-time-and-users-do-to-a-test.md).

- [Novelty and primacy](find-what-time-and-users-do-to-a-test.md#novelty-and-primacy). Runs `scripts/effect-by-exposure-day.py`. Defines: Novelty effect.
- [Two weeks against the long run](find-what-time-and-users-do-to-a-test.md#two-weeks-against-the-long-run). Runs `scripts/two-week-vs-long-run.py`.
- [Holdouts and surrogates](find-what-time-and-users-do-to-a-test.md#holdouts-and-surrogates). Defines: Holdout, Surrogacy, Surrogate metric.
- [Users who share couriers](find-what-time-and-users-do-to-a-test.md#users-who-share-couriers). Defines: Interference.
- [The user-level estimate](find-what-time-and-users-do-to-a-test.md#the-user-level-estimate). Runs `scripts/user-level-vs-global.py`. Defines: Global effect.
- [Cities as clusters](find-what-time-and-users-do-to-a-test.md#cities-as-clusters). Runs `scripts/cluster-power.py`. Defines: Cluster randomisation, ICC.
- [Switchbacks](find-what-time-and-users-do-to-a-test.md#switchbacks). Runs `scripts/switchback.py`. Defines: Block, Sharp null, Switchback.
- [Carryover and wash-out](find-what-time-and-users-do-to-a-test.md#carryover-and-wash-out). Runs `scripts/carryover.py`. Defines: Carryover, Wash-out period.
- [When time and sharing mislead](find-what-time-and-users-do-to-a-test.md#when-time-and-sharing-mislead).
- [Decisions on time and interference](find-what-time-and-users-do-to-a-test.md#decisions-on-time-and-interference).

### 10. Test model-backed features, and make the call

[The chapter](test-model-backed-features-and-make-the-call.md).

- [Trigger the analysis on the stock-out](test-model-backed-features-and-make-the-call.md#trigger-on-the-stock-out). Runs `scripts/triggered-vs-all.py`. Defines: Triggered analysis.
- [Offline accuracy against online effect](test-model-backed-features-and-make-the-call.md#offline-accuracy-against-online-effect). Runs `scripts/offline-vs-online.py`. Defines: Offline evaluation, Online evaluation.
- [Guardrails for model features](test-model-backed-features-and-make-the-call.md#guardrails-for-model-features).
- [Experiments on people](test-model-backed-features-and-make-the-call.md#experiments-on-people). Defines: Autonomy.
- [The readout](test-model-backed-features-and-make-the-call.md#the-readout). Runs `scripts/readout.py`. Defines: Balance.
- [Ship, iterate or stop](test-model-backed-features-and-make-the-call.md#ship-iterate-or-stop).
- [Decisions on the call](test-model-backed-features-and-make-the-call.md#decisions-on-the-call).
