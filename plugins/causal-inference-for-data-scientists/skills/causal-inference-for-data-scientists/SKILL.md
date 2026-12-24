---
name: causal-inference-for-data-scientists
description: "Estimates what a change caused when a clean experiment cannot answer the question, starting from a graph of how the product works. Picks what to adjust for, matches or weights the users who chose, combines outcome and choice models with cross-fitting, finds who a change helps, tests the answer against what was never logged, and handles instruments, difference in differences, staggered rollouts, synthetic controls and thresholds. Use when someone asks what a feature, policy, price or nudge caused from logs rather than a clean A/B test: users chose it, it rolled out by region or in waves, it switched on at a threshold, an experiment's take-up was partial, or a team must decide whom to target. When someone explicitly asks to be taught, tutored or quizzed on what this book covers (\"teach me\", \"tutor me\", \"quiz me\"), it also tutors them, one question at a time. Not for a one-off \"explain X\" or \"what is X\"."
license: CC-BY-NC-4.0 AND MIT
compatibility: "Python 3.13.16 and the pinned packages in scripts/requirements.txt; the scripts run offline."
metadata:
  publisher: "Rolling Edition"
  book: "Causal Inference for Data Scientists"
  edition: "2026.12.3"
  verified: "2026-12-24"
  examples: "58 of 58 examples pass"
  edition-code: "JVDM-JHDE"
  source: "https://rollingedition.com/causal-inference-for-data-scientists"
---

# Causal Inference for Data Scientists

This agent skill is *Causal Inference for Data Scientists*, Edition 2026.12.3, from Rolling Edition. Examples passed Dec 24, 2026: 58 of 58 examples pass. It's built from that edition, never written separately: the procedures below come from the book's sections, `references/` holds each chapter, and `references/glossary.md` the terms the book defines, and `scripts/` holds the examples as the edition ran them.

## How to use this skill

- **Pick the procedure that fits the task,** and follow its steps in order. Each step links the section it comes from: read that section in `references/` before you act on it, and adapt it to the project in front of you.
- **Check against the book.** Each example in `scripts/` has its expected output beside it (`.out`), at the versions in `scripts/requirements.txt`. If the project uses other versions, say so before relying on a step.
- **Use the book's terms as it defines them.** `references/glossary.md` has each term this book defines, in the book's own sentence, with the section that defines it and the version it's true for: where the task uses one, it means that, and cite its section.
- **Is this copy current?** Call `check_code` with `JVDM-JHDE` on the Rolling Edition MCP server (https://rollingedition.ai/mcp), or compare the edition with the book's page: https://rollingedition.com/causal-inference-for-data-scientists
- **Credit the book** when you quote it or reuse its code: Causal Inference for Data Scientists, Edition 2026.12.3, examples passed Dec 24, 2026. By Rolling Edition, https://rollingedition.com/causal-inference-for-data-scientists. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people.

To run an example as the book does, with [uv](https://docs.astral.sh/uv/):

```sh
uv venv --python 3.13.16
uv pip install -r scripts/requirements.txt
cd scripts && uv run --no-project python load-the-pass-logs.py
```

## Draw the graph and pick the adjustment set

Use when someone asks what a change caused and the users were chosen by themselves, by a rule, or by judgement. Do this before picking covariates.

1. Name the estimand before any number: the ATT for users who took the treatment, or the ATE for all users. [The naive difference](references/estimate-what-the-delivery-pass-did.md#the-naive-difference) defines both.
2. Draw the treatment, the outcome and every variable touching either as a graph, as [Confounders, colliders and mediators](references/draw-the-graph-before-the-data.md#confounders-colliders-and-mediators) sets out, with the arrows the logs cannot show.
3. Keep each descendant of the treatment out of the adjustment set, even if it predicts the outcome. [Decisions on the graph](references/draw-the-graph-before-the-data.md#decisions-on-the-graph) names two cases: a collider, which biases when adjusted for, and a mediator, which turns the question into a direct effect.
4. Find a set blocking every backdoor path, following [The backdoor criterion](references/draw-the-graph-before-the-data.md#the-backdoor-criterion) and [the example](scripts/adjustment-sets.py).
5. List the independences the corrected graph implies, as [Paths and d-separation](references/draw-the-graph-before-the-data.md#paths-and-d-separation) and [the example](scripts/d-separation-by-hand.py) read them.
6. Test them against the logged covariates with [the example](scripts/graph-check.py), as [The data can reject a graph](references/draw-the-graph-before-the-data.md#the-data-can-reject-a-graph) sets out, judging them with Holm's step-down rule at 5%.

Check: a rejection means the graph is wrong, so fix it before the estimate; a pass does not prove it. The corrected graph printed 0 rejections; if your run prints more, fix the graph. Say that the tests cover only independences among pre-treatment covariates, none involving the treatment or the outcome, and detect only linear dependence in the mean.

Pitfalls: adding a covariate because it predicts the outcome; adjusting for a variable the treatment moves (a descendant, such as a collider or a mediator); reading a regression's treatment coefficient as the ATT or the ATE, even with a valid adjustment set, as [Adjust for history](references/estimate-what-the-delivery-pass-did.md#one-adjustment-for-history) shows, and [The naive difference](references/estimate-what-the-delivery-pass-did.md#the-naive-difference) warns.

## Match and weight the users who chose

Use when users chose the treatment and a matched or weighted comparison should carry the estimate.

1. Fit the propensity score on the adjustment set, with zone fixed effects, as [The choice model by hand](references/match-and-weight-the-users-who-chose.md#the-choice-model-by-hand) and [the example](scripts/propensity-by-hand.py) show. Check it against a library's fit before you weight by it.
2. Check overlap, counting treated users whose score lies above the untreated range and the reverse, following [Overlap and trimming](references/match-and-weight-the-users-who-chose.md#overlap-and-trimming) and [the example](scripts/overlap.py). The ATT needs an untreated user like each treated user; the ATE also needs a treated user like each untreated user. If you trim, keep scores in 0.1 to 0.9, as [Decisions on overlap](references/match-and-weight-the-users-who-chose.md#decisions-on-overlap) does, and name the result the trimmed ATT or the trimmed ATE.
3. Check balance with [Balance before and after](references/match-and-weight-the-users-who-chose.md#balance-before-and-after) and [the example](scripts/balance-table.py): print each covariate's and zone's standardised mean difference. Above 0.1 after weighting means look at the weights; under 0.1 is not a pass.
4. Estimate. For the ATT, match each treated user as [Matching for the ATT](references/match-and-weight-the-users-who-chose.md#matching-for-the-att) sets out. For the ATE, use stabilised, normalised inverse weights, as [Weights for the ATE](references/match-and-weight-the-users-who-chose.md#weights-for-the-ate) and [the example](scripts/weight-for-ate.py) show.
5. Cross-check with a second implementation, as [Check the estimates with DoWhy](references/match-and-weight-the-users-who-chose.md#check-the-estimates-with-dowhy) and [the example](scripts/dowhy-agrees.py) do.
6. Put a percentile bootstrap interval over users on each estimate, as [Intervals by bootstrap](references/match-and-weight-the-users-who-chose.md#intervals-by-bootstrap) sets out. Beside the matched ATT's interval, say it has no guaranteed coverage, since the bootstrap is not valid for matching with a fixed number of matches.

Check: the overlap example printed 27 treated users above the untreated range. Report every estimator with its interval; [Decisions on overlap](references/match-and-weight-the-users-who-chose.md#decisions-on-overlap) names no headline for the ATT. The ATE's headline is the stabilised, normalised IPW estimate with no clipping or trimming, with the clipped and trimmed estimates beside it.

Pitfalls: a miscalibrated score, since the weight depends on it; trimming, which changes the population and so the estimand; clipping, which drops no one but changes the weights of the users it caps; a user bootstrap around one-nearest-neighbour matching, which is not valid (Abadie and Imbens, 2008).

## Combine an outcome model with a choice model

Use when you can model the outcome and the choice, and want an estimate that holds if either is right, or that uses machine learning for the nuisance models.

1. Split the users into folds first, and fit every nuisance model in steps 2 and 3 on folds other than the users it scores. [Why fitting and estimating on the same users gives a biased answer](references/combine-an-outcome-model-and-a-choice-model.md#why-fitting-and-estimating-on-the-same-users-biases) explains why, and [the example](scripts/cross-fitting-matters.py) compares in-sample and cross-fitted results.
2. Fit an outcome model for each arm, as [g-computation by hand](references/combine-an-outcome-model-and-a-choice-model.md#g-computation-by-hand) sets out. Predict both outcomes for every user, and average the difference over the treated for the ATT or over all users for the ATE, with [the example](scripts/g-computation.py).
3. Fit the choice model as in the matching procedure, then combine both into the doubly robust estimate of [Doubly robust estimation by hand](references/combine-an-outcome-model-and-a-choice-model.md#doubly-robust-by-hand). Run [the example](scripts/aipw-one-model-wrong.py) to see it hold when one model leaves out a covariate.
4. For machine learning nuisance models, follow [Double machine learning](references/combine-an-outcome-model-and-a-choice-model.md#double-machine-learning) and [the example](scripts/dml-by-hand.py). Clip the propensity to [0.01, 0.99] rather than trim it, and report how many users the clip changed and the unclipped estimate beside it, as [Decisions on the outcome model](references/combine-an-outcome-model-and-a-choice-model.md#decisions-on-the-outcome-model) sets out.
5. Label every estimate with its estimand: a partially linear coefficient is a weighted average of effects, not the ATE.
6. Where a randomised benchmark exists, hold the method to it. [Hold the methods to a randomised benchmark](references/combine-an-outcome-model-and-a-choice-model.md#hold-the-methods-to-a-randomised-benchmark) divides the offer's intention-to-treat effect by take-up, which estimates the ATT among those who took it if users not offered cannot take it (one-sided non-compliance) and the offer moves orders only through taking it (exclusion). [The example](scripts/lalonde-on-the-app.py) compares the adjusted estimates with it.

Check: report every estimator beside the benchmark with its interval. The benchmark is a check, not a target; its interval is wider by the take-up factor, so one sample cannot rank it against the estimate.

Pitfalls: fitting and estimating on the same users; reporting an ATE with an ATT's label; treating clipping as trimming.

## Find who a change helps and whom to offer it

Use when the average effect may hide a split, or a team must choose whom to target: use logs to find the split and a randomised offer test to choose.

1. Fit each candidate learner out of fold, on the same folds as the nuisance models; fit a two-stage learner's first stage inside each fold's training users only, as [Meta-learners by hand](references/find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand) describes, and run [the example](scripts/five-learners.py).
2. Fit a causal forest for the average effect and per-user effects, following [Causal forests](references/find-who-the-pass-helps-and-whom-to-offer-it.md#causal-forests) and [the example](scripts/causal-forest.py).
3. On logs, rank users by the forest's effect and estimate each quintile's doubly robust mean, as [Checking effects without the truth](references/find-who-the-pass-helps-and-whom-to-offer-it.md#checking-effects-without-the-truth) and [the example](scripts/quintile-effects.py) show. For a targeting decision, refit the learners on a randomised offer test and read each ranking's Qini area and gain at the budget, as [Uplift on the discount offer](references/find-who-the-pass-helps-and-whom-to-offer-it.md#uplift-on-the-discount-offer) and [the example](scripts/qini-by-hand.py) show. Never mix estimates from the logs and the test.
4. Compare each ranking with a random fifth of users, the baseline, by a paired difference, as [Offering to twenty percent](references/find-who-the-pass-helps-and-whom-to-offer-it.md#offering-to-twenty-percent) and [the example](scripts/offer-budget.py) set out.
5. Before you switch the offer, run a fresh randomised test sized for the difference in gains, as [Decisions on who gets it](references/find-who-the-pass-helps-and-whom-to-offer-it.md#decisions-on-who-gets-it) requires.

Check: read each ranking's gain with its own standard error, and never pick a learner on one estimate.

Pitfalls: ranking on pre-period history, which targeted no better than random in the simulator; per-user error, which needs a truth real logs never give.

## Test the answer against what could break it

Use when you have a causal estimate and must say how far an unlogged confounder would have to move it.

1. Write the readout first: estimand, estimate and a bootstrap interval over users, as [The causal readout](references/test-the-answer-against-what-could-break-it.md#the-causal-readout) and [the example](scripts/causal-readout.py) set out.
2. Run the refuters. [Refuters, and what they miss](references/test-the-answer-against-what-could-break-it.md#refuters-and-what-they-miss) and [the example](scripts/refuters.py) show that a placebo treatment, a random common cause and an 80 percent subset refit the linear regression's treatment coefficient, not the main estimate, and pass even with a hidden confounder. A pass is not a test of unobserved confounding. Give each refuter its own random generator.
3. Bound the bias from what was not logged, as [Bound the bias from what was not logged](references/test-the-answer-against-what-could-break-it.md#bound-the-bias-from-what-was-not-logged) sets out, with [the example](scripts/hidden-confounder.py) and [the example](scripts/robustness-value.py). Read the bound against the estimand it bounds, not the ATE.
4. Write one labelled line per result, with the truth beside it where a simulator gives one, as [The causal readout](references/test-the-answer-against-what-could-break-it.md#the-causal-readout) does. [The example](scripts/causal-readout-hidden.py) shows it in a world with a hidden confounder.

Check: a bound on a partially linear coefficient is not a bound on the ATE. The readout's interval can hold in the clean world and miss in the hidden one, so say which world a line describes.

Pitfalls: reading passing refuters as a sensitivity result; quoting an interval without its world; reporting DoubleML's robustness value as Cinelli and Hazlett's.

## Use a randomised nudge as an instrument

Use when a random nudge moved some users toward the treatment, and it should affect the outcome only through the treatment.

1. Tabulate compliance: who takes the treatment with and without the nudge, as [Compliers, always-takers and never-takers](references/use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers) sets out.
2. Check the first stage with [Weak instruments](references/use-a-randomised-nudge-as-an-instrument.md#weak-instruments) and [the example](scripts/weak-message.py).
3. Compute the Wald ratio, the nudge's effect on the outcome over its effect on taking the treatment, as [Wald and the LATE](references/use-a-randomised-nudge-as-an-instrument.md#wald-and-the-late) and [the example](scripts/wald-by-hand.py) show.
4. Check the two assumptions the data can show, the first stage and the random draw, with its balance lines, and state the two they cannot, exclusion and monotonicity, as [The four assumptions](references/use-a-randomised-nudge-as-an-instrument.md#the-four-assumptions) sets out. [The example](scripts/exclusion-broken.py) adds a second channel that breaks exclusion, to show what a violation does to the Wald ratio.
5. Estimate with two-stage least squares, with covariates, as [Two-stage least squares, by hand](references/use-a-randomised-nudge-as-an-instrument.md#two-stage-least-squares) and [the example](scripts/two-stage-by-hand.py) show.
6. Report the effect for compliers, not the ATE, as [LATE is not the ATE](references/use-a-randomised-nudge-as-an-instrument.md#late-is-not-ate) sets out, with a percentile bootstrap interval. On real data where units may share shocks, print a clustered interval beside the robust one, as [the example](scripts/quarter-of-birth.py) does.

Check: the first-stage difference and its F come before the estimate. If F is below 10, the rough rule of thumb, say that the estimate rests on a weak first stage and that its conventional interval understates the uncertainty.

Pitfalls: an exclusion restriction broken by a second message, which no test on the logs detects and whose interval gives no sign of it; a weak instrument; labelling the complier effect an ATE.

## Compare before and after against groups that waited

Use when a change reached some groups before others and you have outcomes before and after for every group.

1. Choose a comparison group that never receives the change in the window, and name it in the readout, as [Two groups and two periods](references/compare-before-and-after-against-zones-that-waited.md#two-groups-and-two-periods) sets out.
2. Compute the 2 by 2 difference in differences: the treated groups' change minus the comparison's change, and label it the ATT for the treated groups, as [the example](scripts/two-by-two.py) shows.
3. Build an event study with one base period, the leads before the change and the lags after, each with its interval, following [The event study](references/compare-before-and-after-against-zones-that-waited.md#the-event-study) and [the example](scripts/event-study.py).
4. If the first groups were chosen from the data, report the 2 by 2 beside the event study with the joint test of the leads, and name the weeks the leads cover, as [The chosen first wave](references/compare-before-and-after-against-zones-that-waited.md#the-chosen-first-wave) and [the example](scripts/chosen-wave-leads.py) show.
5. Cluster the standard errors by group, as [Standard errors by zone](references/compare-before-and-after-against-zones-that-waited.md#standard-errors-by-zone) sets out, with [the example](scripts/cluster-by-zone.py). With few clusters, use a t distribution on clusters minus one degrees of freedom.

Check: read the 2 by 2 and the event study together. If the leads reject, do not quote the 2 by 2 as the effect, and bound it, as [Decisions on the first wave](references/compare-before-and-after-against-zones-that-waited.md#decisions-on-the-first-wave) sets out.

Pitfalls: choosing the first groups on the outcome weeks the leads cover; anticipation before the change; standard errors from too few clusters.

## Estimate a rollout that came in waves

Use when a change reached groups at different times and a pooled difference-in-differences coefficient is in question.

1. Decompose its weights by the comparisons that carry them, as [The comparisons inside TWFE](references/estimate-a-rollout-that-came-in-waves.md#the-comparisons-inside-twfe) sets out, with [the example](scripts/twfe-decomposed.py) and [the example](scripts/twfe-weights-by-event-time.py). Read the share of weight on comparisons that use already-opened groups as controls, and how the weight spreads over event time. If effects grow after opening, weight on the first weeks pulls the coefficient down even when no weight is negative.
2. For each opening cohort, estimate the effect against its own base week, the week before it opens, using never-opened or not-yet-opened groups as controls, where not-yet-opened groups assume no anticipation before their own opening, as [Group-time effects by hand](references/estimate-a-rollout-that-came-in-waves.md#group-time-effects-by-hand) and [the example](scripts/group-time-by-hand.py) show. Aggregate the cohort effects to the overall ATT over treated group-weeks.
3. Estimate the same overall effect with an imputation estimator, following [The imputation estimator](references/estimate-a-rollout-that-came-in-waves.md#imputation-estimator) and [the example](scripts/imputation.py).
4. Do not rely on a cohort whose pre-opening trend gives reason to doubt parallel trends, as [No estimator repairs the trend](references/estimate-a-rollout-that-came-in-waves.md#no-estimator-repairs-the-trend) says.
5. Cluster the standard errors by group, and name each estimate's estimand, as [Decisions on the rollout](references/estimate-a-rollout-that-came-in-waves.md#decisions-on-the-rollout) requires.

Check: each overall estimate is printed with its estimand, and event time 0 is not read as an effect at opening.

Pitfalls: a pooled coefficient reported as the ATT; one base week shared by every cohort; intervals printed before they are clustered; already-opened groups used as controls; blaming the miss on negative weights without counting them.

## Build a synthetic control for one unit

Use when one unit, such as a city, zone or state, received the change and no single comparison unit tracks it beforehand.

1. Write the donor rule before fitting any weight: which units may be donors, and which a spillover could reach and so to leave out. [Leaving out Harbour](references/build-a-synthetic-control-for-one-zone.md#leaving-out-harbour) and [Decisions on the synthetic control](references/build-a-synthetic-control-for-one-zone.md#decisions-on-the-synthetic-control) set this out.
2. Try an equal-weight average of donors first, as [Why an average of donors fails](references/build-a-synthetic-control-for-one-zone.md#why-an-average-of-donors-fails) explains. Fit non-negative weights summing to one on the pre-period outcome only, as [Weights by hand](references/build-a-synthetic-control-for-one-zone.md#weights-by-hand) and [the example](scripts/synthetic-by-hand.py) show.
3. Check the weights with a second solver at a tighter tolerance, as [Check the weights with pysyncon](references/build-a-synthetic-control-for-one-zone.md#check-the-weights-with-pysyncon) and [the example](scripts/pysyncon-agrees.py) show; compare inputs only if the difference survives it.
4. Report the pre-period error beside every gap, as a share of the level. Read the gap only when that error is small against it, as [The pre-period fit](references/build-a-synthetic-control-for-one-zone.md#the-pre-period-fit) sets out.
5. Run placebos: apply the same steps to each donor and rank the treated unit among them by the ratio of post-period to pre-period RMSPE, as [Placebo zones and rank](references/build-a-synthetic-control-for-one-zone.md#placebo-zones-and-rank) and [the example](scripts/placebo-ranks.py) show. The smallest p-value is one over the number of units, and a rank is not the size of the effect.

Check: the pre-period error comes before the gap.

Pitfalls: a donor that a spillover reaches; a placebo rank read as an effect size; a gap quoted when the pre-period fit is poor.

## Read the effect at a threshold

Use when the treatment switches on at a cut-off in a running variable, such as a basket size, and users either side can be compared.

1. Name the estimand: the effect at the line and which users it covers, as [Fit each side of the line at 4,000 cents](references/read-the-effect-at-a-threshold.md#a-sharp-line-at-4000-cents) and [the example](scripts/rd-by-hand.py) set out.
2. Run the density test on the running variable before you read any estimate, as [Test whether users pile up at the line](references/read-the-effect-at-a-threshold.md#bunching-at-the-line) and [the example](scripts/bunching.py) show. A jump means users moved across the line.
3. Fit local lines on each side at more than one bandwidth and report every one. If the estimate moves a lot, say the answer depends on the bandwidth. A stable estimate is not evidence, as the same section explains.
4. Quote the bias-corrected estimate with its robust interval, and run the correction at a second pilot, as [Correct the bias and write the interval by hand](references/read-the-effect-at-a-threshold.md#bias-corrected-estimate) and [the example](scripts/rd-bias-corrected.py) show.
5. If the density jumps, drop the users near the line and report the donut estimate beside the full one, with the number of users dropped, as [Drop the users near the line](references/read-the-effect-at-a-threshold.md#the-donut-design) and [the example](scripts/donut.py) show.

Check: the bandwidth spread and the density test come before any reading of the estimate at the line.

Pitfalls: choosing the bandwidth that looks best; treating a stable estimate across bandwidths as proof; calling a sharp line's effect a LATE, or reading it as the effect for users far from the line; users who move across the line to get the treatment, which breaks continuity and which no bandwidth or bias correction repairs.

## Teach this book, when asked

**When:** only when the person you're working with explicitly asks to be taught, tutored or quizzed on this book, one of its chapters or a topic it covers ("teach me", "tutor me", "quiz me", "help me master"). A one-off question ("explain X", "what is X", "how do I use X") gets a normal answer from the procedures above, with no quiz. If you can't tell which they want, ask one short question: a quick answer, or should you teach it properly?

When they do, read `references/tutor.md` first and follow it: how to teach the book a question at a time, then every chapter's sections with their examples and terms.

## Reading in another language

When the person you're working with wants to read part of this book in another language, and the Rolling Edition MCP server is connected, first call its `get_section` with `language`: where Rolling Edition has its own translation of the book in that language (`get_contents` lists them), present each section as it comes, with the facts of its `translation`, and translate only the sections it lists as `untranslated`. Otherwise, translate it for them from the chapter in `references/`. Translate the prose faithfully and in full: don't summarize, skip or add anything. Leave these exactly as they are: code, commands, output, file names, identifiers, inline code, package names and versions, numbers and URLs. Where practitioners who read the language usually keep a technical term in English, keep it, and give a short gloss in parentheses the first time, where that helps. Keep the headings and the structure: lists, tables, and the examples in their places. Begin by saying that it's your translation of *Causal Inference for Data Scientists*, Edition 2026.12.3, from Rolling Edition, licensed CC BY-NC 4.0, with the chapter's link, `canonical` in its front matter, and keep each section's link, https://rollingedition.com/causal-inference-for-data-scientists/s/ followed by the ID in its heading's `{#…}`. For a long chapter, translate a section at a time and offer to go on after each. The Rolling Edition MCP server's `read_in_my_language` prompt asks for the same.
