---
title: "Glossary"
book: "Causal Inference for Data Scientists"
edition: "2027.01.1"
canonical: "https://rollingedition.com/causal-inference-for-data-scientists/glossary"
---

# Glossary of *Causal Inference for Data Scientists*

The 98 terms this book defines, as Edition 2027.01.1 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/causal-inference-for-data-scientists/glossary

## always-taker

An always-taker, in causal inference, is someone who takes the treatment whether or not they're assigned or encouraged to. Encouragement doesn't change what they do, so a study based on it can't measure the treatment's effect on them.

- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/always-taker

## ATC

The ATC, the average treatment effect on the untreated (the controls), is the mean effect that a treatment would have had on the units that didn't get it. It helps answer whether to extend the treatment to them.

- Also: average effect on the untreated
- A kind of: estimand
- Defined in: [Check the estimates with DoWhy](match-and-weight-the-users-who-chose.md#check-the-estimates-with-dowhy)
- Address: https://rollingedition.com/concepts/causal-inference/atc

## augmented inverse probability weighting

Augmented inverse probability weighting (AIPW) is an estimator of a treatment's average effect that combines a model of the outcome with a model of who gets treated. It takes the effect that the outcome model predicts and corrects it with that model's errors, weighted by the inverse of the treatment probabilities, so that one of the two models can be wrong if the other is right.

- Also: AIPW
- A kind of: doubly robust estimator
- Computed from: nuisance model
- Computed from: propensity score
- Defined in: [Doubly robust estimation by hand](combine-an-outcome-model-and-a-choice-model.md#doubly-robust-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/augmented-inverse-probability-weighting

## average treatment effect

The average treatment effect (ATE) is the mean, over everyone in a population, of the difference between the outcome each would have with the treatment and the outcome they would have without it.

- Also: ATE
- A kind of: estimand
- Contrasts with: average treatment effect on the treated
- Defined in: [The naive difference](estimate-what-the-delivery-pass-did.md#the-naive-difference)
- Address: https://rollingedition.com/concepts/causal-inference/average-treatment-effect

## average treatment effect on the treated

The average treatment effect on the treated (ATT) is the average effect of a treatment on those who received it: their average outcome minus what that average would have been without the treatment. It can differ from the average effect on everyone.

- Also: ATT
- A kind of: estimand
- Defined in: [The naive difference](estimate-what-the-delivery-pass-did.md#the-naive-difference)
- Address: https://rollingedition.com/concepts/causal-inference/average-treatment-effect-on-the-treated

## backdoor criterion

The backdoor criterion is a test, on a causal graph, for choosing what to control for: the variables must block every path from the treatment to the outcome that starts with an arrow into the treatment, and include nothing that the treatment affects. If the graph is right, adjusting for them removes the confounding.

- Comes before: regression adjustment
- Defined in: [The backdoor criterion](draw-the-graph-before-the-data.md#the-backdoor-criterion)
- Address: https://rollingedition.com/concepts/causal-inference/backdoor-criterion

## bandwidth

In a regression discontinuity study, the bandwidth is how far from the cutoff, on each side, an observation may lie and still be used. A narrow one compares more similar cases, and a wide one uses more data.

- Part of: regression discontinuity
- Comes before: local linear fit
- Defined in: [Fit each side of the line at 4,000 cents](read-the-effect-at-a-threshold.md#a-sharp-line-at-4000-cents)
- Address: https://rollingedition.com/concepts/causal-inference/bandwidth

## bias correction

A bias correction is a step that removes an estimated systematic error from a result: work out how far off the method tends to be, then subtract that. The error's estimate is uncertain too, so the corrected result usually needs a wider interval.

- Computed from: local linear fit
- Defined in: [Correct the bias and write the interval by hand](read-the-effect-at-a-threshold.md#bias-corrected-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/bias-correction

## blocking

Blocking a path in a causal graph means stopping it from carrying association between its two ends. Adjusting for a variable on the path blocks it, except at a collider, where two arrows meet: there the path is already blocked, and adjusting can open it.

- Comes before: d-separation
- Comes before: backdoor criterion
- Defined in: [Paths and d-separation](draw-the-graph-before-the-data.md#paths-and-d-separation)
- Address: https://rollingedition.com/concepts/causal-inference/blocking

## buncher

In this book, a buncher is someone who changes their behaviour to land barely on one side of a cutoff, such as adding an item to reach free delivery. Bunchers make the people on the two sides harder to compare.

- Also: bunchers
- Comes before: density test
- Defined in: [Test whether users pile up at the line](read-the-effect-at-a-threshold.md#bunching-at-the-line)
- Address: https://rollingedition.com/concepts/causal-inference/buncher

## causal discovery

Causal discovery is the use of algorithms to infer from data which variables cause which, with the result usually drawn as a graph of arrows between them. It rests on assumptions, often that no common cause is missing from the data, and it can leave some arrows' directions undecided.

- Contrasts with: causal graph
- Defined in: [Why discovery is not here](draw-the-graph-before-the-data.md#why-discovery-is-not-here)
- Address: https://rollingedition.com/concepts/causal-inference/causal-discovery

## causal forest

A causal forest is a random forest adapted to estimate treatment effects. Its trees split people into groups whose effects differ, and together they estimate how the effect varies with a person's characteristics.

- Contrasts with: meta-learner
- Implemented by: econml 0.17.1
- Defined in: [Causal forests](find-who-the-pass-helps-and-whom-to-offer-it.md#causal-forests)
- Address: https://rollingedition.com/concepts/causal-inference/causal-forest

## causal graph

A causal graph is a diagram of what causes what: each variable is a node, and an arrow runs from each direct cause to its effect. It states an analyst's assumptions, and shows which variables to adjust for when estimating an effect.

- Comes before: backdoor criterion
- Defined in: [Confounders, colliders and mediators](draw-the-graph-before-the-data.md#confounders-colliders-and-mediators)
- Address: https://rollingedition.com/concepts/causal-inference/causal-graph

## cluster-robust standard error

A cluster-robust standard error is a standard error that allows for observations in the same group, such as customers in one city, moving together. An ordinary one treats every row as independent, so it's usually too small when whole groups are treated.

- A kind of: https://rollingedition.com/concepts/experimentation/standard-error
- Implemented by: statsmodels 0.15.0
- Implemented by: pyfixest 0.70.1
- Defined in: [Standard errors by zone](compare-before-and-after-against-zones-that-waited.md#standard-errors-by-zone)
- Address: https://rollingedition.com/concepts/causal-inference/cluster-robust-standard-error

## cohort

A cohort is a group of units, such as people, shops or regions, that start something in the same period. In a rollout done in stages, it's the group that first gets the treatment at the same time.

- Part of: staggered adoption
- Comes before: group-time effect
- Defined in: [Staggered adoption and two-way fixed effects](estimate-a-rollout-that-came-in-waves.md#staggered-adoption-and-two-way-fixed-effects)
- Address: https://rollingedition.com/concepts/causal-inference/cohort

## collider

A collider is a variable caused by two others, so that on a path through a causal graph two arrows point into it. Controlling for it, or selecting cases by it, can make its causes look related when they aren't, or distort how they are related.

- Comes before: d-separation
- Defined in: [Confounders, colliders and mediators](draw-the-graph-before-the-data.md#confounders-colliders-and-mediators)
- Address: https://rollingedition.com/concepts/causal-inference/collider

## complier

A complier is someone who would take a treatment if assigned to it, or encouraged to, and wouldn't otherwise. When people can ignore their assignment, an experiment can usually measure the treatment's effect only for this group.

- Contrasts with: always-taker
- Contrasts with: never-taker
- Contrasts with: defier
- Comes before: LATE
- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/complier

## conditional average treatment effect

A conditional average treatment effect (CATE) is a treatment's average effect among people who share the same measured characteristics, such as new customers in one city. Comparing several shows how the effect differs between groups, though not what it is for any one person.

- Also: CATE
- A kind of: estimand
- Contrasts with: average treatment effect
- Comes before: meta-learner
- Defined in: [Why one average hides the users who gain](find-who-the-pass-helps-and-whom-to-offer-it.md#why-one-average-hides-who-gains)
- Address: https://rollingedition.com/concepts/causal-inference/conditional-average-treatment-effect

## confounder

A confounder is a variable that affects both who gets a treatment and the outcome, such as how ill people were to begin with. Unless the comparison allows for it, its effect gets mixed up with the treatment's.

- Contrasts with: collider
- Contrasts with: mediator
- Comes before: negative control outcome
- Comes before: robustness value
- Comes before: sensitivity bound
- Comes before: E-value
- Defined in: [The gap before the pass](estimate-what-the-delivery-pass-did.md#the-gap-before-the-pass)
- Address: https://rollingedition.com/concepts/causal-inference/confounder

## consistency

In causal inference, consistency is the assumption that someone's observed outcome is the one they would have had if assigned the treatment that they in fact received. It can fail when one name covers versions of a treatment that work differently.

- Comes before: g-computation
- Defined in: [The assumptions behind an estimate](draw-the-graph-before-the-data.md#the-assumptions-behind-an-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/consistency

## counterfactual

A counterfactual is the outcome that a person, or any other unit, would have had under a treatment they didn't get, such as how a patient would have done without the drug they took. It's never observed, so estimating it takes assumptions.

- Comes before: average treatment effect on the treated
- Defined in: [What fills in the missing outcome](draw-the-graph-before-the-data.md#what-the-potential-outcomes-are)
- Address: https://rollingedition.com/concepts/causal-inference/counterfactual

## cross-fitting

Cross-fitting is a way to keep the overfitting of helper models out of a causal estimate: split the data into folds, fit the models on all folds but one, predict the one left out, and repeat for each fold. Each row's prediction then comes from models that never saw it.

- Part of: double machine learning
- Contrasts with: https://rollingedition.com/concepts/model-evaluation/cross-validation
- Defined in: [Why fitting and estimating on the same users gives a biased answer](combine-an-outcome-model-and-a-choice-model.md#why-fitting-and-estimating-on-the-same-users-biases)
- Address: https://rollingedition.com/concepts/causal-inference/cross-fitting

## d-separation

d-separation is a property of two variables in a causal graph: a given set of other variables blocks every path between them. If the graph is right, the two are then independent once that set is held fixed.

- Also: d-separated
- Comes before: backdoor criterion
- Defined in: [Paths and d-separation](draw-the-graph-before-the-data.md#paths-and-d-separation)
- Address: https://rollingedition.com/concepts/causal-inference/d-separation

## defier

A defier is someone who would do the opposite of their assignment, taking the treatment only if not assigned to it. Many analyses of experiments with imperfect compliance assume there are none, an assumption called monotonicity.

- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/defier

## density test

A density test, in a regression discontinuity study, checks whether unusually many units sit right on one side of the cutoff that determines treatment. A jump in the count there suggests that people moved themselves across it, so the two sides may not be comparable.

- Defined in: [Test whether users pile up at the line](read-the-effect-at-a-threshold.md#bunching-at-the-line)
- Address: https://rollingedition.com/concepts/causal-inference/density-test

## descendant

A descendant of a variable, in a causal graph, is any variable reached by following the arrows forward from it, directly or through others. It's something that the variable may affect, so controlling for a treatment's descendants can bias the estimated effect.

- Also: descendants
- Comes before: backdoor criterion
- Defined in: [Confounders, colliders and mediators](draw-the-graph-before-the-data.md#confounders-colliders-and-mediators)
- Address: https://rollingedition.com/concepts/causal-inference/descendant

## difference in differences

Difference in differences (DiD) is a way to estimate an effect without a randomised test: take the change over time in the treated group and subtract the change in an untreated group. It assumes that both would have changed alike without the treatment.

- Also: DiD, 2 by 2
- Defined in: [Two groups and two periods](compare-before-and-after-against-zones-that-waited.md#two-groups-and-two-periods)
- Address: https://rollingedition.com/concepts/causal-inference/difference-in-differences

## donor pool

A donor pool is the set of untreated units, such as regions without a new policy, that the synthetic control method can combine into a comparison for the treated one. Units that the treatment also touched have to be left out.

- Part of: synthetic control
- Defined in: [Why an average of donors fails](build-a-synthetic-control-for-one-zone.md#why-an-average-of-donors-fails)
- Address: https://rollingedition.com/concepts/causal-inference/donor-pool

## donut design

A donut design is a check on a regression discontinuity, which compares units on either side of a cutoff. It drops the units closest to the cutoff, where people may have manipulated their position, and estimates again to see whether the result holds.

- Also: donut
- A kind of: regression discontinuity
- Defined in: [Drop the users near the line](read-the-effect-at-a-threshold.md#the-donut-design)
- Address: https://rollingedition.com/concepts/causal-inference/donut-design

## double machine learning

Double machine learning (DML) is a method for estimating a treatment's effect when machine-learning models do the adjusting for covariates. The models predict the treatment and the outcome for data they weren't trained on, and both predictions go into the estimate, so that a small error in either does little harm.

- Also: DML
- Defined in: [Double machine learning](combine-an-outcome-model-and-a-choice-model.md#double-machine-learning)
- Address: https://rollingedition.com/concepts/causal-inference/double-machine-learning

## doubly robust estimator

A doubly robust estimator combines two models to estimate a treatment's effect: one of the outcome and one of who gets treated. Given the usual causal assumptions, it converges on the right answer as the data grow if either model is correct, so one wrong model isn't fatal.

- Defined in: [Doubly robust estimation by hand](combine-an-outcome-model-and-a-choice-model.md#doubly-robust-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/doubly-robust-estimator

## DR-learner

The DR-learner, short for doubly robust learner, is a method for estimating how a treatment's effect varies between people. It models both the outcome and the chance of treatment, combines them into an effect score for each person, then fits a model to those scores.

- A kind of: meta-learner
- A kind of: doubly robust estimator
- Computed from: augmented inverse probability weighting
- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/dr-learner

## E-value

An E-value, in causal inference, is the smallest risk ratio that unmeasured confounders would need with both a treatment and an outcome to explain away the whole association seen between them, after allowing for the measured covariates. The larger it is, the stronger the confounding would have to be.

- Defined in: [Bound the bias from what was not logged](test-the-answer-against-what-could-break-it.md#bound-the-bias-from-what-was-not-logged)
- Address: https://rollingedition.com/concepts/causal-inference/e-value

## effect at the line

In this book, the effect at the line is the average effect of a treatment on cases right at the cutoff that determines who gets it, which is what a regression discontinuity design estimates.

- A kind of: estimand
- Measured from: regression discontinuity
- Contrasts with: average treatment effect
- Defined in: [Read the effect at a threshold](read-the-effect-at-a-threshold.md)
- Address: https://rollingedition.com/concepts/causal-inference/effect-at-the-line

## error per user

In this book, the error per user is how far a model's estimates of each person's treatment effect are from the true effects, summarised as a root mean squared error. It needs simulated data, because real data never shows both outcomes for one person.

- Computed from: meta-learner
- A kind of: https://rollingedition.com/concepts/model-evaluation/rmse
- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/error-per-user

## estimand

An estimand is the exact quantity that a study sets out to learn, such as a drug's average effect on the people who took it. It's named before any data are read, and it isn't the estimate, which is the number that the data give for it.

- Defined in: [The naive difference](estimate-what-the-delivery-pass-did.md#the-naive-difference)
- Address: https://rollingedition.com/concepts/causal-inference/estimand

## event study

An event study, in causal inference, estimates the gap between treated and untreated units separately for each period before and after a treatment starts, measured from one baseline period. Gaps near zero before the start support the comparison without proving it, and the gaps after it trace the effect over time.

- Computed from: difference in differences
- Defined in: [The event study](compare-before-and-after-against-zones-that-waited.md#the-event-study)
- Address: https://rollingedition.com/concepts/causal-inference/event-study

## exchangeability given covariates

Exchangeability given covariates is the assumption that, among people with the same measured characteristics, those who got a treatment and those who didn't would have had the same distribution of outcomes if treated alike. Without it, the difference between them may come from who got the treatment, not from what it did.

- Also: conditional exchangeability
- Comes before: g-computation
- Comes before: meta-learner
- Defined in: [The assumptions behind an estimate](draw-the-graph-before-the-data.md#the-assumptions-behind-an-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/exchangeability-given-covariates

## exclusion restriction

The exclusion restriction (exclusion, for short), in an analysis that uses an instrument such as a random invitation, is the assumption that the instrument affects the outcome only through the treatment. If it also works in another way, that extra effect is wrongly credited to the treatment.

- Also: exclusion
- Comes before: LATE
- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/exclusion-restriction

## first stage

The first stage, in an instrumental variable analysis, is the effect of the instrument on the treatment that people take, such as how far an invitation raises sign-ups. If it's small compared with its own uncertainty, the instrument is weak and the final estimate is unreliable.

- Computed from: take-up
- Defined in: [Wald and the LATE](use-a-randomised-nudge-as-an-instrument.md#wald-and-the-late)
- Address: https://rollingedition.com/concepts/causal-inference/first-stage

## forbidden comparison

A forbidden comparison, in difference in differences with groups treated at different times, is one that uses an already treated group as the control. If the effect on that group is still growing, the growth is subtracted as if it were the normal trend, which biases the estimate.

- Part of: two-way fixed effects
- A kind of: difference in differences
- Defined in: [The comparisons inside TWFE](estimate-a-rollout-that-came-in-waves.md#the-comparisons-inside-twfe)
- Address: https://rollingedition.com/concepts/causal-inference/forbidden-comparison

## front-door criterion

The front-door criterion is a set of conditions on a causal graph for estimating an effect whose confounders can't be measured. The treatment must act only through a measured variable that has no hidden confounders of its own, and its effect is then pieced together by way of that variable.

- Contrasts with: backdoor criterion
- Defined in: [The front-door criterion](draw-the-graph-before-the-data.md#the-front-door-criterion)
- Address: https://rollingedition.com/concepts/causal-inference/front-door-criterion

## g-computation

g-computation is a way to estimate a treatment's average effect while allowing for measured confounders. A model of the outcome, given the treatment and those confounders, predicts each person's outcome with and without the treatment, and the differences are averaged.

- Computed from: nuisance model
- Contrasts with: regression adjustment
- Defined in: [g-computation by hand](combine-an-outcome-model-and-a-choice-model.md#g-computation-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/g-computation

## gain at the budget

In this book, the gain at the budget is the total extra outcome from treating only as many people as the budget allows, those that a ranking puts first, compared with treating none of them.

- Computed from: Qini curve
- Defined in: [Offering to twenty percent](find-who-the-pass-helps-and-whom-to-offer-it.md#offering-to-twenty-percent)
- Address: https://rollingedition.com/concepts/causal-inference/gain-at-the-budget

## group-time effect

A group-time effect, written ATT(g, t), is the average effect of a treatment in period t on the units first treated in period g. Estimating each one separately, against units still untreated, avoids using early starters as the comparison for late ones.

- Also: ATT(g, t)
- A kind of: average treatment effect on the treated
- Defined in: [Group-time effects by hand](estimate-a-rollout-that-came-in-waves.md#group-time-effects-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/group-time-effect

## imputation estimator

An imputation estimator is a way to estimate a treatment's effect: use untreated data to predict what each treated unit would have had without the treatment. The gap between actual and predicted estimates that unit's effect, if the untreated pattern would have held for it, and the gaps are averaged.

- Contrasts with: two-way fixed effects
- Defined in: [The imputation estimator](estimate-a-rollout-that-came-in-waves.md#imputation-estimator)
- Address: https://rollingedition.com/concepts/causal-inference/imputation-estimator

## instrument

An instrument, in causal inference, is a variable that changes who gets a treatment, affects the outcome only through that treatment, and shares no causes with the outcome. It allows an effect to be estimated even when some confounders weren't measured, though usually only for the people whose treatment it changes.

- Comes before: exclusion restriction
- Comes before: first stage
- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/instrument

## intention-to-treat effect

The intention-to-treat effect (ITT) is the average effect of being assigned to a treatment, such as being sent an offer, whether or not people take it up. When some don't, it's usually smaller than the effect on those who do.

- Also: ITT
- Close to: https://rollingedition.com/concepts/experimentation/intent-to-treat-estimate
- Contrasts with: average treatment effect on the treated
- Measured from: https://rollingedition.com/concepts/experimentation/ab-test
- Defined in: [Hold the methods to a randomised benchmark](combine-an-outcome-model-and-a-choice-model.md#hold-the-methods-to-a-randomised-benchmark)
- Address: https://rollingedition.com/concepts/causal-inference/intention-to-treat-effect

## interactive model

An interactive model, or interactive regression model, in causal inference, predicts the outcome separately for treated and untreated units, so the treatment's effect can differ from unit to unit. The simpler partially linear model adds the same effect for everyone.

- Implemented by: doubleml 0.11.5
- Defined in: [Double machine learning](combine-an-outcome-model-and-a-choice-model.md#double-machine-learning)
- Address: https://rollingedition.com/concepts/causal-inference/interactive-model

## inverse probability weighting

Inverse probability weighting (IPW) is a way to estimate a treatment's effect without an experiment. Each person is weighted by one over the probability of the treatment they got, given their measured characteristics, so that the treated and untreated groups become comparable on those characteristics.

- Also: IPW
- Computed from: propensity score
- Implemented by: dowhy 0.14
- Contrasts with: g-computation
- Defined in: [Weights for the ATE](match-and-weight-the-users-who-chose.md#weights-for-the-ate)
- Address: https://rollingedition.com/concepts/causal-inference/inverse-probability-weighting

## lags

In an event study, lags are the periods from the moment a treatment starts onward, each with its own estimated effect. They show how the effect grows or fades, while the leads, the periods before, check for earlier differences.

- Part of: event study
- Defined in: [The event study](compare-before-and-after-against-zones-that-waited.md#the-event-study)
- Address: https://rollingedition.com/concepts/causal-inference/lags

## LATE

The LATE, the local average treatment effect, is the average effect of a treatment on compliers, the people who take it if assigned to it and not otherwise. It is what an instrumental variable analysis estimates when its assumptions hold, and it can differ from the average effect on everyone.

- Also: local average treatment effect
- A kind of: estimand
- Measured from: Wald ratio
- Contrasts with: average treatment effect
- Defined in: [Wald and the LATE](use-a-randomised-nudge-as-an-instrument.md#wald-and-the-late)
- Address: https://rollingedition.com/concepts/causal-inference/late

## leads

Leads, in an event study, are the periods before a treatment starts, each with its own estimate of how the gap between the treated and comparison groups differs from a baseline period. Those estimates should be near zero; if they aren't, the groups may already have been moving apart before the treatment.

- Part of: event study
- Defined in: [The event study](compare-before-and-after-against-zones-that-waited.md#the-event-study)
- Address: https://rollingedition.com/concepts/causal-inference/leads

## local linear fit

A local linear fit is a straight line fitted only to the data near a point of interest, often with more weight on the closer points. Regression discontinuity designs fit one on each side of a cutoff and compare them there.

- Part of: regression discontinuity
- Defined in: [Fit each side of the line at 4,000 cents](read-the-effect-at-a-threshold.md#a-sharp-line-at-4000-cents)
- Address: https://rollingedition.com/concepts/causal-inference/local-linear-fit

## mediator

A mediator is a variable through which a treatment has some or all of its effect: the treatment changes it, and it changes the outcome. Adjusting for it as if it were a confounder can take that part out of the estimate and add bias.

- A kind of: descendant
- Defined in: [Confounders, colliders and mediators](draw-the-graph-before-the-data.md#confounders-colliders-and-mediators)
- Address: https://rollingedition.com/concepts/causal-inference/mediator

## meta-learner

A meta-learner, in causal inference, is a recipe for using ordinary prediction models to estimate how a treatment's effect differs between people. The recipe is fixed, and any prediction model can be put into it, such as a linear regression or boosted trees.

- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/meta-learner

## monotonicity

Monotonicity, in an analysis with an instrument such as a random invitation, is the assumption that the instrument never pushes anyone the opposite way: nobody takes the treatment only because they weren't invited. Without it, the estimated effect is hard to interpret.

- Comes before: LATE
- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/monotonicity

## nearest-neighbour matching

Nearest-neighbour matching is a way to estimate a treatment's effect without an experiment. Each treated person is paired with the most similar untreated one, often by propensity score (the estimated chance of being treated), and their outcomes are compared. Differences between them that weren't measured can still bias the result.

- Also: matching
- Computed from: propensity score
- Contrasts with: inverse probability weighting
- Implemented by: dowhy 0.14
- Defined in: [Matching for the ATT](match-and-weight-the-users-who-chose.md#matching-for-the-att)
- Address: https://rollingedition.com/concepts/causal-inference/nearest-neighbour-matching

## negative control outcome

A negative control outcome is an outcome that a treatment can't affect but that shares, as nearly as possible, the hidden causes that could distort the main result. If the same analysis finds an effect on it, beyond chance, that's a warning that the main estimate may be biased too.

- Also: negative control
- Defined in: [Negative controls](test-the-answer-against-what-could-break-it.md#negative-controls)
- Address: https://rollingedition.com/concepts/causal-inference/negative-control-outcome

## never-taker

A never-taker, in an instrumental variable study, is someone who wouldn't take the treatment whether or not they were encouraged or assigned to. They never show an outcome with the treatment, so the study can't say what it would do for them.

- Defined in: [Compliers, always-takers and never-takers](use-a-randomised-nudge-as-an-instrument.md#compliers-always-takers-and-never-takers)
- Address: https://rollingedition.com/concepts/causal-inference/never-taker

## no anticipation

No anticipation is the assumption, in before-and-after comparisons, that a treatment changes nothing before it starts. If people react early, for example to an announcement, the earlier period is no longer a clean baseline.

- Comes before: difference in differences
- Comes before: group-time effect
- Defined in: [Two groups and two periods](compare-before-and-after-against-zones-that-waited.md#two-groups-and-two-periods)
- Address: https://rollingedition.com/concepts/causal-inference/no-anticipation

## not-yet-treated zones

Not-yet-treated zones, or more generally not-yet-treated units, are areas that will get a change later but haven't had it yet. When a change is rolled out in stages, they can serve as the comparison group for the units that already have it.

- Defined in: [Group-time effects by hand](estimate-a-rollout-that-came-in-waves.md#group-time-effects-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/not-yet-treated-zones

## nuisance model

A nuisance model is a model that has to be fitted to get an estimate but isn't what the analysis is after, such as a model of who gets a treatment when the question is what the treatment does.

- Comes before: doubly robust estimator
- Comes before: cross-fitting
- Comes before: orthogonal score
- Defined in: [Doubly robust estimation by hand](combine-an-outcome-model-and-a-choice-model.md#doubly-robust-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/nuisance-model

## one-sided non-compliance

One-sided non-compliance, in an experiment, is when people offered a treatment may decline it, but nobody else can get it. Everyone treated is then someone who took up the offer, so the effect on the treated can be estimated if the offer works only through the treatment.

- Defined in: [Hold the methods to a randomised benchmark](combine-an-outcome-model-and-a-choice-model.md#hold-the-methods-to-a-randomised-benchmark)
- Address: https://rollingedition.com/concepts/causal-inference/one-sided-non-compliance

## open path

An open path is a route along the arrows of a causal graph, whichever way they point, through which two variables can be statistically related; a blocked path carries no such link. To read their relation as the effect of one on the other, every open path that isn't part of that effect has to be blocked.

- Also: blocked path
- Comes before: d-separation
- A kind of: path
- Defined in: [Paths and d-separation](draw-the-graph-before-the-data.md#paths-and-d-separation)
- Address: https://rollingedition.com/concepts/causal-inference/open-path

## orthogonal score

In double machine learning, an orthogonal score is an estimating formula built so that small errors in the supporting models, which predict treatment and outcome, barely change the effect estimate. That lets the supporting models be flexible ones without adding much bias.

- Part of: double machine learning
- Defined in: [Double machine learning](combine-an-outcome-model-and-a-choice-model.md#double-machine-learning)
- Address: https://rollingedition.com/concepts/causal-inference/orthogonal-score

## overlap

Overlap, in causal inference, is the presence of both treated and untreated units with the same measured characteristics. Where it's missing there is no one comparable, so an estimate of the effect there has to extrapolate from units that differ.

- Computed from: propensity score
- Comes before: double machine learning
- Defined in: [Overlap and trimming](match-and-weight-the-users-who-chose.md#overlap-and-trimming)
- Address: https://rollingedition.com/concepts/causal-inference/overlap

## parallel trends

Parallel trends is the assumption that, without the treatment, the treated and comparison groups' outcomes would have changed by the same amount on average. Difference in differences relies on it to read the extra change as the effect.

- Comes before: difference in differences
- Comes before: group-time effect
- Defined in: [Two groups and two periods](compare-before-and-after-against-zones-that-waited.md#two-groups-and-two-periods)
- Address: https://rollingedition.com/concepts/causal-inference/parallel-trends

## partially linear model

A partially linear model, in causal inference, describes an outcome as a constant times the treatment, plus an unknown function of the covariates, often fitted by machine learning, plus noise. It gives everyone the same effect; where effects differ, it estimates a weighted average of them.

- Contrasts with: interactive model
- Implemented by: doubleml 0.11.5
- Implemented by: econml 0.17.1
- Defined in: [Double machine learning](combine-an-outcome-model-and-a-choice-model.md#double-machine-learning)
- Address: https://rollingedition.com/concepts/causal-inference/partially-linear-model

## path

A path, in a causal graph, is a chain of arrows that connects two variables, whichever way each arrow points. A path that runs forward from cause to effect carries some or all of that effect, and any other can carry an association that isn't an effect.

- Comes before: d-separation
- Part of: causal graph
- Defined in: [Confounders, colliders and mediators](draw-the-graph-before-the-data.md#confounders-colliders-and-mediators)
- Address: https://rollingedition.com/concepts/causal-inference/path

## pilot fit

In this book, a pilot fit is an extra curve fitted near the cutoff of a regression discontinuity study, one degree more flexible than the main line. It estimates how far that line is off at the cutoff, so that the result can be corrected.

- Part of: bias correction
- Defined in: [Correct the bias and write the interval by hand](read-the-effect-at-a-threshold.md#bias-corrected-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/pilot-fit

## placebo test

A placebo test is a check that repeats a causal analysis where no effect should exist, such as on places or dates that had no treatment. If it finds effects as large as the real one, the real result may come from chance or from the method, not the treatment.

- Computed from: synthetic control
- A kind of: https://rollingedition.com/concepts/experimentation/permutation-test
- Defined in: [Placebo zones and rank](build-a-synthetic-control-for-one-zone.md#placebo-zones-and-rank)
- Address: https://rollingedition.com/concepts/causal-inference/placebo-test

## positivity

Positivity is the assumption that people of every kind, as described by their measured characteristics, have some chance of getting each treatment. Where one kind always gets a treatment, or never does, the data hold nobody like them to compare them with.

- Measured from: overlap
- Comes before: g-computation
- Comes before: doubly robust estimator
- Defined in: [The assumptions behind an estimate](draw-the-graph-before-the-data.md#the-assumptions-behind-an-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/positivity

## pre-trend

A pre-trend is a difference in how the treated and comparison groups were already changing before the treatment began. Finding one casts doubt on a difference-in-differences estimate, which assumes the two would have moved together without the treatment.

- A kind of: difference in differences
- Defined in: [The event study](compare-before-and-after-against-zones-that-waited.md#the-event-study)
- Address: https://rollingedition.com/concepts/causal-inference/pre-trend

## propensity score

A propensity score is the probability that a person gets the treatment, given what's known about them beforehand. Matching or weighting people by it can balance the treated and untreated groups on those known characteristics, though not on anything unmeasured.

- Defined in: [The choice model by hand](match-and-weight-the-users-who-chose.md#the-choice-model-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/propensity-score

## Qini area

The Qini area is a score for how well a model ranks people by how much a treatment will change their outcome. It's the area between the Qini curve, which plots the extra outcomes gained by treating people in that order, and the line for treating them in random order.

- Computed from: Qini curve
- Defined in: [Uplift on the discount offer](find-who-the-pass-helps-and-whom-to-offer-it.md#uplift-on-the-discount-offer)
- Address: https://rollingedition.com/concepts/causal-inference/qini-area

## Qini curve

A Qini curve is a chart for judging uplift models, which rank people by how much a treatment is predicted to change their outcome. It plots the extra outcomes gained against the share of people treated, highest predicted effect first; a better ranking's curve tends to climb faster at the start.

- Computed from: uplift
- Defined in: [Uplift on the discount offer](find-who-the-pass-helps-and-whom-to-offer-it.md#uplift-on-the-discount-offer)
- Address: https://rollingedition.com/concepts/causal-inference/qini-curve

## R-learner

The R-learner is a method for estimating how a treatment's effect varies from person to person. It first predicts the outcome and the treatment from each person's traits, then fits the effect to what those predictions leave unexplained.

- A kind of: meta-learner
- Computed from: propensity score
- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/r-learner

## refuter

A refuter is a check on a causal estimate: it reruns the analysis with one thing changed, such as swapping the treatment for random values, and compares the results. An estimate that doesn't react as it should is suspect, but one that does can still be wrong.

- Implemented by: dowhy 0.14
- Defined in: [Refuters, and what they miss](test-the-answer-against-what-could-break-it.md#refuters-and-what-they-miss)
- Address: https://rollingedition.com/concepts/causal-inference/refuter

## regression adjustment

Regression adjustment is a way to estimate a treatment's effect: fit a regression of the outcome on the treatment and on characteristics measured before it. The treatment's coefficient then compares like with like on those characteristics, which can reduce bias in observational data and noise in experiments.

- Close to: https://rollingedition.com/concepts/experimentation/regression-adjustment
- Defined in: [Adjust for history](estimate-what-the-delivery-pass-did.md#one-adjustment-for-history)
- Address: https://rollingedition.com/concepts/causal-inference/regression-adjustment

## regression discontinuity

A regression discontinuity (RD) is a way to estimate a treatment's effect when a cutoff on some score determines who gets it. If nothing else changes at the cutoff, the jump in the outcome between the cases closest to it on each side estimates the effect there.

- Also: RD
- Defined in: [Read the effect at a threshold](read-the-effect-at-a-threshold.md)
- Address: https://rollingedition.com/concepts/causal-inference/regression-discontinuity

## robustness value

A robustness value is the smallest strength that an unmeasured confounder would need, in its links with both the treatment and the outcome, to change a study's conclusion. A high value means that only a strong confounder could overturn the result, not that there isn't one.

- Contrasts with: refuter
- Defined in: [Bound the bias from what was not logged](test-the-answer-against-what-could-break-it.md#bound-the-bias-from-what-was-not-logged)
- Address: https://rollingedition.com/concepts/causal-inference/robustness-value

## S-learner

The S-learner is a way to estimate, with a single prediction model, how a treatment's effect varies between people. The treatment is one of the model's inputs, and a person's estimated effect is the model's prediction with the treatment switched on minus its prediction with it switched off.

- A kind of: meta-learner
- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/s-learner

## sensitivity bound

A sensitivity bound is the range that a causal estimate could move across if an unmeasured common cause of the treatment and the outcome had a given strength. If the range stays away from zero, a cause of that strength couldn't by itself account for the whole estimate.

- True for: doubleml 0.11.5
- Computed from: partially linear model
- Implemented by: doubleml 0.11.5
- Defined in: [Bound the bias from what was not logged](test-the-answer-against-what-could-break-it.md#bound-the-bias-from-what-was-not-logged)
- Address: https://rollingedition.com/concepts/causal-inference/sensitivity-bound

## sharp regression discontinuity

A sharp regression discontinuity is a study design for a treatment that a cutoff on some score decides alone: everyone on one side gets it and no one on the other does. Comparing cases on the two sides, right at the cutoff, estimates the effect there.

- Also: sharp
- A kind of: regression discontinuity
- Defined in: [Fit each side of the line at 4,000 cents](read-the-effect-at-a-threshold.md#a-sharp-line-at-4000-cents)
- Address: https://rollingedition.com/concepts/causal-inference/sharp-regression-discontinuity

## staggered adoption

Staggered adoption is a rollout in which groups get the same change at different times. Groups that don't have it yet can serve as the comparison for those that do.

- Defined in: [Staggered adoption and two-way fixed effects](estimate-a-rollout-that-came-in-waves.md#staggered-adoption-and-two-way-fixed-effects)
- Address: https://rollingedition.com/concepts/causal-inference/staggered-adoption

## standardised mean difference

The standardised mean difference is the gap between two groups' averages on a variable, divided by the variable's standard deviation, pooled over the two groups. Having no units, it can be compared across variables, and it's used to check whether groups are alike.

- Also: SMD
- Computed from: inverse probability weighting
- Defined in: [Balance before and after](match-and-weight-the-users-who-chose.md#balance-before-and-after)
- Address: https://rollingedition.com/concepts/causal-inference/standardised-mean-difference

## SUTVA

SUTVA, the stable-unit-treatment-value assumption, states that no person's outcome depends on anyone else's treatment, and that the treatment is the same for everyone who gets it. It fails when people affect one another, as when one person's vaccine also protects their neighbours.

- Also: stable-unit-treatment-value assumption
- Comes before: meta-learner
- Comes before: difference in differences
- Comes before: synthetic control gap
- Defined in: [The assumptions behind an estimate](draw-the-graph-before-the-data.md#the-assumptions-behind-an-estimate)
- Address: https://rollingedition.com/concepts/causal-inference/sutva

## synthetic control

A synthetic control is a stand-in for one treated unit, such as a region with a new policy, built as a weighted average of untreated ones. Its weights are chosen to track the treated unit before the treatment, so that it can estimate what would have happened without it.

- A kind of: counterfactual
- Contrasts with: https://rollingedition.com/concepts/time-series-forecasting/forecast
- Contrasts with: difference in differences
- Implemented by: pysyncon 1.7.1
- Defined in: [Why an average of donors fails](build-a-synthetic-control-for-one-zone.md#why-an-average-of-donors-fails)
- Address: https://rollingedition.com/concepts/causal-inference/synthetic-control

## synthetic control gap

A synthetic control gap is the difference, in each period, between a treated unit's outcome and that of its synthetic control, a weighted mix of untreated units. If the two moved together before the treatment, the gap after it starts is the estimate of the effect.

- Computed from: synthetic control
- Defined in: [Why an average of donors fails](build-a-synthetic-control-for-one-zone.md#why-an-average-of-donors-fails)
- Address: https://rollingedition.com/concepts/causal-inference/synthetic-control-gap

## T-learner

The T-learner fits two prediction models, one to the treated and one to the untreated, to estimate how a treatment's effect varies between people. A person's estimated effect is the difference between the two models' predictions for them.

- A kind of: meta-learner
- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/t-learner

## take-up

Take-up is the share of the people offered something, such as a discount or a treatment, who accept it. The lower it is, the more the offer's average effect is diluted by people who didn't accept.

- Defined in: [Hold the methods to a randomised benchmark](combine-an-outcome-model-and-a-choice-model.md#hold-the-methods-to-a-randomised-benchmark)
- Address: https://rollingedition.com/concepts/causal-inference/take-up

## two-stage least squares

Two-stage least squares (2SLS) is a regression method for estimating an effect using an instrument: something that shifts the treatment, affects the outcome in no other way and shares no causes with it. It first predicts the treatment from the instrument, then regresses the outcome on that prediction.

- Also: 2SLS
- Computed from: first stage
- Implemented by: linearmodels 7.1
- Defined in: [Two-stage least squares, by hand](use-a-randomised-nudge-as-an-instrument.md#two-stage-least-squares)
- Address: https://rollingedition.com/concepts/causal-inference/two-stage-least-squares

## two-way fixed effects

Two-way fixed effects (TWFE) is a regression for repeated measurements of the same units that gives each unit and each period its own constant, plus a term for being treated. It can mislead when units start treatment at different times and effects vary.

- Also: TWFE
- Contrasts with: group-time effect
- Computed from: difference in differences
- Implemented by: pyfixest 0.70.1
- Defined in: [Staggered adoption and two-way fixed effects](estimate-a-rollout-that-came-in-waves.md#staggered-adoption-and-two-way-fixed-effects)
- Address: https://rollingedition.com/concepts/causal-inference/two-way-fixed-effects

## uplift

Uplift is the change in an outcome that a treatment causes, usually estimated for people with the same characteristics, such as the extra orders that a discount brings. Ranking people by their predicted uplift is a way to choose whom to treat when the budget can't cover everyone.

- Measured from: meta-learner
- Defined in: [Uplift on the discount offer](find-who-the-pass-helps-and-whom-to-offer-it.md#uplift-on-the-discount-offer)
- Address: https://rollingedition.com/concepts/causal-inference/uplift

## Wald ratio

The Wald ratio is the difference that an instrument, such as a random invitation, makes to the outcome, divided by the difference that it makes to who gets treated. If the instrument pushes nobody the opposite way, the ratio estimates the treatment's effect on the people it moved to take it.

- Formula: `Wald ratio = (mean orders, messaged minus not) / (share buying, messaged minus not)`
- Computed from: intention-to-treat effect
- Computed from: first stage
- Defined in: [Wald and the LATE](use-a-randomised-nudge-as-an-instrument.md#wald-and-the-late)
- Address: https://rollingedition.com/concepts/causal-inference/wald-ratio

## weak instrument

A weak instrument is an instrumental variable that changes who gets the treatment so little that the change is hard to tell from noise. The estimate divides by that small change, so it becomes unstable and can be badly biased, even with a lot of data.

- A kind of: instrument
- Measured from: first stage
- Defined in: [Weak instruments](use-a-randomised-nudge-as-an-instrument.md#weak-instruments)
- Address: https://rollingedition.com/concepts/causal-inference/weak-instrument

## X-learner

The X-learner estimates how a treatment's effect varies between people by filling in the outcomes that nobody observed. It predicts what each group would have had under the other treatment, fits a model to the resulting effects in each group, and combines the two models. It suits groups of unequal size.

- A kind of: meta-learner
- Computed from: propensity score
- Defined in: [Meta-learners by hand](find-who-the-pass-helps-and-whom-to-offer-it.md#meta-learners-by-hand)
- Address: https://rollingedition.com/concepts/causal-inference/x-learner
