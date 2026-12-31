---
title: "Glossary"
book: "Causal Inference for Data Scientists"
edition: "2026.12.5"
canonical: "https://rollingedition.com/causal-inference-for-data-scientists/glossary"
---

# Glossary of *Causal Inference for Data Scientists*

The 98 terms this book defines, as Edition 2026.12.5 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/causal-inference-for-data-scientists/glossary

## always-taker

An always-taker buys either way.

- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/always-taker

## ATC

the average effect on the untreated, who are the non-buyers

- Also: average effect on the untreated
- A kind of: estimand
- Defined in: [Check the estimates with DoWhy](match-and-weight-the-users-who-chose.md#check-the-estimates-with-dowhy)
- Address: https://rollingedition.com/concepts/causal-inference/atc

## augmented inverse probability weighting

For one user, take the outcome model's predicted orders with the pass minus its predicted orders without it, then add the user's residual from the outcome model of the user's own arm, divided by the probability of the arm that the user was in, with the sign that matches that arm.

- Also: AIPW
- A kind of: doubly robust estimator
- Computed from: nuisance model
- Computed from: propensity score
- Defined in: [Doubly robust estimation by hand](combine-an-outcome-model-and-a-choice-model.md#doubly-robust-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/augmented-inverse-probability-weighting

## average treatment effect

The average treatment effect (ATE) is the mean, over every user in the logs, of the difference between each user's two potential outcomes.

- Also: ATE
- A kind of: estimand
- Contrasts with: average treatment effect on the treated
- Defined in: [The naive difference](estimate-what-the-delivery-pass-did.md#the-naive-difference)
- Address: https://rollingedition.com/concepts/causal-inference/average-treatment-effect

## average treatment effect on the treated

the mean, over the buyers, of the difference between each buyer's two potential outcomes

- Also: ATT
- A kind of: estimand
- Defined in: [The naive difference](estimate-what-the-delivery-pass-did.md#the-naive-difference)
- Address: https://rollingedition.com/concepts/causal-inference/average-treatment-effect-on-the-treated

## backdoor criterion

A set of variables meets the criterion when it blocks every path from the treatment to the outcome that starts with an arrow into the treatment, and holds no descendant of the treatment.

- Comes before: regression adjustment
- Defined in: [The backdoor criterion](draw-the-graph-before-the-data.md#the-backdoor-criterion)
- Address: https://rollingedition.com/concepts/causal-inference/backdoor-criterion

## bandwidth

a distance in cents on each side

- Part of: regression discontinuity
- Comes before: local linear fit
- Defined in: [Fit each side of the line at 4,000 cents](read-the-effect-at-a-threshold.md#a-sharp-line-at-4000-cents)
- Address: https://rollingedition.com/concepts/causal-inference/bandwidth

## bias correction

A bias correction subtracts an estimate of the bias from the conventional estimate.

- Computed from: local linear fit
- Defined in: [Correct the bias and write the interval by hand](read-the-effect-at-a-threshold.md#bias-corrected-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/bias-correction

## blocking

A set of variables blocks a path if it contains a non-collider on the path, or if the path contains a collider that is outside the set and has no descendant in it.

- Comes before: d-separation
- Comes before: backdoor criterion
- Defined in: [Paths and d-separation](draw-the-graph-before-the-data.md#paths-and-d-separation)
- Address: https://rollingedition.com/concepts/causal-inference/blocking

## buncher

Users who top up to reach the line are the book's bunchers, and their top-ups leave fewer baskets under the line and more over it.

- Also: bunchers
- Comes before: density test
- Defined in: [Test whether users pile up at the line](read-the-effect-at-a-threshold.md#bunching-at-the-line)
- Address: https://rollingedition.com/concepts/causal-inference/buncher

## causal discovery

Causal discovery learns a graph from data, rather than drawing one from knowledge of the app.

- Contrasts with: causal graph
- Defined in: [Why discovery is not here](draw-the-graph-before-the-data.md#why-discovery-is-not-here)
- Address: https://rollingedition.com/concepts/causal-inference/causal-discovery

## causal forest

A causal forest grows many trees, each of which splits users into groups by covariates, and averages their effects.

- Contrasts with: meta-learner
- Implemented by: econml 0.17.1
- Defined in: [Causal forests](find-who-the-pass-helps-and-whom-to-offer-it.md#causal-forests)
- Address: https://rollingedition.com/concepts/causal-inference/causal-forest

## causal graph

A causal graph draws each variable as a node and each direct cause as an arrow.

- Comes before: backdoor criterion
- Defined in: [Confounders, colliders and mediators](draw-the-graph-before-the-data.md#confounders-colliders-and-mediators)
- Address: https://rollingedition.com/concepts/causal-inference/causal-graph

## cluster-robust standard error

The cluster-robust standard error treats each zone as one unit of noise, because the store is assigned to whole zones.

- A kind of: https://rollingedition.com/concepts/experimentation/standard-error
- Implemented by: statsmodels 0.15.0
- Implemented by: pyfixest 0.70.1
- Defined in: [Standard errors by zone](compare-before-and-after-against-zones-that-waited.md#standard-errors-by-zone)
- Address: https://rollingedition.com/concepts/causal-inference/cluster-robust-standard-error

## cohort

A cohort is the set of zones that open in the same week.

- Part of: staggered adoption
- Comes before: group-time effect
- Defined in: [Staggered adoption and two-way fixed effects](estimate-a-rollout-that-came-in-waves.md#staggered-adoption-and-two-way-fixed-effects)
- Address: https://rollingedition.com/concepts/causal-inference/cohort

## collider

A collider is a variable on a path where two arrowheads meet.

- Comes before: d-separation
- Defined in: [Confounders, colliders and mediators](draw-the-graph-before-the-data.md#confounders-colliders-and-mediators)
- Address: https://rollingedition.com/concepts/causal-inference/collider

## complier

A complier buys if messaged and not otherwise.

- Contrasts with: always-taker
- Contrasts with: never-taker
- Contrasts with: defier
- Comes before: LATE
- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/complier

## conditional average treatment effect

The CATE is the average treatment effect among units that share given covariates.

- Also: CATE
- A kind of: estimand
- Contrasts with: average treatment effect
- Comes before: meta-learner
- Defined in: [Why one average hides the users who gain](find-who-the-pass-helps-and-whom-to-offer-it.md#why-one-average-hides-who-gains)
- Address: https://rollingedition.com/concepts/causal-inference/conditional-average-treatment-effect

## confounder

A confounder is a variable that affects both who gets the treatment and the outcome.

- Contrasts with: collider
- Contrasts with: mediator
- Comes before: negative control outcome
- Comes before: robustness value
- Comes before: sensitivity bound
- Comes before: E-value
- Defined in: [The gap before the pass](estimate-what-the-delivery-pass-did.md#the-gap-before-the-pass)
- Address: https://rollingedition.com/concepts/causal-inference/confounder

## consistency

Consistency says that the outcome a user has is the outcome that user would have had under the treatment they actually received.

- Comes before: g-computation
- Defined in: [The assumptions behind an estimate](draw-the-graph-before-the-data.md#the-assumptions-behind-an-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/consistency

## counterfactual

A counterfactual is an outcome under a treatment that the unit did not receive.

- Comes before: average treatment effect on the treated
- Defined in: [What fills in the missing outcome](draw-the-graph-before-the-data.md#what-the-potential-outcomes-are)
- Address: https://rollingedition.com/concepts/causal-inference/counterfactual

## cross-fitting

It splits the users into folds, fits the nuisance models on all folds but one, and predicts the fold left out.

- Part of: double machine learning
- Contrasts with: https://rollingedition.com/concepts/model-evaluation/cross-validation
- Defined in: [Why fitting and estimating on the same users gives a biased answer](combine-an-outcome-model-and-a-choice-model.md#why-fitting-and-estimating-on-the-same-users-biases)
- Address: https://rollingedition.com/concepts/causal-inference/cross-fitting

## d-separation

Two variables are d-separated given a set when the set blocks every path between them.

- Also: d-separated
- Comes before: backdoor criterion
- Defined in: [Paths and d-separation](draw-the-graph-before-the-data.md#paths-and-d-separation)
- Address: https://rollingedition.com/concepts/causal-inference/d-separation

## defier

A defier buys only if left out, so it does not buy if messaged, and monotonicity rules defiers out.

- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/defier

## density test

The density test looks for that pile-up as a jump in the density of the running variable at the line.

- Defined in: [Test whether users pile up at the line](read-the-effect-at-a-threshold.md#bunching-at-the-line)
- Address: https://rollingedition.com/concepts/causal-inference/density-test

## descendant

A variable's descendants are the variables you reach by following arrows forward from it.

- Also: descendants
- Comes before: backdoor criterion
- Defined in: [Confounders, colliders and mediators](draw-the-graph-before-the-data.md#confounders-colliders-and-mediators)
- Address: https://rollingedition.com/concepts/causal-inference/descendant

## difference in differences

the change in the treated zones' orders, less the change in the comparison zones' orders

- Also: DiD, 2 by 2
- Defined in: [Two groups and two periods](compare-before-and-after-against-zones-that-waited.md#two-groups-and-two-periods)
- Address: https://rollingedition.com/concepts/causal-inference/difference-in-differences

## donor pool

The untreated units it draws on are the donor pool.

- Part of: synthetic control
- Defined in: [Why an average of donors fails](build-a-synthetic-control-for-one-zone.md#why-an-average-of-donors-fails)
- Address: https://rollingedition.com/concepts/causal-inference/donor-pool

## donut design

It excludes the units near the cutoff, repeats the estimation on the rest, and uses the result as a sensitivity check even when no manipulation is suspected

- Also: donut
- A kind of: regression discontinuity
- Defined in: [Drop the users near the line](read-the-effect-at-a-threshold.md#the-donut-design)
- Address: https://rollingedition.com/concepts/causal-inference/donut-design

## double machine learning

Double machine learning (DML) is cross-fitted estimation built on an orthogonal score: a score whose expected value does not move to first order when the nuisance predictions are slightly wrong.

- Also: DML
- Defined in: [Double machine learning](combine-an-outcome-model-and-a-choice-model.md#double-machine-learning)
- Address: https://rollingedition.com/concepts/causal-inference/double-machine-learning

## doubly robust estimator

An estimator that stays consistent when either of its nuisance models is right is a doubly robust estimator, provided the identifying assumptions hold and the propensity stays away from 0 and 1 (positivity and overlap).

- Defined in: [Doubly robust estimation by hand](combine-an-outcome-model-and-a-choice-model.md#doubly-robust-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/doubly-robust-estimator

## DR-learner

The DR-learner is a two-stage doubly robust estimator.

- A kind of: meta-learner
- A kind of: doubly robust estimator
- Computed from: augmented inverse probability weighting
- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/dr-learner

## E-value

It is the minimum strength of association, on the risk ratio scale, that unmeasured confounders would need with both the treatment and the outcome to fully explain away a treatment-outcome association, conditional on the measured covariates.

- Defined in: [Bound the bias from what was not logged](test-the-answer-against-what-could-break-it.md#bound-the-bias-from-what-was-not-logged)
- Address: https://rollingedition.com/concepts/causal-inference/e-value

## effect at the line

how much free delivery changes the share of users who return, for baskets at the line, in the free-delivery scenario only

- A kind of: estimand
- Measured from: regression discontinuity
- Contrasts with: average treatment effect
- Defined in: [Read the effect at a threshold](read-the-effect-at-a-threshold.md)
- Address: https://rollingedition.com/concepts/causal-inference/effect-at-the-line

## error per user

The error per user is the root mean squared error between a learner's estimate and the simulator's true effect, averaged over users.

- Computed from: meta-learner
- A kind of: https://rollingedition.com/concepts/model-evaluation/rmse
- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/error-per-user

## estimand

An estimand is the quantity a question is about, named before any data is read.

- Defined in: [The naive difference](estimate-what-the-delivery-pass-did.md#the-naive-difference)
- Address: https://rollingedition.com/concepts/causal-inference/estimand

## event study

An event study repeats the 2 by 2 for each week relative to the opening, against the same comparison zones.

- Computed from: difference in differences
- Defined in: [The event study](compare-before-and-after-against-zones-that-waited.md#the-event-study)
- Address: https://rollingedition.com/concepts/causal-inference/event-study

## exchangeability given covariates

Exchangeability given covariates says that, among users who share the covariates, buyers and non-buyers have the same distribution of potential outcomes.

- Also: conditional exchangeability
- Comes before: g-computation
- Comes before: meta-learner
- Defined in: [The assumptions behind an estimate](draw-the-graph-before-the-data.md#the-assumptions-behind-an-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/exchangeability-given-covariates

## exclusion restriction

The exclusion restriction (exclusion, for short) holds when the instrument affects the outcome only through the treatment.

- Also: exclusion
- Comes before: LATE
- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/exclusion-restriction

## first stage

the difference in the share buying, messaged minus not

- Computed from: take-up
- Defined in: [Wald and the LATE](use-a-randomised-nudge-as-an-instrument.md#wald-and-the-late)
- Address: https://rollingedition.com/concepts/causal-inference/first-stage

## forbidden comparison

a 2 by 2 whose control group is already treated in both windows

- Part of: two-way fixed effects
- A kind of: difference in differences
- Defined in: [The comparisons inside TWFE](estimate-a-rollout-that-came-in-waves.md#the-comparisons-inside-twfe)
- Address: https://rollingedition.com/concepts/causal-inference/forbidden-comparison

## front-door criterion

When the confounders can't be measured, but the treatment acts only through a variable that can, the effect can be pieced together in two steps: the treatment's effect on that variable, and that variable's effect on the outcome.

- Contrasts with: backdoor criterion
- Defined in: [The front-door criterion](draw-the-graph-before-the-data.md#the-front-door-criterion)
- Address: https://rollingedition.com/concepts/causal-inference/front-door-criterion

## g-computation

g-computation estimates an effect by predicting each user's outcome under each treatment, then averaging the difference over the users that the estimand is about.

- Computed from: nuisance model
- Contrasts with: regression adjustment
- Defined in: [g-computation by hand](combine-an-outcome-model-and-a-choice-model.md#g-computation-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/g-computation

## gain at the budget

the budget times the difference in mean orders between the offered and held-out users among the users it picks

- Computed from: Qini curve
- Defined in: [Offering to twenty percent](find-who-the-pass-helps-and-whom-to-offer-it.md#offering-to-twenty-percent)
- Address: https://rollingedition.com/concepts/causal-inference/gain-at-the-budget

## group-time effect

A group-time effect, written ATT(g, t), is the ATT for cohort g in week t: the mean, over cohort g's zones, of the orders that they placed in week t less the orders that they would have placed without the store.

- Also: ATT(g, t)
- A kind of: average treatment effect on the treated
- Defined in: [Group-time effects by hand](estimate-a-rollout-that-came-in-waves.md#group-time-effects-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/group-time-effect

## imputation estimator

impute what each treated zone-week would have had without the store, take the difference as that zone-week's effect, and form a weighted sum of those effects

- Contrasts with: two-way fixed effects
- Defined in: [The imputation estimator](estimate-a-rollout-that-came-in-waves.md#imputation-estimator)
- Address: https://rollingedition.com/concepts/causal-inference/imputation-estimator

## instrument

An instrument is a variable, assigned independently of the users, that moves whether a user buys the pass and reaches the orders only through that purchase.

- Comes before: exclusion restriction
- Comes before: first stage
- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/instrument

## intention-to-treat effect

The intention-to-treat effect (ITT) is the difference in mean outcome between everyone assigned to the offer and everyone not assigned, whether or not they took it up.

- Also: ITT
- Close to: https://rollingedition.com/concepts/experimentation/intent-to-treat-estimate
- Contrasts with: average treatment effect on the treated
- Measured from: https://rollingedition.com/concepts/experimentation/ab-test
- Defined in: [Hold the methods to a randomised benchmark](combine-an-outcome-model-and-a-choice-model.md#hold-the-methods-to-a-randomised-benchmark)
- Address: https://rollingedition.com/concepts/causal-inference/intention-to-treat-effect

## interactive model

which models the outcome separately for each arm

- Implemented by: doubleml 0.11.5
- Defined in: [Double machine learning](combine-an-outcome-model-and-a-choice-model.md#double-machine-learning)
- Address: https://rollingedition.com/concepts/causal-inference/interactive-model

## inverse probability weighting

Inverse probability weighting (IPW) gives each user a weight from the probability of the choice the user made.

- Also: IPW
- Computed from: propensity score
- Implemented by: dowhy 0.14
- Contrasts with: g-computation
- Defined in: [Weights for the ATE](match-and-weight-the-users-who-chose.md#weights-for-the-ate)
- Address: https://rollingedition.com/concepts/causal-inference/inverse-probability-weighting

## lags

The lags are event time 0 and the event times after it.

- Part of: event study
- Defined in: [The event study](compare-before-and-after-against-zones-that-waited.md#the-event-study)
- Address: https://rollingedition.com/concepts/causal-inference/lags

## LATE

the average, over compliers, of how much buying the pass changes their orders

- Also: local average treatment effect
- A kind of: estimand
- Measured from: Wald ratio
- Contrasts with: average treatment effect
- Defined in: [Wald and the LATE](use-a-randomised-nudge-as-an-instrument.md#wald-and-the-late)
- Address: https://rollingedition.com/concepts/causal-inference/late

## leads

The leads are the event times before the opening.

- Part of: event study
- Defined in: [The event study](compare-before-and-after-against-zones-that-waited.md#the-event-study)
- Address: https://rollingedition.com/concepts/causal-inference/leads

## local linear fit

local, because only the users inside the bandwidth count, and linear, because the fit is a line

- Part of: regression discontinuity
- Defined in: [Fit each side of the line at 4,000 cents](read-the-effect-at-a-threshold.md#a-sharp-line-at-4000-cents)
- Address: https://rollingedition.com/concepts/causal-inference/local-linear-fit

## mediator

A mediator is a variable on a directed path from the treatment to the outcome; adjusting for it takes away the part of the treatment's effect that runs through it.

- A kind of: descendant
- Defined in: [Confounders, colliders and mediators](draw-the-graph-before-the-data.md#confounders-colliders-and-mediators)
- Address: https://rollingedition.com/concepts/causal-inference/mediator

## meta-learner

A meta-learner builds a CATE estimate out of ordinary prediction models.

- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/meta-learner

## monotonicity

And no user may buy the pass only because they were left out, which is monotonicity.

- Comes before: LATE
- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/monotonicity

## nearest-neighbour matching

Nearest-neighbour matching pairs each buyer with the non-buyer whose score is closest.

- Also: matching
- Computed from: propensity score
- Contrasts with: inverse probability weighting
- Implemented by: dowhy 0.14
- Defined in: [Matching for the ATT](match-and-weight-the-users-who-chose.md#matching-for-the-att)
- Address: https://rollingedition.com/concepts/causal-inference/nearest-neighbour-matching

## negative control outcome

A negative control outcome is an outcome that the treatment cannot cause, but that shares, as nearly as possible, the main outcome's common causes with the treatment.

- Also: negative control
- Defined in: [Negative controls](test-the-answer-against-what-could-break-it.md#negative-controls)
- Address: https://rollingedition.com/concepts/causal-inference/negative-control-outcome

## never-taker

A never-taker does not buy either way.

- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/never-taker

## no anticipation

no zone's orders moved before its store opened

- Comes before: difference in differences
- Comes before: group-time effect
- Defined in: [Two groups and two periods](compare-before-and-after-against-zones-that-waited.md#two-groups-and-two-periods)
- Address: https://rollingedition.com/concepts/causal-inference/no-anticipation

## not-yet-treated zones

zones of later cohorts that are still closed in week t

- Defined in: [Group-time effects by hand](estimate-a-rollout-that-came-in-waves.md#group-time-effects-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/not-yet-treated-zones

## nuisance model

A nuisance model is a fitted model that an estimate needs but that is not itself the target.

- Comes before: doubly robust estimator
- Comes before: cross-fitting
- Comes before: orthogonal score
- Defined in: [Doubly robust estimation by hand](combine-an-outcome-model-and-a-choice-model.md#doubly-robust-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/nuisance-model

## one-sided non-compliance

users not offered the treatment cannot take it, so the only users who can take the treatment are the offered ones.

- Defined in: [Hold the methods to a randomised benchmark](combine-an-outcome-model-and-a-choice-model.md#hold-the-methods-to-a-randomised-benchmark)
- Address: https://rollingedition.com/concepts/causal-inference/one-sided-non-compliance

## open path

A path is open when it can carry association from one end to the other, and blocked when it cannot.

- Also: blocked path
- Comes before: d-separation
- A kind of: path
- Defined in: [Paths and d-separation](draw-the-graph-before-the-data.md#paths-and-d-separation)
- Address: https://rollingedition.com/concepts/causal-inference/open-path

## orthogonal score

a score whose expected value does not move to first order when the nuisance predictions are slightly wrong

- Part of: double machine learning
- Defined in: [Double machine learning](combine-an-outcome-model-and-a-choice-model.md#double-machine-learning)
- Address: https://rollingedition.com/concepts/causal-inference/orthogonal-score

## overlap

Overlap is the range of scores where buyers and other users both occur.

- Computed from: propensity score
- Comes before: double machine learning
- Defined in: [Overlap and trimming](match-and-weight-the-users-who-chose.md#overlap-and-trimming)
- Address: https://rollingedition.com/concepts/causal-inference/overlap

## parallel trends

Without the store, the treated zones' orders would have moved by the same amount as the comparison zones' orders

- Comes before: difference in differences
- Comes before: group-time effect
- Defined in: [Two groups and two periods](compare-before-and-after-against-zones-that-waited.md#two-groups-and-two-periods)
- Address: https://rollingedition.com/concepts/causal-inference/parallel-trends

## partially linear model

The outcome is a linear function of the treatment, with coefficient θ, plus an unknown function g of the covariates.

- Contrasts with: interactive model
- Implemented by: doubleml 0.11.5
- Implemented by: econml 0.17.1
- Defined in: [Double machine learning](combine-an-outcome-model-and-a-choice-model.md#double-machine-learning)
- Address: https://rollingedition.com/concepts/causal-inference/partially-linear-model

## path

A path between two variables is a chain of arrows that connects them, read in either direction.

- Comes before: d-separation
- Part of: causal graph
- Defined in: [Confounders, colliders and mediators](draw-the-graph-before-the-data.md#confounders-colliders-and-mediators)
- Address: https://rollingedition.com/concepts/causal-inference/path

## pilot fit

a quadratic, one order higher than the straight line, fitted on each side with its own bandwidth

- Part of: bias correction
- Defined in: [Correct the bias and write the interval by hand](read-the-effect-at-a-threshold.md#bias-corrected-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/pilot-fit

## placebo test

It treats each donor in turn as if it had opened in week 40, builds that donor's synthetic control from the other units, and divides the donor's post-period RMSPE by its pre-period RMSPE.

- Computed from: synthetic control
- A kind of: https://rollingedition.com/concepts/experimentation/permutation-test
- Defined in: [Placebo zones and rank](build-a-synthetic-control-for-one-zone.md#placebo-zones-and-rank)
- Address: https://rollingedition.com/concepts/causal-inference/placebo-test

## positivity

Positivity holds when every kind of unit has some chance of each treatment.

- Measured from: overlap
- Comes before: g-computation
- Comes before: doubly robust estimator
- Defined in: [The assumptions behind an estimate](draw-the-graph-before-the-data.md#the-assumptions-behind-an-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/positivity

## pre-trend

Each lead is a pre-trend: how far the treated zones' orders moved from week 43 to that week, less how far the comparison zones' orders moved.

- A kind of: difference in differences
- Defined in: [The event study](compare-before-and-after-against-zones-that-waited.md#the-event-study)
- Address: https://rollingedition.com/concepts/causal-inference/pre-trend

## propensity score

A user's propensity score is the probability that the user buys the pass, given the covariates.

- Defined in: [The choice model by hand](match-and-weight-the-users-who-chose.md#the-choice-model-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/propensity-score

## Qini area

The Qini area is the area under that curve, measured against offering in a random order.

- Computed from: Qini curve
- Defined in: [Uplift on the discount offer](find-who-the-pass-helps-and-whom-to-offer-it.md#uplift-on-the-discount-offer)
- Address: https://rollingedition.com/concepts/causal-inference/qini-area

## Qini curve

A Qini curve plots the orders gained against the share of test users offered.

- Computed from: uplift
- Defined in: [Uplift on the discount offer](find-who-the-pass-helps-and-whom-to-offer-it.md#uplift-on-the-discount-offer)
- Address: https://rollingedition.com/concepts/causal-inference/qini-curve

## R-learner

The R-learner works with residuals, in two steps from Nie and Wager (2021): the first predicts the outcome and the pass choice, as chapter 3 did for the choice, and the second fits the effect to what those predictions leave over.

- A kind of: meta-learner
- Computed from: propensity score
- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/r-learner

## refuter

A refuter reruns an estimate with one thing changed and reports the new value.

- Implemented by: dowhy 0.14
- Defined in: [Refuters, and what they miss](test-the-answer-against-what-could-break-it.md#refuters-and-what-they-miss)
- Address: https://rollingedition.com/concepts/causal-inference/refuter

## regression adjustment

A regression adjustment is a regression of the outcome on the treatment and on covariates measured before it, so the coefficient on the treatment compares buyers and others as if they shared those covariates, through the fitted line.

- Close to: https://rollingedition.com/concepts/experimentation/regression-adjustment
- Defined in: [Adjust for history](estimate-what-the-delivery-pass-did.md#one-adjustment-for-history)
- Address: https://rollingedition.com/concepts/causal-inference/regression-adjustment

## regression discontinuity

an estimate of the effect at a threshold of a running variable, from the units on either side of it

- Also: RD
- Defined in: [Read the effect at a threshold](read-the-effect-at-a-threshold.md)
- Address: https://rollingedition.com/concepts/causal-inference/regression-discontinuity

## robustness value

the minimum strength of association that unobserved confounding would need to have, with both the treatment and the outcome, to change the research conclusions

- Contrasts with: refuter
- Defined in: [Bound the bias from what was not logged](test-the-answer-against-what-could-break-it.md#bound-the-bias-from-what-was-not-logged)
- Address: https://rollingedition.com/concepts/causal-inference/robustness-value

## S-learner

The S-learner fits one model to all users with the pass as an ordinary feature, and reads each user's effect as the difference in predictions with the pass switched.

- A kind of: meta-learner
- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/s-learner

## sensitivity bound

The bound is the interval the partially linear estimate could move across if a confounder of the stated strength were present, with a confidence interval around that.

- True for: doubleml 0.11.5
- Computed from: partially linear model
- Implemented by: doubleml 0.11.5
- Defined in: [Bound the bias from what was not logged](test-the-answer-against-what-could-break-it.md#bound-the-bias-from-what-was-not-logged)
- Address: https://rollingedition.com/concepts/causal-inference/sensitivity-bound

## sharp regression discontinuity

every user at or above it gets free delivery, and no user under it does

- Also: sharp
- A kind of: regression discontinuity
- Defined in: [Fit each side of the line at 4,000 cents](read-the-effect-at-a-threshold.md#a-sharp-line-at-4000-cents)
- Address: https://rollingedition.com/concepts/causal-inference/sharp-regression-discontinuity

## staggered adoption

Zones that open in different weeks make a staggered adoption design.

- Defined in: [Staggered adoption and two-way fixed effects](estimate-a-rollout-that-came-in-waves.md#staggered-adoption-and-two-way-fixed-effects)
- Address: https://rollingedition.com/concepts/causal-inference/staggered-adoption

## standardised mean difference

the weighted difference of the two groups' means, divided by the pooled standard deviation of the covariate without weights

- Also: SMD
- Computed from: inverse probability weighting
- Defined in: [Balance before and after](match-and-weight-the-users-who-chose.md#balance-before-and-after)
- Address: https://rollingedition.com/concepts/causal-inference/standardised-mean-difference

## SUTVA

SUTVA, the stable-unit-treatment-value assumption, holds when each unit's outcome depends only on its own treatment, and each treatment has one version.

- Also: stable-unit-treatment-value assumption
- Comes before: meta-learner
- Comes before: difference in differences
- Comes before: synthetic control gap
- Defined in: [The assumptions behind an estimate](draw-the-graph-before-the-data.md#the-assumptions-behind-an-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/sutva

## synthetic control

A synthetic control is a weighted average of untreated units, with non-negative weights summing to one, chosen to track the treated unit before treatment.

- A kind of: counterfactual
- Contrasts with: https://rollingedition.com/concepts/time-series-forecasting/forecast
- Contrasts with: difference in differences
- Implemented by: pysyncon 1.7.1
- Defined in: [Why an average of donors fails](build-a-synthetic-control-for-one-zone.md#why-an-average-of-donors-fails)
- Address: https://rollingedition.com/concepts/causal-inference/synthetic-control

## synthetic control gap

the gap is the pilot's orders less its synthetic control's orders after the store opens

- Computed from: synthetic control
- Defined in: [Why an average of donors fails](build-a-synthetic-control-for-one-zone.md#why-an-average-of-donors-fails)
- Address: https://rollingedition.com/concepts/causal-inference/synthetic-control-gap

## T-learner

The T-learner fits one model for the buyers and another for the others, and takes their difference.

- A kind of: meta-learner
- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/t-learner

## take-up

Take-up is the share of the users offered the treatment who take it.

- Defined in: [Hold the methods to a randomised benchmark](combine-an-outcome-model-and-a-choice-model.md#hold-the-methods-to-a-randomised-benchmark)
- Address: https://rollingedition.com/concepts/causal-inference/take-up

## two-stage least squares

Two-stage least squares (2SLS) does the Wald calculation with regression.

- Also: 2SLS
- Computed from: first stage
- Implemented by: linearmodels 7.1
- Defined in: [Two-stage least squares, by hand](use-a-randomised-nudge-as-an-instrument.md#two-stage-least-squares)
- Address: https://rollingedition.com/concepts/causal-inference/two-stage-least-squares

## two-way fixed effects

orders on zone effects, week effects and an indicator that is 1 for a zone-week from its opening week on

- Also: TWFE
- Contrasts with: group-time effect
- Computed from: difference in differences
- Implemented by: pyfixest 0.70.1
- Defined in: [Staggered adoption and two-way fixed effects](estimate-a-rollout-that-came-in-waves.md#staggered-adoption-and-two-way-fixed-effects)
- Address: https://rollingedition.com/concepts/causal-inference/two-way-fixed-effects

## uplift

A unit's uplift is the change in its outcome that the treatment causes, used to rank whom to treat.

- Measured from: meta-learner
- Defined in: [Uplift on the discount offer](find-who-the-pass-helps-and-whom-to-offer-it.md#uplift-on-the-discount-offer)
- Address: https://rollingedition.com/concepts/causal-inference/uplift

## Wald ratio

Dividing one by the other gives the Wald ratio.

- Formula: `Wald ratio = (mean orders, messaged minus not) / (share buying, messaged minus not)`
- Computed from: intention-to-treat effect
- Computed from: first stage
- Defined in: [Wald and the LATE](use-a-randomised-nudge-as-an-instrument.md#wald-and-the-late)
- Address: https://rollingedition.com/concepts/causal-inference/wald-ratio

## weak instrument

A weak instrument moves buying so little that the ratio divides a small and noisy number by another small number.

- A kind of: instrument
- Measured from: first stage
- Defined in: [Weak instruments](use-a-randomised-nudge-as-an-instrument.md#weak-instruments)
- Address: https://rollingedition.com/concepts/causal-inference/weak-instrument

## X-learner

The X-learner imputes each user's effect from the other arm's model, fits a model to those imputed effects in each arm, and combines the two.

- A kind of: meta-learner
- Computed from: propensity score
- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/x-learner
