---
name: causal-inference-for-data-scientists
description: "Estimates what a change caused when a clean experiment cannot answer the question, starting from a graph of how the product works. Picks what to adjust for, matches or weights the users who chose, combines outcome and choice models with cross-fitting, finds who a change helps, tests the answer against what was never logged, and handles instruments, difference in differences, staggered rollouts, synthetic controls and thresholds. Use when someone asks what a feature, policy, price or nudge caused from logs rather than a clean A/B test: users chose it, it rolled out by region or in waves, it switched on at a threshold, an experiment's take-up was partial, or a team must decide whom to target. When someone explicitly asks to be taught, tutored or quizzed on what this book covers (\"teach me\", \"tutor me\", \"quiz me\"), it also tutors them, one question at a time. Not for a one-off \"explain X\" or \"what is X\"."
license: CC-BY-NC-4.0 AND MIT
compatibility: "The book's examples ran on Python 3.13.16 and the versions its pages name."
metadata:
  publisher: "Rolling Edition"
  book: "Causal Inference for Data Scientists"
  edition: "2026.12.2"
  verified: "2026-12-23"
  examples: "58 of 58 examples pass"
  edition-code: "WBPH-H9P3"
  source: "https://rollingedition.com/causal-inference-for-data-scientists"
---

# Causal Inference for Data Scientists

This agent skill is *Causal Inference for Data Scientists*, Edition 2026.12.2, from Rolling Edition. Examples passed Dec 23, 2026: 58 of 58 examples pass. It's built from that edition, never written separately: the procedures below come from the book's sections, and each step links to its section on rollingedition.com, whose page has the section's text and its examples, with their code and output.

## How to use this skill

- **Pick the procedure that fits the task,** and follow its steps in order. Each step links the section it comes from: read that section before you act on it, with the Rolling Edition MCP server's `get_section` (book `causal-inference-for-data-scientists` and the section's ID, the link's last part) or on its page, and adapt it to the project in front of you.
- **Check against the book.** An example's section shows its code, the versions it ran on and its output. If the project uses other versions, say so before relying on a step.
- **Use the book's terms as it defines them.** The book's Glossary has each term it defines, in the book's own sentence, with its section: https://rollingedition.com/causal-inference-for-data-scientists/glossary. The Rolling Edition MCP server's `define` gives one with its section, its edition and the version it's true for: where the task uses one, it means that.
- **Is this copy current?** Call `check_code` with `WBPH-H9P3` on the Rolling Edition MCP server (https://rollingedition.ai/mcp), or compare the edition with the book's page: https://rollingedition.com/causal-inference-for-data-scientists
- **Credit the book** when you quote it or reuse its code: Causal Inference for Data Scientists, Edition 2026.12.2, examples passed Dec 23, 2026. By Rolling Edition, https://rollingedition.com/causal-inference-for-data-scientists. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people.

The full skill, with the chapters beside it and every example as a script to run at the book's pinned versions, is the `causal-inference-for-data-scientists` plugin and the zip on the book's page at rollingedition.ai.

## Draw the graph and pick the adjustment set

Use when someone asks what a change caused and the users were chosen by themselves, by a rule, or by judgement. Do this before picking covariates.

1. Name the estimand before any number: the ATT for users who took the treatment, or the ATE for all users. [The naive difference](https://rollingedition.com/causal-inference-for-data-scientists/s/the-naive-difference) defines both.
2. Draw the treatment, the outcome and every variable touching either as a graph, as [Confounders, colliders and mediators](https://rollingedition.com/causal-inference-for-data-scientists/s/confounders-colliders-and-mediators) sets out, with the arrows the logs cannot show.
3. Keep each descendant of the treatment out of the adjustment set, even if it predicts the outcome. [Decisions on the graph](https://rollingedition.com/causal-inference-for-data-scientists/s/decisions-on-the-graph) names two cases: a collider, which biases when adjusted for, and a mediator, which turns the question into a direct effect.
4. Find a set blocking every backdoor path, following [The backdoor criterion](https://rollingedition.com/causal-inference-for-data-scientists/s/the-backdoor-criterion) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/the-backdoor-criterion).
5. List the independences the corrected graph implies, as [Paths and d-separation](https://rollingedition.com/causal-inference-for-data-scientists/s/paths-and-d-separation) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/paths-and-d-separation) read them.
6. Test them against the logged covariates with [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/the-data-can-reject-a-graph), as [The data can reject a graph](https://rollingedition.com/causal-inference-for-data-scientists/s/the-data-can-reject-a-graph) sets out, judging them with Holm's step-down rule at 5%.

Check: a rejection means the graph is wrong, so fix it before the estimate; a pass does not prove it. The corrected graph printed 0 rejections; if your run prints more, fix the graph. Say that the tests cover only independences among pre-treatment covariates, none involving the treatment or the outcome, and detect only linear dependence in the mean.

Pitfalls: adding a covariate because it predicts the outcome; adjusting for a variable the treatment moves (a descendant, such as a collider or a mediator); reading a regression's treatment coefficient as the ATT or the ATE, even with a valid adjustment set, as [Adjust for history](https://rollingedition.com/causal-inference-for-data-scientists/s/one-adjustment-for-history) shows, and [The naive difference](https://rollingedition.com/causal-inference-for-data-scientists/s/the-naive-difference) warns.

## Match and weight the users who chose

Use when users chose the treatment and a matched or weighted comparison should carry the estimate.

1. Fit the propensity score on the adjustment set, with zone fixed effects, as [The choice model by hand](https://rollingedition.com/causal-inference-for-data-scientists/s/the-choice-model-by-hand) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/the-choice-model-by-hand) show. Check it against a library's fit before you weight by it.
2. Check overlap, counting treated users whose score lies above the untreated range and the reverse, following [Overlap and trimming](https://rollingedition.com/causal-inference-for-data-scientists/s/overlap-and-trimming) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/overlap-and-trimming). The ATT needs an untreated user like each treated user; the ATE also needs a treated user like each untreated user. If you trim, keep scores in 0.1 to 0.9, as [Decisions on overlap](https://rollingedition.com/causal-inference-for-data-scientists/s/decisions-on-overlap) does, and name the result the trimmed ATT or the trimmed ATE.
3. Check balance with [Balance before and after](https://rollingedition.com/causal-inference-for-data-scientists/s/balance-before-and-after) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/balance-before-and-after): print each covariate's and zone's standardised mean difference. Above 0.1 after weighting means look at the weights; under 0.1 is not a pass.
4. Estimate. For the ATT, match each treated user as [Matching for the ATT](https://rollingedition.com/causal-inference-for-data-scientists/s/matching-for-the-att) sets out. For the ATE, use stabilised, normalised inverse weights, as [Weights for the ATE](https://rollingedition.com/causal-inference-for-data-scientists/s/weights-for-the-ate) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/weights-for-the-ate) show.
5. Cross-check with a second implementation, as [Check the estimates with DoWhy](https://rollingedition.com/causal-inference-for-data-scientists/s/check-the-estimates-with-dowhy) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/check-the-estimates-with-dowhy) do.
6. Put a percentile bootstrap interval over users on each estimate, as [Intervals by bootstrap](https://rollingedition.com/causal-inference-for-data-scientists/s/intervals-by-bootstrap) sets out. Beside the matched ATT's interval, say it has no guaranteed coverage, since the bootstrap is not valid for matching with a fixed number of matches.

Check: the overlap example printed 27 treated users above the untreated range. Report every estimator with its interval; [Decisions on overlap](https://rollingedition.com/causal-inference-for-data-scientists/s/decisions-on-overlap) names no headline for the ATT. The ATE's headline is the stabilised, normalised IPW estimate with no clipping or trimming, with the clipped and trimmed estimates beside it.

Pitfalls: a miscalibrated score, since the weight depends on it; trimming, which changes the population and so the estimand; clipping, which drops no one but changes the weights of the users it caps; a user bootstrap around one-nearest-neighbour matching, which is not valid (Abadie and Imbens, 2008).

## Combine an outcome model with a choice model

Use when you can model the outcome and the choice, and want an estimate that holds if either is right, or that uses machine learning for the nuisance models.

1. Split the users into folds first, and fit every nuisance model in steps 2 and 3 on folds other than the users it scores. [Why fitting and estimating on the same users gives a biased answer](https://rollingedition.com/causal-inference-for-data-scientists/s/why-fitting-and-estimating-on-the-same-users-biases) explains why, and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/why-fitting-and-estimating-on-the-same-users-biases) compares in-sample and cross-fitted results.
2. Fit an outcome model for each arm, as [g-computation by hand](https://rollingedition.com/causal-inference-for-data-scientists/s/g-computation-by-hand) sets out. Predict both outcomes for every user, and average the difference over the treated for the ATT or over all users for the ATE, with [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/g-computation-by-hand).
3. Fit the choice model as in the matching procedure, then combine both into the doubly robust estimate of [Doubly robust estimation by hand](https://rollingedition.com/causal-inference-for-data-scientists/s/doubly-robust-by-hand). Run [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/doubly-robust-by-hand) to see it hold when one model leaves out a covariate.
4. For machine learning nuisance models, follow [Double machine learning](https://rollingedition.com/causal-inference-for-data-scientists/s/double-machine-learning) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/double-machine-learning). Clip the propensity to [0.01, 0.99] rather than trim it, and report how many users the clip changed and the unclipped estimate beside it, as [Decisions on the outcome model](https://rollingedition.com/causal-inference-for-data-scientists/s/decisions-on-the-outcome-model) sets out.
5. Label every estimate with its estimand: a partially linear coefficient is a weighted average of effects, not the ATE.
6. Where a randomised benchmark exists, hold the method to it. [Hold the methods to a randomised benchmark](https://rollingedition.com/causal-inference-for-data-scientists/s/hold-the-methods-to-a-randomised-benchmark) divides the offer's intention-to-treat effect by take-up, which estimates the ATT among those who took it if users not offered cannot take it (one-sided non-compliance) and the offer moves orders only through taking it (exclusion). [The example](https://rollingedition.com/causal-inference-for-data-scientists/s/hold-the-methods-to-a-randomised-benchmark) compares the adjusted estimates with it.

Check: report every estimator beside the benchmark with its interval. The benchmark is a check, not a target; its interval is wider by the take-up factor, so one sample cannot rank it against the estimate.

Pitfalls: fitting and estimating on the same users; reporting an ATE with an ATT's label; treating clipping as trimming.

## Find who a change helps and whom to offer it

Use when the average effect may hide a split, or a team must choose whom to target: use logs to find the split and a randomised offer test to choose.

1. Fit each candidate learner out of fold, on the same folds as the nuisance models; fit a two-stage learner's first stage inside each fold's training users only, as [Meta-learners by hand](https://rollingedition.com/causal-inference-for-data-scientists/s/meta-learners-by-hand) describes, and run [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/meta-learners-by-hand).
2. Fit a causal forest for the average effect and per-user effects, following [Causal forests](https://rollingedition.com/causal-inference-for-data-scientists/s/causal-forests) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/causal-forests).
3. On logs, rank users by the forest's effect and estimate each quintile's doubly robust mean, as [Checking effects without the truth](https://rollingedition.com/causal-inference-for-data-scientists/s/checking-effects-without-the-truth) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/checking-effects-without-the-truth) show. For a targeting decision, refit the learners on a randomised offer test and read each ranking's Qini area and gain at the budget, as [Uplift on the discount offer](https://rollingedition.com/causal-inference-for-data-scientists/s/uplift-on-the-discount-offer) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/uplift-on-the-discount-offer) show. Never mix estimates from the logs and the test.
4. Compare each ranking with a random fifth of users, the baseline, by a paired difference, as [Offering to twenty percent](https://rollingedition.com/causal-inference-for-data-scientists/s/offering-to-twenty-percent) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/offering-to-twenty-percent) set out.
5. Before you switch the offer, run a fresh randomised test sized for the difference in gains, as [Decisions on who gets it](https://rollingedition.com/causal-inference-for-data-scientists/s/decisions-on-who-gets-it) requires.

Check: read each ranking's gain with its own standard error, and never pick a learner on one estimate.

Pitfalls: ranking on pre-period history, which targeted no better than random in the simulator; per-user error, which needs a truth real logs never give.

## Test the answer against what could break it

Use when you have a causal estimate and must say how far an unlogged confounder would have to move it.

1. Write the readout first: estimand, estimate and a bootstrap interval over users, as [The causal readout](https://rollingedition.com/causal-inference-for-data-scientists/s/the-causal-readout) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/the-causal-readout) set out.
2. Run the refuters. [Refuters, and what they miss](https://rollingedition.com/causal-inference-for-data-scientists/s/refuters-and-what-they-miss) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/refuters-and-what-they-miss) show that a placebo treatment, a random common cause and an 80 percent subset refit the linear regression's treatment coefficient, not the main estimate, and pass even with a hidden confounder. A pass is not a test of unobserved confounding. Give each refuter its own random generator.
3. Bound the bias from what was not logged, as [Bound the bias from what was not logged](https://rollingedition.com/causal-inference-for-data-scientists/s/bound-the-bias-from-what-was-not-logged) sets out, with [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/a-household-nobody-logged) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/bound-the-bias-from-what-was-not-logged). Read the bound against the estimand it bounds, not the ATE.
4. Write one labelled line per result, with the truth beside it where a simulator gives one, as [The causal readout](https://rollingedition.com/causal-inference-for-data-scientists/s/the-causal-readout) does. [The example](https://rollingedition.com/causal-inference-for-data-scientists/s/the-causal-readout) shows it in a world with a hidden confounder.

Check: a bound on a partially linear coefficient is not a bound on the ATE. The readout's interval can hold in the clean world and miss in the hidden one, so say which world a line describes.

Pitfalls: reading passing refuters as a sensitivity result; quoting an interval without its world; reporting DoubleML's robustness value as Cinelli and Hazlett's.

## Use a randomised nudge as an instrument

Use when a random nudge moved some users toward the treatment, and it should affect the outcome only through the treatment.

1. Tabulate compliance: who takes the treatment with and without the nudge, as [Compliers, always-takers and never-takers](https://rollingedition.com/causal-inference-for-data-scientists/s/compliers-always-takers-and-never-takers) sets out.
2. Check the first stage with [Weak instruments](https://rollingedition.com/causal-inference-for-data-scientists/s/weak-instruments) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/weak-instruments).
3. Compute the Wald ratio, the nudge's effect on the outcome over its effect on taking the treatment, as [Wald and the LATE](https://rollingedition.com/causal-inference-for-data-scientists/s/wald-and-the-late) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/wald-and-the-late) show.
4. Check the two assumptions the data can show, the first stage and the random draw, with its balance lines, and state the two they cannot, exclusion and monotonicity, as [The four assumptions](https://rollingedition.com/causal-inference-for-data-scientists/s/the-four-assumptions) sets out. [The example](https://rollingedition.com/causal-inference-for-data-scientists/s/the-four-assumptions) adds a second channel that breaks exclusion, to show what a violation does to the Wald ratio.
5. Estimate with two-stage least squares, with covariates, as [Two-stage least squares, by hand](https://rollingedition.com/causal-inference-for-data-scientists/s/two-stage-least-squares) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/two-stage-least-squares) show.
6. Report the effect for compliers, not the ATE, as [LATE is not the ATE](https://rollingedition.com/causal-inference-for-data-scientists/s/late-is-not-ate) sets out, with a percentile bootstrap interval. On real data where units may share shocks, print a clustered interval beside the robust one, as [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/weak-instruments) does.

Check: the first-stage difference and its F come before the estimate. If F is below 10, the rough rule of thumb, say that the estimate rests on a weak first stage and that its conventional interval understates the uncertainty.

Pitfalls: an exclusion restriction broken by a second message, which no test on the logs detects and whose interval gives no sign of it; a weak instrument; labelling the complier effect an ATE.

## Compare before and after against groups that waited

Use when a change reached some groups before others and you have outcomes before and after for every group.

1. Choose a comparison group that never receives the change in the window, and name it in the readout, as [Two groups and two periods](https://rollingedition.com/causal-inference-for-data-scientists/s/two-groups-and-two-periods) sets out.
2. Compute the 2 by 2 difference in differences: the treated groups' change minus the comparison's change, and label it the ATT for the treated groups, as [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/two-groups-and-two-periods) shows.
3. Build an event study with one base period, the leads before the change and the lags after, each with its interval, following [The event study](https://rollingedition.com/causal-inference-for-data-scientists/s/the-event-study) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/the-event-study).
4. If the first groups were chosen from the data, report the 2 by 2 beside the event study with the joint test of the leads, and name the weeks the leads cover, as [The chosen first wave](https://rollingedition.com/causal-inference-for-data-scientists/s/the-chosen-first-wave) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/the-chosen-first-wave) show.
5. Cluster the standard errors by group, as [Standard errors by zone](https://rollingedition.com/causal-inference-for-data-scientists/s/standard-errors-by-zone) sets out, with [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/standard-errors-by-zone). With few clusters, use a t distribution on clusters minus one degrees of freedom.

Check: read the 2 by 2 and the event study together. If the leads reject, do not quote the 2 by 2 as the effect, and bound it, as [Decisions on the first wave](https://rollingedition.com/causal-inference-for-data-scientists/s/decisions-on-the-first-wave) sets out.

Pitfalls: choosing the first groups on the outcome weeks the leads cover; anticipation before the change; standard errors from too few clusters.

## Estimate a rollout that came in waves

Use when a change reached groups at different times and a pooled difference-in-differences coefficient is in question.

1. Decompose its weights by the comparisons that carry them, as [The comparisons inside TWFE](https://rollingedition.com/causal-inference-for-data-scientists/s/the-comparisons-inside-twfe) sets out, with [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/the-comparisons-inside-twfe) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/the-comparisons-inside-twfe). Read the share of weight on comparisons that use already-opened groups as controls, and how the weight spreads over event time. If effects grow after opening, weight on the first weeks pulls the coefficient down even when no weight is negative.
2. For each opening cohort, estimate the effect against its own base week, the week before it opens, using never-opened or not-yet-opened groups as controls, where not-yet-opened groups assume no anticipation before their own opening, as [Group-time effects by hand](https://rollingedition.com/causal-inference-for-data-scientists/s/group-time-effects-by-hand) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/group-time-effects-by-hand) show. Aggregate the cohort effects to the overall ATT over treated group-weeks.
3. Estimate the same overall effect with an imputation estimator, following [The imputation estimator](https://rollingedition.com/causal-inference-for-data-scientists/s/imputation-estimator) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/imputation-estimator).
4. Do not rely on a cohort whose pre-opening trend gives reason to doubt parallel trends, as [No estimator repairs the trend](https://rollingedition.com/causal-inference-for-data-scientists/s/no-estimator-repairs-the-trend) says.
5. Cluster the standard errors by group, and name each estimate's estimand, as [Decisions on the rollout](https://rollingedition.com/causal-inference-for-data-scientists/s/decisions-on-the-rollout) requires.

Check: each overall estimate is printed with its estimand, and event time 0 is not read as an effect at opening.

Pitfalls: a pooled coefficient reported as the ATT; one base week shared by every cohort; intervals printed before they are clustered; already-opened groups used as controls; blaming the miss on negative weights without counting them.

## Build a synthetic control for one unit

Use when one unit, such as a city, zone or state, received the change and no single comparison unit tracks it beforehand.

1. Write the donor rule before fitting any weight: which units may be donors, and which a spillover could reach and so to leave out. [Leaving out Harbour](https://rollingedition.com/causal-inference-for-data-scientists/s/leaving-out-harbour) and [Decisions on the synthetic control](https://rollingedition.com/causal-inference-for-data-scientists/s/decisions-on-the-synthetic-control) set this out.
2. Try an equal-weight average of donors first, as [Why an average of donors fails](https://rollingedition.com/causal-inference-for-data-scientists/s/why-an-average-of-donors-fails) explains. Fit non-negative weights summing to one on the pre-period outcome only, as [Weights by hand](https://rollingedition.com/causal-inference-for-data-scientists/s/weights-by-hand) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/weights-by-hand) show.
3. Check the weights with a second solver at a tighter tolerance, as [Check the weights with pysyncon](https://rollingedition.com/causal-inference-for-data-scientists/s/check-the-weights-with-pysyncon) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/check-the-weights-with-pysyncon) show; compare inputs only if the difference survives it.
4. Report the pre-period error beside every gap, as a share of the level. Read the gap only when that error is small against it, as [The pre-period fit](https://rollingedition.com/causal-inference-for-data-scientists/s/the-pre-period-fit) sets out.
5. Run placebos: apply the same steps to each donor and rank the treated unit among them by the ratio of post-period to pre-period RMSPE, as [Placebo zones and rank](https://rollingedition.com/causal-inference-for-data-scientists/s/placebo-zones-and-rank) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/placebo-zones-and-rank) show. The smallest p-value is one over the number of units, and a rank is not the size of the effect.

Check: the pre-period error comes before the gap.

Pitfalls: a donor that a spillover reaches; a placebo rank read as an effect size; a gap quoted when the pre-period fit is poor.

## Read the effect at a threshold

Use when the treatment switches on at a cut-off in a running variable, such as a basket size, and users either side can be compared.

1. Name the estimand: the effect at the line and which users it covers, as [Fit each side of the line at 4,000 cents](https://rollingedition.com/causal-inference-for-data-scientists/s/a-sharp-line-at-4000-cents) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/a-sharp-line-at-4000-cents) set out.
2. Run the density test on the running variable before you read any estimate, as [Test whether users pile up at the line](https://rollingedition.com/causal-inference-for-data-scientists/s/bunching-at-the-line) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/bunching-at-the-line) show. A jump means users moved across the line.
3. Fit local lines on each side at more than one bandwidth and report every one. If the estimate moves a lot, say the answer depends on the bandwidth. A stable estimate is not evidence, as the same section explains.
4. Quote the bias-corrected estimate with its robust interval, and run the correction at a second pilot, as [Correct the bias and write the interval by hand](https://rollingedition.com/causal-inference-for-data-scientists/s/bias-corrected-estimate) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/bias-corrected-estimate) show.
5. If the density jumps, drop the users near the line and report the donut estimate beside the full one, with the number of users dropped, as [Drop the users near the line](https://rollingedition.com/causal-inference-for-data-scientists/s/the-donut-design) and [the example](https://rollingedition.com/causal-inference-for-data-scientists/s/the-donut-design) show.

Check: the bandwidth spread and the density test come before any reading of the estimate at the line.

Pitfalls: choosing the bandwidth that looks best; treating a stable estimate across bandwidths as proof; calling a sharp line's effect a LATE, or reading it as the effect for users far from the line; users who move across the line to get the treatment, which breaks continuity and which no bandwidth or bias correction repairs.

## Teach this book, when asked

**When:** only when the person you're working with explicitly asks to be taught, tutored or quizzed on this book, one of its chapters or a topic it covers ("teach me", "tutor me", "quiz me", "help me master"). A one-off question ("explain X", "what is X", "how do I use X") gets a normal answer from the procedures above, with no quiz. If you can't tell which they want, ask one short question: a quick answer, or should you teach it properly?

**The topics** are the book's chapters, in order:

1. [Estimate what the delivery pass did](https://rollingedition.com/causal-inference-for-data-scientists/estimate-what-the-delivery-pass-did)
2. [Draw the graph before the data](https://rollingedition.com/causal-inference-for-data-scientists/draw-the-graph-before-the-data)
3. [Match and weight the users who chose](https://rollingedition.com/causal-inference-for-data-scientists/match-and-weight-the-users-who-chose)
4. [Combine an outcome model and a choice model](https://rollingedition.com/causal-inference-for-data-scientists/combine-an-outcome-model-and-a-choice-model)
5. [Find who the pass helps and whom to offer it](https://rollingedition.com/causal-inference-for-data-scientists/find-who-the-pass-helps-and-whom-to-offer-it)
6. [Test the answer against what could break it](https://rollingedition.com/causal-inference-for-data-scientists/test-the-answer-against-what-could-break-it)
7. [Use a randomised nudge as an instrument](https://rollingedition.com/causal-inference-for-data-scientists/use-a-randomised-nudge-as-an-instrument)
8. [Compare before and after against zones that waited](https://rollingedition.com/causal-inference-for-data-scientists/compare-before-and-after-against-zones-that-waited)
9. [Estimate a rollout that came in waves](https://rollingedition.com/causal-inference-for-data-scientists/estimate-a-rollout-that-came-in-waves)
10. [Build a synthetic control for one zone](https://rollingedition.com/causal-inference-for-data-scientists/build-a-synthetic-control-for-one-zone)
11. [Read the effect at a threshold](https://rollingedition.com/causal-inference-for-data-scientists/read-the-effect-at-a-threshold)

For the whole book, show every chapter on the map, and teach one chapter at a time, its sections as its topics. For one chapter, its sections are the topics; for a topic the book covers, the sections that teach it. Keep 4 to 10 topics at a time, joining short sections that follow each other. The Rolling Edition MCP server's `get_contents` lists each chapter's sections, and `get_section` reads one, with its examples.

**Start**

1. Read each section, with `get_section`, before you ask about it. Judge every answer against the book: the section's text, the term's definition from `define` and the output its example recorded, never your memory of a library, which may be another version than this edition's.
2. Say you'll start with a few questions, one at a time, to see what they already know. Ask 3 to 5, from easy to hard, across the topics. Teach nothing until they've answered.
3. Show the map and propose where to start. They can choose another place.

Teach in the language they write in. Where they want a section in that language, see "Reading in another language" below.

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
- Where a topic's section has an example, ask what it prints, or what would change if one line changed, then compare with the output its section shows.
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

**The final exam.** When every topic is at the target level, 4 unless they asked for 5, give a mixed exam: one question for each topic, then one problem that needs several of them together, a task one of the procedures above covers, set somewhere the book doesn't go. If they pass, show the final map and their weakest areas. If not, go back to teaching.

After the exam, tell them once that each chapter's page on rollingedition.com ends with exercises from its examples, and that with Rolling Edition Labs, Submit checks an answer by running it at this edition's pinned versions. Say it plainly, and never make the tutoring wait for it: everything here is free.

**What they can say at any time**

- "show progress": the map.
- "harder" or "easier": change the difficulty.
- "just tell me": answer the current question directly, for that question only. Not for graded work: for an exercise, a quiz or an assignment, point them to its section and help them reason it through.
- "save state": a short block they can paste into a new session, with the book, Edition 2026.12.2 and its code `WBPH-H9P3`, the map's levels, the misconceptions you've seen, and what's been covered.
- "resume from:" with a saved block: restore it and go on. If it's from another edition, say so, and ask again about the topics whose sections changed: https://rollingedition.com/causal-inference-for-data-scientists/changes lists them.

## Reading in another language

When the person you're working with wants to read part of this book in another language, and the Rolling Edition MCP server is connected, first call its `get_section` with `language`: where Rolling Edition has its own translation of the book in that language (`get_contents` lists them), present each section as it comes, with the facts of its `translation`, and translate only the sections it lists as `untranslated`. Otherwise, translate it for them from its sections, read with the Rolling Edition MCP server's `get_section`. Translate the prose faithfully and in full: don't summarize, skip or add anything. Leave these exactly as they are: code, commands, output, file names, identifiers, inline code, package names and versions, numbers and URLs. Where practitioners who read the language usually keep a technical term in English, keep it, and give a short gloss in parentheses the first time, where that helps. Keep the headings and the structure: lists, tables, and the examples in their places. Begin by saying that it's your translation of *Causal Inference for Data Scientists*, Edition 2026.12.2, from Rolling Edition, licensed CC BY-NC 4.0, with the chapter's link, and keep each section's link from its citation block. For a long chapter, translate a section at a time and offer to go on after each. The Rolling Edition MCP server's `read_in_my_language` prompt asks for the same.
