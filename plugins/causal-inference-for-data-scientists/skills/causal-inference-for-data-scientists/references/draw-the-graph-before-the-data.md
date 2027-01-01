---
title: "Causal Inference for Data Scientists"
chapter: "Draw the graph before the data"
chapter_id: draw-the-graph-before-the-data
book: causal-inference-for-data-scientists
edition: 2027.01.1
verified: 2027-01-01
edition_code: A1BQ-CVHM
canonical: https://rollingedition.com/causal-inference-for-data-scientists/draw-the-graph-before-the-data
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Draw the graph before the data,” chapter 2 of Causal Inference for Data Scientists, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/causal-inference-for-data-scientists/draw-the-graph-before-the-data. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Draw the graph before the data

By the end of this chapter you can draw a [causal graph](#confounders-colliders-and-mediators) for the delivery pass, read off the set of variables it marks for adjustment, and check some of the graph's claims against the logs. Chapter 1 adjusted for three covariates and called that choice rough. Here the choice comes from a picture of how the app works, and the picture is then tested against the data.

The logs also record each user's in-app rating and the fee they paid for each order. Adding those to the regression looks like more care, and it changes the answer. The question for this chapter is which variables belong in the adjustment, and which must stay out even though they are in the logs.

## What fills in the missing outcome {#what-the-potential-outcomes-are}

Each user has two potential outcomes, and the logs hold exactly one of them. A **counterfactual** is the outcome that a person, or any other unit, would have had under a treatment they didn't get, such as how a patient would have done without the drug they took. It's never observed, so estimating it takes assumptions. Here a buyer's orders with the pass are in the logs. The orders that the same buyer would have placed without it are the counterfactual, and they are not in the logs, because that buyer bought the pass. [Chapter 1](#the-naive-difference) defined the two outcomes and the two averages, and this chapter does not repeat them. What it adds is what an estimate needs beyond the definitions.

A missing potential outcome has to be filled in from somewhere. The usual source is the users who did not buy. To use them, you have to believe that, once the users are compared on the right variables, a non-buyer's orders stand in for what a buyer's orders would have been. That belief is an assumption.

Every estimate needs two things. The first is the estimand, the average the question is about, such as the ATT, the average over the buyers; [chapter 1](#the-naive-difference) defined it, and this chapter does not define it again. The second is the set of assumptions that connects the comparison that the logs allow to the missing outcomes. The estimand says what question is asked, and the assumptions say when the data can answer it. The next section sets out the assumptions.

## The assumptions behind an estimate {#the-assumptions-behind-an-estimate}

Four assumptions carry every estimate in this book. Each one is stated in plain words first.

In causal inference, **consistency** is the assumption that someone's observed outcome is the one they would have had if assigned the treatment that they in fact received. It can fail when one name covers versions of a treatment that work differently. Hernán and Robins write it as an equality, between the observed outcome and the potential outcome under the treatment received, in [*Causal Inference: What If*](https://miguelhernan.org/whatifbook). It is a statement about how the logs are made: a buyer's recorded orders must be the orders under the pass, and a non-buyer's must be the orders without it.

**SUTVA**, the stable-unit-treatment-value assumption, states that no person's outcome depends on anyone else's treatment, and that the treatment is the same for everyone who gets it. It fails when people affect one another, as when one person's vaccine also protects their neighbours. The first half is what the companion book calls *interference*, and it treats the topic in its [section on users who share couriers](https://rollingedition.com/experimentation-and-ab-testing/s/users-who-share-couriers). The second half is assumed here, not shown. A buyer who gets a discount through a friend may hold a different version of the pass from anyone else, and the logs cannot tell the two apart. [Chapter 10](#leaving-out-harbour) comes back to the first half when it leaves the Harbour zones out of the [donor pool](#why-an-average-of-donors-fails).

**Exchangeability given covariates** is the assumption that, among people with the same measured characteristics, those who got a treatment and those who didn't would have had the same distribution of outcomes if treated alike. Without it, the difference between them may come from who got the treatment, not from what it did. Here it says that, among users who share the logged covariates, buyers and non-buyers have the same distribution of potential outcomes. Hernán and Robins call this conditional exchangeability. It is the assumption the adjustment carries, and it fails when the logged covariates leave a confounding [path](#confounders-colliders-and-mediators) open.

**Positivity** is the assumption that people of every kind, as described by their measured characteristics, have some chance of getting each treatment. Where one kind always gets a treatment, or never does, the data hold nobody like them to compare them with. Here, if every user of some kind bought the pass, nobody could stand in for those buyers' missing outcomes. Unlike the others, positivity can be checked on the data, and [chapter 3](#overlap-and-trimming) checks it.

No data can check exchangeability, and no data can check consistency or SUTVA, because all three are about outcomes that the logs never record. What the logs can check is partly the graph's claims, which [the data can reject a graph](#the-data-can-reject-a-graph) takes up. The simulator satisfies all four, because the book built it so: it gives every user some chance of buying the pass, even if a small one, and it gives every user one version of the pass. The app's real data carries no such guarantee, and nothing in this book claims that it does.

From here on, the chapter says "effect" and "caused" only for estimates whose assumptions this section has stated.

## Confounders, colliders and mediators {#confounders-colliders-and-mediators}

Exchangeability holds given the *right* covariates, and the logs hold variables that must stay out. This section sorts one from the other, starting with the words it needs.

A **causal graph** is a diagram of what causes what: each variable is a node, and an arrow runs from each direct cause to its effect. It states an analyst's assumptions, and shows which variables to adjust for when estimating an effect.

A **path**, in a causal graph, is a chain of arrows that connects two variables, whichever way each arrow points. A path that runs forward from cause to effect carries some or all of that effect, and any other can carry an association that isn't an effect. The first kind, with every arrow pointing forward, is a *directed* path.

A **descendant** of a variable, in a causal graph, is any variable reached by following the arrows forward from it, directly or through others. It's something that the variable may affect, so controlling for a treatment's descendants can bias the estimated effect.

Three kinds of variable can stand between the pass and orders, and each one needs a different treatment. The first is the confounder that [chapter 1](#the-gap-before-the-pass) held fixed, and it must be held fixed before the groups are compared.

The second sits between the treatment and the outcome, on a directed path. A **mediator** is a variable through which a treatment has some or all of its effect: the treatment changes it, and it changes the outcome. Adjusting for it as if it were a confounder can take that part out of the estimate and add bias.

The third kind works the other way round. A **collider** is a variable caused by two others, so that on a path through a causal graph two arrows point into it. Controlling for it, or selecting cases by it, can make its causes look related when they aren't, or distort how they are related. In the graph's terms, conditioning on it opens that path, so it stays out of the adjustment unless another variable in the set blocks the opened path. pre_orders is a collider on paths such as city → pre_orders ← U_rate, where two arrowheads meet at it, and it is in the set because city, platform, zone and new, which are in it too, block the paths it opens.

The logs hold one collider and one mediator. The pass causes a user's **rating**, and so do the user's orders, so the rating is a collider. The pass also sets the **fee** to zero for every buyer, and the fee affects how many orders a user places, so the fee is a mediator.

In a randomised test, the companion book's [section on what must never be a covariate](https://rollingedition.com/experimentation-and-ab-testing/s/what-must-never-be-a-covariate) makes the same point about variables measured after treatment.

Start with the rating. The simulator makes the rating a rounded number on a five-point scale. Its average rises with the pass and with the orders placed after week 0. Before running anything, predict: will adding the rating to the seven covariates that [the backdoor section](#the-backdoor-criterion) justifies move the pass coefficient toward the true ATT, away from it, or nowhere? Then run the regression, which shows what a collider does.

Example `collider-bias` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.1:

```python
"""The planted rating is a collider: the pass and the orders both cause it. Adding it to the adjustment set moves the
regression's pass coefficient away from the truths, beside which the two estimates are printed. The point the prose
rests on is the second estimate's distance from the first."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, world
from lib.bootstrap import bootstrap_interval
from lib.graphs import adjustment_design, resampled_coefficient
from lib.ols import hc1_ols

# the book's minimal adjustment set (chapter 2's backdoor section), then the same set with the rating added
MINIMAL = ("city", "log_basket", "new", "office", "platform", "pre_orders", "zone")

logs = world.scenario("delivery-pass").observed
y = logs["orders"].astype(float)
n = len(y)
X, names = adjustment_design(logs, MINIMAL)
assert names[1] == "pass"                       # the pass coefficient is column 1, after the intercept
X_rating = np.column_stack([X, logs["rating"].astype(float)])


def pass_coefficient(design):
    """The regression's pass coefficient, on the whole sample (the point estimate)."""
    beta, _ = hc1_ols(design, y)
    return beta[1]


def interval(design, purpose):
    """A 95% percentile bootstrap over users (B = 500), drawn from the example's own named stream."""
    return bootstrap_interval(lambda idx: resampled_coefficient(design, y, idx),
                              n, world.stream(f"analysis/collider-bias/{purpose}"), B=500)


est_minimal = pass_coefficient(X)
lo_m, hi_m = interval(X, "bootstrap-minimal")
est_rating = pass_coefficient(X_rating)
lo_r, hi_r = interval(X_rating, "bootstrap-with-rating")

report.show("n", report.count(n))
report.show("adjusted for", "the seven pre-treatment covariates in chapter 2's minimal set")
report.show("regression's pass coefficient, minimal set (orders per user)",
            f"{report.fixed(est_minimal, 3)} {report.interval(lo_m, hi_m, 3)}")
report.show("regression's pass coefficient, minimal set plus rating (collider, orders per user)",
            f"{report.fixed(est_rating, 3)} {report.interval(lo_r, hi_r, 3)}")
report.show("shift from adding the rating (orders per user)", report.fixed(est_rating - est_minimal, 3))
report.show("method", "percentile bootstrap over users, B = 500, 95%; each line is a regression, not the ATT or the ATE")
report.show("true effect (simulator), ATT for buyers, orders per user",
            report.fixed(world.expected_difference("delivery-pass", "ATT"), 3))
report.show("true effect (simulator), ATE for all users, orders per user",
            report.fixed(world.expected_difference("delivery-pass", "ATE"), 3))
```

Output:

```text
n: 20,000
adjusted for: the seven pre-treatment covariates in chapter 2's minimal set
regression's pass coefficient, minimal set (orders per user): 0.218 [0.133, 0.302]
regression's pass coefficient, minimal set plus rating (collider, orders per user): 0.092 [0.001, 0.178]
shift from adding the rating (orders per user): -0.127
method: percentile bootstrap over users, B = 500, 95%; each line is a regression, not the ATT or the ATE
true effect (simulator), ATT for buyers, orders per user: 0.245
true effect (simulator), ATE for all users, orders per user: 0.237
```

Adding the rating pulls the coefficient away from the truth. The regression on the seven covariates gives 0.218 [0.133, 0.302] orders per user, and adding the rating moves it to 0.092 [0.001, 0.178]. The simulator's true ATT for buyers is 0.245. The first interval contains that truth, and the second does not. The intervals are 95% percentile bootstraps over users, with 500 resamples.

The reason is the two arrows into the rating. Among users with the same rating, a buyer tends to have placed fewer orders than a non-buyer, because the pass raised the rating, so the buyer needs fewer orders to reach the same score. The comparison that the regression makes at each rating therefore runs against the pass. The rating is a collider, and conditioning on it manufactures a difference that the pass did not cause.

The fee is the opposite case: the pass causes it, and it causes orders. The pass sets the fee to zero for holders, so if you hold the fee fixed, you are asking what the pass did while the fee stayed where it was, which is a different question from what the pass did through every route.

Example `mediator-bias` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.1:

```python
"""The planted fee is a mediator: the pass removes the fee for its holders, and the fee moves the orders. Holding the
fee fixed gives a controlled direct effect at zero fee, which extrapolates to the one fee level no holder pays; the
printed truth for the direct part of the ATT shows whether its interval holds that part."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, world
from lib.bootstrap import bootstrap_interval
from lib.graphs import adjustment_design, resampled_coefficient
from lib.ols import hc1_ols

# chapter 2's minimal set; the total effect leaves the fee out, the direct estimate holds it fixed
MINIMAL = ("city", "log_basket", "new", "office", "platform", "pre_orders", "zone")

logs = world.scenario("delivery-pass").observed
y = logs["orders"].astype(float)
n = len(y)
X_total, names = adjustment_design(logs, MINIMAL)
assert names[1] == "pass"
# the fee is zero for every holder, so with the fee held fixed the pass coefficient reads only the non-holders' fee
# slope, extrapolated down to zero: the only non-holders who pay no fee are office accounts, so the interval is wide
X_direct = np.column_stack([X_total, logs["fee_per_order"].astype(float)])

no_fee = (logs["pass"] == 0) & (logs["fee_per_order"] == 0)
assert (logs["office"][no_fee] == 1).all()  # every non-holder with no fee is an office account


def interval(design, purpose):
    """A 95% percentile bootstrap over users (B = 500), drawn from the example's own named stream."""
    return bootstrap_interval(lambda idx: resampled_coefficient(design, y, idx),
                              n, world.stream(f"analysis/mediator-bias/{purpose}"), B=500)


total = hc1_ols(X_total, y)[0][1]
lo_t, hi_t = interval(X_total, "bootstrap-total")
direct = hc1_ols(X_direct, y)[0][1]
lo_d, hi_d = interval(X_direct, "bootstrap-direct")

att = world.expected_difference("delivery-pass", "ATT")
truth = world.scenario("delivery-pass").truth
direct_part = att * truth["direct share of ATT"]   # the direct part of the ATT, in orders per user
assert lo_d <= direct_part <= hi_d         # the direct interval holds the direct part (the example's claim)

report.show("n", report.count(n))
report.show("total, regression's pass coefficient, fee not adjusted for (orders per user)",
            f"{report.fixed(total, 3)} {report.interval(lo_t, hi_t, 3)}")
report.show("direct, regression's pass coefficient, fee adjusted for (orders per user)",
            f"{report.fixed(direct, 3)} {report.interval(lo_d, hi_d, 3)}")
report.show("shift from adjusting for the fee (orders per user)", report.fixed(direct - total, 3))
report.show("non-holders who pay no fee", report.count(int(no_fee.sum())))
report.show("method", "percentile bootstrap over users, B = 500, 95%; each line is a regression, not the ATT or the ATE")
report.show("true effect (simulator), ATT for buyers, orders per user", report.fixed(att, 3))
report.show("true fee channel share of the ATT (simulator)", report.fixed(truth["fee share of ATT"], 3))
report.show("true direct share of the ATT (simulator)", report.fixed(truth["direct share of ATT"], 3))
report.show("true direct part of the ATT (simulator), orders per user", report.fixed(direct_part, 3))
```

Output:

```text
n: 20,000
total, regression's pass coefficient, fee not adjusted for (orders per user): 0.218 [0.146, 0.303]
direct, regression's pass coefficient, fee adjusted for (orders per user): 0.055 [-0.237, 0.351]
shift from adjusting for the fee (orders per user): -0.163
non-holders who pay no fee: 32
method: percentile bootstrap over users, B = 500, 95%; each line is a regression, not the ATT or the ATE
true effect (simulator), ATT for buyers, orders per user: 0.245
true fee channel share of the ATT (simulator): 0.353
true direct share of the ATT (simulator): 0.647
true direct part of the ATT (simulator), orders per user: 0.158
```

The total regression, which does not adjust for the fee, is the seven-covariate regression of [the collider example](#confounders-colliders-and-mediators), and it gives 0.218 [0.146, 0.303] orders per user. Its interval differs in the second decimal from the collider example's, because each example draws its own bootstrap. Holding the fee fixed gives 0.055 [-0.237, 0.351] orders per user, a shift of -0.163. That is the controlled direct effect at zero fee, the pass's effect with the fee held at zero. Its interval runs from below zero to above it, so the estimate is too noisy to read as a result.

The reason is in the design. Every buyer pays no fee, so holding the fee fixed has to extrapolate. Only 32 non-buyers pay no fee, and all of them are office accounts, whose fee is zero because of the office, not the pass. The regression draws a line through the non-buyers' fee slope and reads it down to zero.

In the simulator, the fee channel carries 0.353 of the ATT, and the rest, 0.647, is direct. Of the 0.245 orders per user that buyers gain, the direct part is 0.158, and the direct interval contains it. It also contains zero and the total estimate, so the example cannot tell the direct effect from either. The point of the example is that adjusting for a mediator changes what the regression estimates, and that the change can be too noisy to read.

Both variables are descendants of the pass, which is why they stay out of the adjustment. The [paths section](#paths-and-d-separation) and [the backdoor criterion](#the-backdoor-criterion) give the rule behind that.

## Paths and d-separation {#paths-and-d-separation}

An **open path** is a [route along the arrows](#confounders-colliders-and-mediators) of a causal graph, whichever way they point, through which two variables can be statistically related; a **blocked path** carries no such link. To read their relation as the effect of one on the other, every open path that isn't part of that effect has to be blocked.

**Blocking** a path in a causal graph means stopping it from carrying association between its two ends. Adjusting for a variable on the path blocks it, except at a collider, where two arrows meet: there the path is already blocked, and adjusting can open it. Pearl (2009), in [*Causal inference in statistics: An overview*, *Statistics Surveys* 3: 96–146](https://doi.org/10.1214/09-SS057), gives the rule in full. A set of variables blocks a path if it contains a non-collider on the path, or if the path contains a collider that is outside the set and has no descendant in it. The collider half of the rule is the one that the [rating result](#confounders-colliders-and-mediators) showed. It reaches past the collider itself: conditioning on one of the collider's descendants opens the path too.

**d-separation** is a property of two variables in a causal graph: a given set of other variables blocks every path between them. If the graph is right, the two are then independent once that set is held fixed. Such a pair is called **d-separated** given the set.

Example `d-separation-by-hand` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.1:

```python
"""Four small graphs, each checked by hand: which pairs are independent given which sets. The point the prose rests on
is the collider line: x and y are independent given nothing, and dependent once the collider is conditioned on."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

from lib import report
from lib.graphs import Graph, d_separated

# the four shapes every later check reduces to; x and y are the pair checked in each
SHAPES = {
    "chain": Graph([("x", "m"), ("m", "y")]),                              # x -> m -> y
    "fork": Graph([("c", "x"), ("c", "y")]),                               # x <- c -> y
    "collider": Graph([("x", "k"), ("y", "k")]),                           # x -> k <- y
    "collider with a descendant": Graph([("x", "k"), ("y", "k"), ("k", "d")]),  # k -> d: d stands for a descendant
}

# the conditioning sets checked for each shape, the empty set first
SETS = {
    "chain": [(), ("m",)],
    "fork": [(), ("c",)],
    "collider": [(), ("k",)],
    "collider with a descendant": [(), ("k",), ("d",)],
}

# the answers a reader can work out by hand; the code must agree, or the example fails
EXPECTED = {
    ("chain", ()): "dependent", ("chain", ("m",)): "independent",
    ("fork", ()): "dependent", ("fork", ("c",)): "independent",
    ("collider", ()): "independent", ("collider", ("k",)): "dependent",
    ("collider with a descendant", ()): "independent",
    ("collider with a descendant", ("k",)): "dependent",
    ("collider with a descendant", ("d",)): "dependent",
}

for shape, graph in SHAPES.items():
    for Z in SETS[shape]:
        answer = "independent" if d_separated(graph, {"x"}, {"y"}, Z) else "dependent"
        assert answer == EXPECTED[(shape, Z)], (shape, Z, answer)
        given = ", ".join(Z) if Z else "nothing"
        report.show(f"{shape}, x and y given {given}", answer)

# the collider's one path, listed and then blocked or opened, so the reader can see why the answer changes
collider = SHAPES["collider"]
for Z in ((), ("k",)):
    state = "blocked" if d_separated(collider, {"x"}, {"y"}, Z) else "open"
    report.show(f"collider, the path from x to y given {', '.join(Z) or 'nothing'}",
                f"{len(collider.simple_paths('x', 'y'))} path, {state}")
```

Output:

```text
chain, x and y given nothing: dependent
chain, x and y given m: independent
fork, x and y given nothing: dependent
fork, x and y given c: independent
collider, x and y given nothing: independent
collider, x and y given k: dependent
collider with a descendant, x and y given nothing: independent
collider with a descendant, x and y given k: dependent
collider with a descendant, x and y given d: dependent
collider, the path from x to y given nothing: 1 path, blocked
collider, the path from x to y given k: 1 path, open
```

Four small graphs, each checked by hand, show the rule at work. In the first two, a chain and a fork, conditioning on the middle variable closes the path. With nothing in the set, the two ends are d-connected, which in any data faithful to the graph means dependent (see [faithfulness](#why-discovery-is-not-here) below). Once the middle variable is in the set, they are independent. The collider reverses this. Its two causes are independent with nothing in the set, and dependent once the collider is in it. A descendant of the collider opens the path too, so conditioning on the descendant alone is enough to make the causes dependent. The example asserts each of these answers in code, so the claims here are checked, not only stated.

Adding the rating opens the path from the pass through the rating to the orders, which is why [the rating result](#confounders-colliders-and-mediators) moved.

Two variables joined by an arrow are never d-separated, whatever the set, because a direct arrow has no node to block it. So the rule bites only on paths that run the long way round, and the backdoor check in the next section looks at the indirect paths that start with an arrow into the pass.

## The backdoor criterion {#the-backdoor-criterion}

The **backdoor criterion** is a test, on a causal graph, for choosing what to control for: the variables must [block](#paths-and-d-separation) every path from the treatment to the outcome that starts with an arrow into the treatment, and include nothing that the treatment affects. If the graph is right, adjusting for them removes the confounding. A set that passes is an **adjustment set**. [Chapter 1](#the-assumed-graph-and-figure) cited this condition from Pearl's paper, [*Causal diagrams for empirical research*, *Biometrika* 82(4): 669–688](https://doi.org/10.1093/biomet/82.4.669). Pearl (1995) states it as a condition on a directed acyclic graph. The first half requires the set to block the confounding paths. The second half requires it to leave out every [descendant](#confounders-colliders-and-mediators) of the treatment. Under both halves, the rating and the fee are out. In any data that the graph describes, a set that meets this criterion makes exchangeability given that set hold.

The pass graph has seven observed variables that point into the pass: city, platform, zone, new, office, log_basket and pre_orders. Each one is also linked to orders by a path that goes around the pass, so each starts an open backdoor path. The one that needs explaining is pre_orders. The logs hold each user's count of orders before week 0, but not the user's underlying order rate. The graph has that rate as a latent node, U_rate, which the logs do not hold, and it moves both the pre-period count and the orders after week 0. So the path from the pass back through pre_orders to U_rate and then to orders is open unless pre_orders is in the set. Putting pre_orders in the set blocks that path, because the pass choice depends on the count itself, not on the rate: in the graph, the path runs pass ← pre_orders ← U_rate → orders, and pre_orders is a non-collider on it. A noisy proxy for a confounder that acts on the treatment directly reduces the bias but does not remove it, and this one works because the choice reads the count. log_basket works the same way. Pre-period orders are not a cause of later orders: in the simulator they cause none of them.

Chapter 1's three covariates, pre_orders, city and platform, leave out four of the seven. Code settles the claim.

Example `adjustment-sets` (Python 3.13.16 · dowhy 0.14 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scikit-learn 1.9.1 · scipy 1.18.1 · statsmodels 0.15.0 · threadpoolctl 3.8.0), passing in Edition 2027.01.1:

```python
"""The example finds the adjustment sets for the pass graph by hand and with DoWhy, and draws the graph with the set
shaded. The prose rests on the `minimal backdoor set, by hand` line, which DoWhy's sets must agree with."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import warnings

import pandas as pd
from dowhy import CausalModel

from lib import report, world
from lib.graphs import draw, is_backdoor_set, minimal_backdoor_sets, plan_graph

PRE_TREATMENT = ("city", "log_basket", "new", "office", "platform", "pre_orders", "zone")
CHAPTER_ONE = ("city", "platform", "pre_orders")

graph = plan_graph("delivery-pass")
report.show("graph", f"{len(graph.nodes)} nodes, {len(graph.edges)} edges, latent: " + ", ".join(sorted(graph.latent)))

# by hand: the minimal backdoor sets among the observed pre-treatment covariates
found = minimal_backdoor_sets(graph, "pass", "orders", PRE_TREATMENT)
assert len(found) == 1, found                  # one minimal set, and it is all seven
book_set = found[0]
report.show("minimal backdoor set, by hand", ", ".join(book_set))
report.show("chapter 1's set blocks every backdoor path", "yes" if is_backdoor_set(graph, "pass", "orders", CHAPTER_ONE) else "no")
report.show("the empty set blocks every backdoor path", "yes" if is_backdoor_set(graph, "pass", "orders", ()) else "no")

# by DoWhy: the graph as GML; the fee column is named fee_per_order in the logs and fee in the graph
logs = world.scenario("delivery-pass").observed
frame = pd.DataFrame({
    "city": logs["city"], "platform": logs["platform"], "new": logs["new"].astype(int),
    "office": logs["office"].astype(int), "zone": pd.Categorical(logs["zone"]).codes,
    "pre_orders": logs["pre_orders"], "log_basket": logs["log_basket"], "pass": logs["pass"].astype(int),
    "fee": logs["fee_per_order"], "orders": logs["orders"], "rating": logs["rating"],
})
with warnings.catch_warnings():
    warnings.simplefilter("ignore", UserWarning)  # DoWhy notes that the latent nodes are not in the data: expected
    model = CausalModel(data=frame, treatment="pass", outcome="orders", graph=graph.gml())
    identified = model.identify_effect(proceed_when_unidentifiable=True)

for key in sorted(identified.backdoor_variables):
    names = sorted(identified.backdoor_variables[key])
    report.show(f"DoWhy {key}, sorted", ", ".join(names))
    assert tuple(names) == book_set, (key, names)   # DoWhy's sets are the book's set
report.show("DoWhy estimands found, sorted", ", ".join(sorted(k for k, v in identified.estimands.items() if v)))

# the figure: the same graph, drawn by hand, the adjustment set shaded and the latent nodes dashed
POSITION = {   # laid out so no arrow runs through a label (checked by a geometric test, not by eye)
    "city": (0.9, 4.7), "platform": (0.0, 4.0), "zone": (0.7, 3.0), "new": (1.2, 2.3), "office": (0.1, 1.0),
    "log_basket": (0.0, 0.1), "U_rate": (3.8, 4.4), "pre_orders": (2.7, 4.6), "U_signup": (3.6, 0.1),
    "U_basket": (1.8, 0.1), "pass": (4.9, 1.8), "fee": (5.8, 1.4), "orders": (5.6, 3.0), "rating": (4.8, 4.9),
}
draw(graph, POSITION, book_set, "pass-graph")
report.show("figure pass-graph shades", ", ".join(book_set))
```

Output:

```text
graph: 14 nodes, 31 edges, latent: U_basket, U_rate, U_signup
minimal backdoor set, by hand: city, log_basket, new, office, platform, pre_orders, zone
chapter 1's set blocks every backdoor path: no
the empty set blocks every backdoor path: no
DoWhy backdoor, sorted: city, log_basket, new, office, platform, pre_orders, zone
DoWhy backdoor1, sorted: city, log_basket, new, office, platform, pre_orders, zone
DoWhy backdoor2, sorted: city, log_basket, new, office, platform, pre_orders, zone
DoWhy estimands found, sorted: backdoor, backdoor1, backdoor2, general1, general_adjustment
figure: figures/pass-graph.svg
figure pass-graph shades: city, log_basket, new, office, platform, pre_orders, zone
```

Chapter 1's set does not block every backdoor path: the example prints no. Nor does the empty set, which prints no. Only one minimal set exists among the observed pre-treatment covariates, and it is all seven: city, log_basket, new, office, platform, pre_orders, zone. Drop any one of them and a backdoor path opens.

DoWhy, 0.14, receives the same graph and identifies the same effect from it and the data columns. DoWhy's three backdoor keys each print the same seven covariates, sorted, and the example asserts that they equal the hand-built set. The sets are sorted before printing because DoWhy's order depends on the hash seed of the Python process, and an unsorted list would change between runs.

Figure 2.1 draws the same graph with the seven shaded. The shaded boxes are the adjustment set: city, platform, zone, new, office, log_basket and pre_orders. The three latent nodes are the dashed boxes in grey text: `U_rate`, `U_signup` and `U_basket`. The rating and the fee are the unshaded nodes on the right, and the arrows from the pass to them show why they stay out.

*Figure 2.1. The pass graph, with the adjustment set shaded and the latent nodes dashed.*

![The pass graph, drawn left to right: six of the seven shaded covariates sit in a column on the left, and pre-period orders sit nearer the pass. Arrows run from them to the pass and on to orders on the right, which has the rating above it and the fee below. The three latent nodes are dashed boxes between the covariates and the outcome.](https://rollingedition.ai/books/causal-inference-for-data-scientists/2027.01.1/figures/pass-graph.svg)

The set is the one that [chapter 3](#the-choice-model-by-hand) fits the choice model on, and chapters 4 and 5 use the same seven. The rough choice of chapter 1 is replaced by this one, and its reasons are the graph's.

## The front-door criterion {#the-front-door-criterion}

The **front-door criterion** is a set of conditions on a causal graph for estimating an effect whose confounders can't be measured. The treatment must act only through a measured variable that has no hidden confounders of its own, and its effect is then pieced together by way of that variable. That takes two steps: the treatment's effect on the variable, and the variable's effect on the outcome. Pearl (1995) gives the conditions. The variable must intercept every [directed path](#confounders-colliders-and-mediators) from the treatment to the outcome. No [backdoor path](#the-backdoor-criterion) may run from the treatment to the variable. And the treatment must [block](#paths-and-d-separation) every backdoor path from the variable to the outcome. Under those conditions the effect is identified without measuring the confounders.

No example in this chapter uses it, and the reason is in the graph. The fee is the only candidate, since the pass acts on orders through the fee, and the front door fails for three reasons. The simulator draws a direct arrow from the pass to orders that skips the fee, so the fee does not intercept every directed path: the first condition fails. The path pass ← office → fee is open, because office also sets the choice to buy, so the treatment does not block it: the second condition fails. And fee ← office → orders is a backdoor path from the fee to orders that the pass does not block: the third condition fails. The direct arrow is a feature of the simulator, and the app might not have one. Pearl's 2009 overview does not state the front-door criterion, so the sources for it stay with the 1995 paper.

## The data can reject a graph {#the-data-can-reject-a-graph}

A graph implies independences, and the logs can test some of them. If the pass graph is right, `office` and `zone` should be unrelated, since neither causes the other and every path between them runs through a [collider that is closed](#paths-and-d-separation). The R package dagitty lists the independences that a graph implies, in its [manual](https://cran.r-project.org/web/packages/dagitty/dagitty.pdf). The book's example takes the independences that the corrected graph implies and tests each one.

Example `graph-check` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.1:

```python
"""Each independence a graph implies is tested on the logs, and the verdict uses Holm's step-down rule at 5% within
each block. The corrected graph's implications all pass; the earlier, simpler graph implies five the logs reject."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

from lib import report, world
from lib.graphs import Graph, holm_rejections, implied_tests, plan_graph

# the pre-treatment covariates and the pass; the earlier graph's check adds the outcome
NODES = ("city", "log_basket", "new", "office", "platform", "pass", "pre_orders", "zone")
CATEGORICAL = {"city", "platform", "zone"}
ALPHA = 0.05

# a simpler graph someone could plausibly draw: no arrows from city, platform or zone to orders, no latent order rate,
# and an arrow from pre_orders to orders in its place
OLD = Graph([("pre_orders", "pass"), ("log_basket", "pass"), ("new", "pass"), ("platform", "pass"),
             ("city", "pass"), ("zone", "pass"), ("office", "pass"), ("pre_orders", "orders"), ("new", "orders"),
             ("pass", "orders"), ("pass", "fee"), ("fee", "orders"), ("pass", "rating"), ("orders", "rating")])

logs = world.scenario("delivery-pass").observed


def show(label, tests):
    """Print each test's p-value under its label."""
    for a, b, Z, p in tests:
        given = ", ".join(Z) if Z else "nothing"
        report.show(f"{label}, {a} and {b} independent given {given}", report.p_value(p))


# 1. the corrected graph: its implications among the tested nodes should all pass under the rule
corrected = plan_graph("delivery-pass")
tests, left_out = implied_tests(logs, corrected, NODES, CATEGORICAL)
show("corrected graph", tests)
threshold = ALPHA / len(tests)              # Holm's first step: the smallest p-value must beat alpha / m
report.show("corrected graph, independences tested", report.count(len(tests)))
report.show("corrected graph, pairs not tested because both nodes are categorical (city, platform, zone)",
            report.count(left_out))
report.show("corrected graph, Holm threshold for the smallest p-value (5% over the tests)", report.fixed(threshold, 4))
report.show("corrected graph, rejections under Holm at 5%",
            report.count(holm_rejections([t[3] for t in tests], ALPHA)))

# 2. the earlier graph: its implications the corrected graph does not make, tested on the same logs
old_tests, _ = implied_tests(logs, OLD, NODES + ("orders",), CATEGORICAL, skip_if=corrected)
show("old graph", old_tests)
report.show("old graph, independences the corrected graph does not imply, tested", report.count(len(old_tests)))
report.show("old graph, rejections under Holm at 5%",
            report.count(holm_rejections([t[3] for t in old_tests], ALPHA)))
```

Output:

```text
corrected graph, city and log_basket independent given nothing: p = 0.320
corrected graph, city and new independent given nothing: p = 0.383
corrected graph, city and office independent given nothing: p = 0.113
corrected graph, log_basket and new independent given nothing: p = 0.741
corrected graph, log_basket and platform independent given nothing: p = 0.727
corrected graph, log_basket and pre_orders independent given nothing: p = 0.820
corrected graph, log_basket and zone independent given nothing: p = 0.498
corrected graph, new and office independent given nothing: p = 0.074
corrected graph, new and platform independent given nothing: p = 0.864
corrected graph, new and zone independent given nothing: p = 0.140
corrected graph, office and platform independent given nothing: p = 0.237
corrected graph, office and pre_orders independent given nothing: p = 0.400
corrected graph, office and zone independent given nothing: p = 0.014
corrected graph, independences tested: 13
corrected graph, pairs not tested because both nodes are categorical (city, platform, zone): 2
corrected graph, Holm threshold for the smallest p-value (5% over the tests): 0.0038
corrected graph, rejections under Holm at 5%: 0
old graph, city and pre_orders independent given nothing: p = 0.003
old graph, log_basket and office independent given nothing: p < 0.001
old graph, new and pre_orders independent given nothing: p < 0.001
old graph, platform and pre_orders independent given nothing: p < 0.001
old graph, pre_orders and zone independent given nothing: p < 0.001
old graph, independences the corrected graph does not imply, tested: 5
old graph, rejections under Holm at 5%: 5
```

Each test regresses one variable on the other and reads a Wald test on the coefficient. This test is the book's choice; it is a check on the graph, not a proof of anything. Every printed test has nothing in its conditioning set. Pairs of two categorical variables are left out, and for the corrected graph there are 2.

The verdict uses Holm's step-down rule at 5% within each block of tests, a stricter form of [Bonferroni](https://rollingedition.com/concepts/experimentation/bonferroni) correction that keeps the [family-wise error rate](https://rollingedition.com/concepts/experimentation/family-wise-error-rate) at 5%. Its first step is Bonferroni's: the smallest p-value must fall below 0.05 divided by the number of tests. For the corrected graph, that threshold is 0.0038, for 13 tests.

The lowest p-value that the example prints, for office and zone, is p = 0.014, above that threshold. So under the rule the corrected graph has 0 rejections. The simulator draws office and zone independently, so this low p-value is chance, and it is the pair that opened this section.

The logs reject the earlier graph on all 5 of its extra independences. The earlier graph is a simpler one that someone could plausibly draw: it has no arrows from city, platform and zone to orders, no latent order rate, and an arrow from pre_orders to orders. Its implied independences that the corrected graph does not imply are tested the same way, and under the rule 5 of them are rejected.

The five p-values are, for log_basket and office, p < 0.001; for new and pre_orders, p < 0.001; and for platform and pre_orders, p < 0.001.

For pre_orders and zone, it is p < 0.001, and for city and pre_orders, p = 0.003. The first four are below 0.001. The fifth is the largest, and Holm's last step tests it against the full 5%, which it passes. The data reject the earlier graph, and the corrected graph survives the same rule.

The checks reach only the covariates' part of the graph. Every tested independence is between two pre-treatment covariates, and none involves pass, orders, fee or rating. So a non-rejection reads as "not contradicted," never as support for the arrows into orders that the adjustment rests on, and the test detects only dependence in the mean that is linear in a numeric regressor. A test that passes is not proof. [Chapter 6](#a-household-nobody-logged) takes up what an unlogged confounder would do.

## Why discovery is not here {#why-discovery-is-not-here}

**Causal discovery** is the use of algorithms to infer from data which variables cause which, with the result usually drawn as a graph of arrows between them. It rests on assumptions, often that no common cause is missing from the data, and it can leave some arrows' directions undecided. The alternative is to draw that graph from expert knowledge. This chapter did that, and drew its graph from knowledge of the app. The methods for discovery test independences in the data and search for graphs that fit them. A review of these methods by Glymour, Zhang and Spirtes (2019), in [*Frontiers in Genetics*](https://doi.org/10.3389/fgene.2019.00524), shows that the PC algorithm recovers the right graph in large samples under three conditions: the Causal Markov and faithfulness assumptions, independent and identically distributed samples, and no unmeasured confounders.

The pass graph breaks the third condition on purpose. Two of its latent nodes, the order rate and the basket, are common causes of observed variables; the signup week has one child. Discovery would have to infer those two hidden common causes from the observed variables alone. The faithfulness assumption cannot be checked from the logs either. The review names methods that tolerate latent common causes, such as FCI. The book names them and does not teach them. A graph that discovery returns still needs a person to justify it against what the app does, and this chapter's checks are the book's way of doing that. The graph in this chapter is therefore a stated model that the data can contradict, not a structure the data found.

## Decisions on the graph {#decisions-on-the-graph}

The chapter made five decisions, and each one shapes what later chapters estimate.

- **The adjustment set is all seven pre-treatment covariates,** `city`, `log_basket`, `new`, `office`, `platform`, `pre_orders` and `zone`. Chapter 1's three are not a set that blocks every backdoor path.
- **The rating and the fee stay out.** The rating is a collider, and the fee is a mediator, and both are descendants of the pass. Adding either one moves the estimate, as the two examples show.
- **Pre-period orders is in the adjustment for the unlogged order rate.** The pass choice reads the count itself, and that blocks the path through the rate. It belongs there for that reason, not because it causes later orders.
- **The graph is the book's model of how the app works, and the checks test part of it.** The checks cover the independences among pre-treatment covariates that the logs can test, and nothing about the arrows into orders.
- **The target is still the ATT for buyers,** as [chapter 1](#the-naive-difference) set it. The adjustment is chosen for that target. The [ATE](#the-naive-difference) is a different question, and it needs the users kept by overlap, which chapter 3 takes up.

**Working rule:** Before you pick covariates for a regression, draw the graph of the treatment, the outcome and the variables that touch them. List the treatment's parents and the common causes that the logs hold. Mark each variable that the treatment affects as a descendant, and keep it out. Then check the graph's independences against the data, and say which confounders the logs cannot see.
