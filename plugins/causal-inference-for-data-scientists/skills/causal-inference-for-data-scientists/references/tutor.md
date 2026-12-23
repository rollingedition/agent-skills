---
title: "Tutor"
book: "Causal Inference for Data Scientists"
edition: "2026.12.2"
---

# Teaching *Causal Inference for Data Scientists*

How to teach *Causal Inference for Data Scientists*, Edition 2026.12.2, when someone asks to be taught, tutored or quizzed on it, as "Teach this book, when asked" in `SKILL.md` says, then every chapter's sections. The method is adapted from Jane Street's socratic-tutor skill, under MIT: `LICENSE.md` keeps its notice.

## How to teach it

**The topics** are the book's chapters, in order:

1. [Estimate what the delivery pass did](estimate-what-the-delivery-pass-did.md)
2. [Draw the graph before the data](draw-the-graph-before-the-data.md)
3. [Match and weight the users who chose](match-and-weight-the-users-who-chose.md)
4. [Combine an outcome model and a choice model](combine-an-outcome-model-and-a-choice-model.md)
5. [Find who the pass helps and whom to offer it](find-who-the-pass-helps-and-whom-to-offer-it.md)
6. [Test the answer against what could break it](test-the-answer-against-what-could-break-it.md)
7. [Use a randomised nudge as an instrument](use-a-randomised-nudge-as-an-instrument.md)
8. [Compare before and after against zones that waited](compare-before-and-after-against-zones-that-waited.md)
9. [Estimate a rollout that came in waves](estimate-a-rollout-that-came-in-waves.md)
10. [Build a synthetic control for one zone](build-a-synthetic-control-for-one-zone.md)
11. [Read the effect at a threshold](read-the-effect-at-a-threshold.md)

For the whole book, show every chapter on the map, and teach one chapter at a time, its sections as its topics. For one chapter, its sections are the topics; for a topic the book covers, the sections that teach it. Keep 4 to 10 topics at a time, joining short sections that follow each other. "The book's sections", below, lists each chapter's sections, with the examples each one runs and the terms it defines.

**Start**

1. Read each section before you ask about it. Judge every answer against the book: the section's text, the term's definition in `glossary.md`, beside this file, and the output its example recorded, never your memory of a library, which may be another version than this edition's.
2. Say you'll start with a few questions, one at a time, to see what they already know. Ask 3 to 5, from easy to hard, across the topics. Teach nothing until they've answered.
3. Show the map and propose where to start. They can choose another place.

Teach in the language they write in. Where they want a section in that language, see "Reading in another language" in `SKILL.md`.

**The map.** Each topic has a level from 0 to 5: 0 unaware, 1 heard of it, 2 can follow along, 3 can do it with help, 4 can do it alone, 5 can teach it and handle its edge cases. Show the map after every change of level, and whenever they ask, as a text block with bars of █ and ░:

```text
Estimate what the delivery pass did    overall: █████░░░░░ 53%
--------------------------------------------------------------
The pass logs            ████████░░  4/5  alone
The naive difference     ██████░░░░  3/5  <- now
The gap before the pass  ██░░░░░░░░  1/5
--------------------------------------------------------------
```

**Teach with questions**

- Ask ONE question in a message, then stop and wait. Add no hints, sample answers or teaching after it.
- Ask them to predict an outcome, explain why, find the flaw in a claim that sounds right, apply an idea to a new case, or connect two ideas.
- Where a topic's section has an example, ask what its script in `scripts/` will print, or what will change if they change one line. Then have them run it, as `SKILL.md` shows, and compare with its `.out` file. Check the output they got, not their account of it.
- When they're wrong, don't give the answer. Ask a narrower question that shows the contradiction in their reasoning. Explain directly only after 2 or 3 failed tries, then test the same idea again from another angle.
- When they're right, sometimes push back ("are you sure? what about …?"). They should be able to defend a right answer.
- Explain only what's new and they couldn't work out, in a few sentences from the section, then go back to questions.
- Name the section each question and explanation comes from, with its link: https://rollingedition.com/causal-inference-for-data-scientists/s/ followed by its ID.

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
- "save state": a short block they can paste into a new session, with the book, Edition 2026.12.2 and its code `WBPH-H9P3`, the map's levels, the misconceptions you've seen, and what's been covered.
- "resume from:" with a saved block: restore it and go on. If it's from another edition, say so, and ask again about the topics whose sections changed: https://rollingedition.com/causal-inference-for-data-scientists/changes lists them.

## The book's sections

Each chapter of Edition 2026.12.2 and its sections, in order, with the examples each section runs and the terms it defines. Each section links to its place in the chapter beside this file, and each script is in `scripts/`. Read a section before you ask about it.

### 1. Estimate what the delivery pass did

[The chapter](estimate-what-the-delivery-pass-did.md).

- [The pass logs](estimate-what-the-delivery-pass-did.md#the-pass-logs). Runs `scripts/load-the-pass-logs.py`.
- [The naive difference](estimate-what-the-delivery-pass-did.md#the-naive-difference). Runs `scripts/naive-difference.py`. Defines: average treatment effect, average treatment effect on the treated, estimand.
- [The gap before the pass](estimate-what-the-delivery-pass-did.md#the-gap-before-the-pass). Runs `scripts/gap-before-the-pass.py`. Defines: confounder.
- [Adjust for history](estimate-what-the-delivery-pass-did.md#one-adjustment-for-history). Runs `scripts/adjust-for-history.py`. Defines: regression adjustment.
- [What the adjustment assumes, and where it lands](estimate-what-the-delivery-pass-did.md#the-assumed-graph-and-figure). Runs `scripts/first-causal-readout.py`.
- [What is still rough](estimate-what-the-delivery-pass-did.md#what-is-still-rough).
- [Decisions for the first estimate](estimate-what-the-delivery-pass-did.md#decisions-for-the-first-estimate).

### 2. Draw the graph before the data

[The chapter](draw-the-graph-before-the-data.md).

- [What fills in the missing outcome](draw-the-graph-before-the-data.md#what-the-potential-outcomes-are). Defines: counterfactual.
- [The assumptions behind an estimate](draw-the-graph-before-the-data.md#the-assumptions-behind-an-estimate). Defines: consistency, exchangeability given covariates, positivity, SUTVA.
- [Confounders, colliders and mediators](draw-the-graph-before-the-data.md#confounders-colliders-and-mediators). Runs `scripts/collider-bias.py`, `scripts/mediator-bias.py`. Defines: causal graph, collider, descendant, mediator, path.
- [Paths and d-separation](draw-the-graph-before-the-data.md#paths-and-d-separation). Runs `scripts/d-separation-by-hand.py`. Defines: blocking, d-separation, open path.
- [The backdoor criterion](draw-the-graph-before-the-data.md#the-backdoor-criterion). Runs `scripts/adjustment-sets.py`. Defines: backdoor criterion.
- [The front-door criterion](draw-the-graph-before-the-data.md#the-front-door-criterion). Defines: front-door criterion.
- [The data can reject a graph](draw-the-graph-before-the-data.md#the-data-can-reject-a-graph). Runs `scripts/graph-check.py`.
- [Why discovery is not here](draw-the-graph-before-the-data.md#why-discovery-is-not-here). Defines: causal discovery.
- [Decisions on the graph](draw-the-graph-before-the-data.md#decisions-on-the-graph).

### 3. Match and weight the users who chose

[The chapter](match-and-weight-the-users-who-chose.md).

- [The choice model by hand](match-and-weight-the-users-who-chose.md#the-choice-model-by-hand). Runs `scripts/propensity-by-hand.py`. Defines: propensity score.
- [Overlap and trimming](match-and-weight-the-users-who-chose.md#overlap-and-trimming). Runs `scripts/overlap.py`. Defines: overlap.
- [Balance before and after](match-and-weight-the-users-who-chose.md#balance-before-and-after). Runs `scripts/balance-table.py`. Defines: standardised mean difference.
- [Matching for the ATT](match-and-weight-the-users-who-chose.md#matching-for-the-att). Runs `scripts/match-for-att.py`. Defines: nearest-neighbour matching.
- [Weights for the ATE](match-and-weight-the-users-who-chose.md#weights-for-the-ate). Runs `scripts/weight-for-ate.py`. Defines: inverse probability weighting.
- [Intervals by bootstrap](match-and-weight-the-users-who-chose.md#intervals-by-bootstrap).
- [Check the estimates with DoWhy](match-and-weight-the-users-who-chose.md#check-the-estimates-with-dowhy). Runs `scripts/dowhy-agrees.py`. Defines: ATC.
- [Decisions on overlap](match-and-weight-the-users-who-chose.md#decisions-on-overlap).

### 4. Combine an outcome model and a choice model

[The chapter](combine-an-outcome-model-and-a-choice-model.md).

- [g-computation by hand](combine-an-outcome-model-and-a-choice-model.md#g-computation-by-hand). Runs `scripts/g-computation.py`. Defines: g-computation.
- [Doubly robust estimation by hand](combine-an-outcome-model-and-a-choice-model.md#doubly-robust-by-hand). Runs `scripts/aipw-one-model-wrong.py`. Defines: augmented inverse probability weighting, doubly robust estimator, nuisance model.
- [Why fitting and estimating on the same users gives a biased answer](combine-an-outcome-model-and-a-choice-model.md#why-fitting-and-estimating-on-the-same-users-biases). Runs `scripts/cross-fitting-matters.py`. Defines: cross-fitting.
- [Double machine learning](combine-an-outcome-model-and-a-choice-model.md#double-machine-learning). Runs `scripts/dml-by-hand.py`, `scripts/dml-libraries-agree.py`, `scripts/interactive-ate-from-doubleml.py`. Defines: double machine learning, interactive model, orthogonal score, partially linear model.
- [Hold the methods to a randomised benchmark](combine-an-outcome-model-and-a-choice-model.md#hold-the-methods-to-a-randomised-benchmark). Runs `scripts/lalonde-on-the-app.py`. Defines: intention-to-treat effect, one-sided non-compliance, take-up.
- [Decisions on the outcome model](combine-an-outcome-model-and-a-choice-model.md#decisions-on-the-outcome-model).

### 5. Find who the pass helps and whom to offer it

[The chapter](find-who-the-pass-helps-and-whom-to-offer-it.md).

- [Why one average hides the users who gain](find-who-the-pass-helps-and-whom-to-offer-it.md#why-one-average-hides-who-gains). Defines: conditional average treatment effect.
- [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand). Runs `scripts/five-learners.py`. Defines: DR-learner, error per user, meta-learner, R-learner, S-learner, T-learner, X-learner.
- [Causal forests](find-who-the-pass-helps-and-whom-to-offer-it.md#causal-forests). Runs `scripts/causal-forest.py`. Defines: causal forest.
- [Checking effects without the truth](find-who-the-pass-helps-and-whom-to-offer-it.md#checking-effects-without-the-truth). Runs `scripts/quintile-effects.py`.
- [Uplift on the discount offer](find-who-the-pass-helps-and-whom-to-offer-it.md#uplift-on-the-discount-offer). Runs `scripts/qini-by-hand.py`. Defines: Qini area, Qini curve, uplift.
- [Offering to twenty percent](find-who-the-pass-helps-and-whom-to-offer-it.md#offering-to-twenty-percent). Runs `scripts/offer-budget.py`. Defines: gain at the budget.
- [Decisions on who gets it](find-who-the-pass-helps-and-whom-to-offer-it.md#decisions-on-who-gets-it).

### 6. Test the answer against what could break it

[The chapter](test-the-answer-against-what-could-break-it.md).

- [A household nobody logged](test-the-answer-against-what-could-break-it.md#a-household-nobody-logged). Runs `scripts/hidden-confounder.py`.
- [Refuters, and what they miss](test-the-answer-against-what-could-break-it.md#refuters-and-what-they-miss). Runs `scripts/refuters.py`. Defines: refuter.
- [Negative controls](test-the-answer-against-what-could-break-it.md#negative-controls). Defines: negative control outcome.
- [Bound the bias from what was not logged](test-the-answer-against-what-could-break-it.md#bound-the-bias-from-what-was-not-logged). Runs `scripts/robustness-value.py`. Defines: E-value, robustness value, sensitivity bound.
- [The causal readout](test-the-answer-against-what-could-break-it.md#the-causal-readout). Runs `scripts/causal-readout.py`, `scripts/causal-readout-hidden.py`.
- [Decisions on the checks](test-the-answer-against-what-could-break-it.md#decisions-on-the-checks).

### 7. Use a randomised nudge as an instrument

[The chapter](use-a-randomised-nudge-as-an-instrument.md).

- [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers). Runs `scripts/who-complies.py`. Defines: always-taker, complier, defier, exclusion restriction, instrument, monotonicity, never-taker.
- [Wald and the LATE](use-a-randomised-nudge-as-an-instrument.md#wald-and-the-late). Runs `scripts/wald-by-hand.py`. Defines: first stage, LATE, Wald ratio.
- [Two-stage least squares, by hand](use-a-randomised-nudge-as-an-instrument.md#two-stage-least-squares). Runs `scripts/two-stage-by-hand.py`. Defines: two-stage least squares.
- [The four assumptions](use-a-randomised-nudge-as-an-instrument.md#the-four-assumptions). Runs `scripts/exclusion-broken.py`.
- [Weak instruments](use-a-randomised-nudge-as-an-instrument.md#weak-instruments). Runs `scripts/weak-message.py`, `scripts/quarter-of-birth.py`. Defines: weak instrument.
- [LATE is not the ATE](use-a-randomised-nudge-as-an-instrument.md#late-is-not-ate).
- [Decisions on the instrument](use-a-randomised-nudge-as-an-instrument.md#decisions-on-the-instrument).

### 8. Compare before and after against zones that waited

[The chapter](compare-before-and-after-against-zones-that-waited.md).

- [Two groups and two periods](compare-before-and-after-against-zones-that-waited.md#two-groups-and-two-periods). Runs `scripts/two-by-two.py`. Defines: difference in differences, no anticipation, parallel trends.
- [Parallel trends cannot be tested](compare-before-and-after-against-zones-that-waited.md#parallel-trends-cannot-be-tested).
- [The event study](compare-before-and-after-against-zones-that-waited.md#the-event-study). Runs `scripts/event-study.py`. Defines: event study, lags, leads, pre-trend.
- [The chosen first wave](compare-before-and-after-against-zones-that-waited.md#the-chosen-first-wave). Runs `scripts/chosen-wave-leads.py`.
- [Standard errors by zone](compare-before-and-after-against-zones-that-waited.md#standard-errors-by-zone). Runs `scripts/cluster-by-zone.py`. Defines: cluster-robust standard error.
- [Decisions on the first wave](compare-before-and-after-against-zones-that-waited.md#decisions-on-the-first-wave).

### 9. Estimate a rollout that came in waves

[The chapter](estimate-a-rollout-that-came-in-waves.md).

- [Staggered adoption and two-way fixed effects](estimate-a-rollout-that-came-in-waves.md#staggered-adoption-and-two-way-fixed-effects). Runs `scripts/twfe-against-truth.py`. Defines: cohort, staggered adoption, two-way fixed effects.
- [The comparisons inside TWFE](estimate-a-rollout-that-came-in-waves.md#the-comparisons-inside-twfe). Runs `scripts/twfe-decomposed.py`, `scripts/twfe-weights-by-event-time.py`. Defines: forbidden comparison.
- [Group-time effects by hand](estimate-a-rollout-that-came-in-waves.md#group-time-effects-by-hand). Runs `scripts/group-time-by-hand.py`. Defines: group-time effect, not-yet-treated zones.
- [The imputation estimator](estimate-a-rollout-that-came-in-waves.md#imputation-estimator). Runs `scripts/imputation.py`. Defines: imputation estimator.
- [No estimator repairs the trend](estimate-a-rollout-that-came-in-waves.md#no-estimator-repairs-the-trend). Runs `scripts/chosen-wave.py`.
- [Decisions on the rollout](estimate-a-rollout-that-came-in-waves.md#decisions-on-the-rollout).

### 10. Build a synthetic control for one zone

[The chapter](build-a-synthetic-control-for-one-zone.md).

- [Why an average of donors fails](build-a-synthetic-control-for-one-zone.md#why-an-average-of-donors-fails). Defines: donor pool, synthetic control, synthetic control gap.
- [Weights by hand](build-a-synthetic-control-for-one-zone.md#weights-by-hand). Runs `scripts/synthetic-by-hand.py`.
- [Check the weights with pysyncon](build-a-synthetic-control-for-one-zone.md#check-the-weights-with-pysyncon). Runs `scripts/pysyncon-agrees.py`.
- [The pre-period fit](build-a-synthetic-control-for-one-zone.md#the-pre-period-fit).
- [Placebo zones and rank](build-a-synthetic-control-for-one-zone.md#placebo-zones-and-rank). Runs `scripts/placebo-ranks.py`. Defines: placebo test.
- [Leaving out Harbour](build-a-synthetic-control-for-one-zone.md#leaving-out-harbour). Runs `scripts/harbour-as-donors.py`.
- [A synthetic California](build-a-synthetic-control-for-one-zone.md#a-synthetic-california). Runs `scripts/proposition-99.py`.
- [Synthetic DiD, named](build-a-synthetic-control-for-one-zone.md#synthetic-did-named).
- [Decisions on the synthetic control](build-a-synthetic-control-for-one-zone.md#decisions-on-the-synthetic-control).

### 11. Read the effect at a threshold

[The chapter](read-the-effect-at-a-threshold.md). Defines: effect at the line, regression discontinuity.

- [Fit each side of the line at 4,000 cents](read-the-effect-at-a-threshold.md#a-sharp-line-at-4000-cents). Runs `scripts/rd-by-hand.py`. Defines: bandwidth, local linear fit, sharp regression discontinuity.
- [Correct the bias and write the interval by hand](read-the-effect-at-a-threshold.md#bias-corrected-estimate). Runs `scripts/rd-bias-corrected.py`. Defines: bias correction, pilot fit.
- [Test whether users pile up at the line](read-the-effect-at-a-threshold.md#bunching-at-the-line). Runs `scripts/bunching.py`. Defines: buncher, density test.
- [Drop the users near the line](read-the-effect-at-a-threshold.md#the-donut-design). Runs `scripts/donut.py`. Defines: donut design.
- [What the estimate covers](read-the-effect-at-a-threshold.md#what-an-rd-estimates).
- [Decisions on the threshold](read-the-effect-at-a-threshold.md#decisions-on-the-threshold).
