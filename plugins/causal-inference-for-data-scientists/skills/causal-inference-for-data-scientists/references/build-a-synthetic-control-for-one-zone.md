---
title: "Causal Inference for Data Scientists"
chapter: "Build a synthetic control for one zone"
chapter_id: build-a-synthetic-control-for-one-zone
book: causal-inference-for-data-scientists
edition: 2027.01.1
verified: 2027-01-01
edition_code: A1BQ-CVHM
canonical: https://rollingedition.com/causal-inference-for-data-scientists/build-a-synthetic-control-for-one-zone
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Build a synthetic control for one zone,” chapter 10 of Causal Inference for Data Scientists, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/causal-inference-for-data-scientists/build-a-synthetic-control-for-one-zone. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Build a synthetic control for one zone

By the end of this chapter you can build a synthetic control for one zone: fit non-negative weights on untreated zones so that their weighted average tracks the treated zone before the treatment, check that fit before you read any gap, rank the treated zone among placebo zones, and apply the same outcome-only design to California's tobacco sales. In a separate panel of 48 zones over 52 weeks, not the rollout's, a pilot [dark store](#two-groups-and-two-periods) opened in one Harbour zone in week 40. [Chapter 8](#parallel-trends-cannot-be-tested) compared zones that waited with zones that got a store, and that comparison rests on parallel trends across a group of zones. One zone is not a group, so the comparison here has to be built from the other zones, weighted so that they track the pilot before the store opens.

## Why an average of donors fails {#why-an-average-of-donors-fails}

A synthetic control is a counterfactual built from untreated units over the same weeks, not a [forecast of the pilot's own future](https://rollingedition.com/time-series-forecasting/s/the-case-and-its-data). The pilot's counterfactual is what its orders would have been from week 40 with no store. The simplest guess is the average of the other zones, and that guess has a flaw that the chapter can state before running anything. An average of many zones has one level and one week-to-week movement, and nothing forces either to match the pilot's. An equal-weight average also gives every zone the same say, whether it resembles the pilot or not. The first example, in the next section, prints how far that average misses.

A **synthetic control** is a stand-in for one treated unit, such as a region with a new policy, built as a weighted average of untreated ones. Its weights are chosen to track the treated unit before the treatment, so that it can estimate what would have happened without it. Here the treated unit is the pilot zone, and the weights are non-negative and sum to one.

Those untreated units come from a list drawn up before any weight is fitted. A **donor pool** is the set of untreated units, such as regions without a new policy, that the synthetic control method can combine into a comparison for the treated one. Units that the treatment also touched have to be left out. Here the pool is the zones of North and Hill, and [a later section](#leaving-out-harbour) says why the other Harbour zones are not in it.

The weights are fitted on the **pre-period**, the weeks before the store, and the result is read from the gap. A **synthetic control gap** is the difference, in each period, between a treated unit's outcome and that of its synthetic control, a weighted mix of untreated units. If the two moved together before the treatment, the gap after it starts is the estimate of the effect. Here the **gap** is the pilot's orders less its synthetic control's orders. The estimand is the average treatment effect on the treated (ATT) for the pilot over weeks 40 to 51: the mean, over those weeks, of the orders the pilot placed less the orders it would have placed with no store. Here the [naive difference](#the-naive-difference) of chapter 1 has been replaced by a counterfactual built from other zones. The estimate is the mean of the gap over the same weeks, in orders per zone-week.

```text
gap[t] = pilot[t] - sum over donors j of w[j] * donor[j, t]
w[j] >= 0 for every donor, and the w[j] sum to 1
w is chosen to make the sum of the squared gaps over weeks 0 to 39 as small as it can be
```

The formula says that each week's gap is the pilot's orders less a weighted sum of the donors' orders. The weights are non-negative, they sum to one, and they are chosen on the weeks before the store.

The gap estimates the effect only if the weighted donors would have kept tracking the pilot after week 40 had the store not opened. No data can check that, because the pilot's orders without a store are never recorded after the opening. If the weights cannot track the pilot before the store, nothing suggests they will track it after. This is the design that [chapter 8's working rule for a rejected lead](#decisions-on-the-first-wave) points to, when a group's parallel trends fail and a design needs no parallel group.

## Weights by hand {#weights-by-hand}

The first example fits the weights by hand. It takes the North and Hill zones as the donor pool, 32 of them, fits their weights to weeks 0 to 39 only, and builds the synthetic control for every week from those same weights. The solver is sequential least squares programming (SLSQP), started from equal weights. The module's tests check its answer against a projected-gradient solver on the pilot's panel and on the Proposition 99 table.

Example `synthetic-by-hand` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The pilot zone against its synthetic control, fitted by hand: non-negative weights on the 32 North and Hill zones
that sum to one, fitted to weeks 0 to 39 only. It prints the top weights, the pre-period error as a share of the pilot's
level, and the post-period gap beside the simulator's expected effect. It also prints the equal-weight average of the
same donors, to show what the design avoids. The point the prose draws from it: the gap over weeks 40 to 51 is the
estimate, and it stands only if the pre-period fit is tight, which the printed share shows."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import panels as P, report, synth
from lib.figures import ACCENT, INK, MUTED, new_figure, save

s = synth.pilot_setup()
y, zone, pilot, donors, pre, post = (s[k] for k in ("y", "zone", "pilot", "donors", "pre", "post"))
w, rmspe = synth.fit_weights(y[donors][:, pre].T, y[pilot, pre])   # the weights see weeks 0 to 39 only
synthetic = y[donors].T @ w                                         # every week, from the same weights
level = float(y[pilot, pre].mean())
est = float((y[pilot] - synthetic)[post].mean())

w_eq = np.full(len(donors), 1 / len(donors))                        # the equal-weight average, for contrast
gap_eq = y[pilot] - y[donors].T @ w_eq


order = sorted(range(len(donors)), key=lambda j: (-w[j], zone[donors[j]]))   # weight, then name, for ties
report.show("donors (n)", report.count(len(donors)))
report.show("donors with weight above 0.001 (n)", report.count(int((w > 0.001).sum())))
for j in order[:5]:
    report.show(f"weight on {zone[donors[j]]}", report.fixed(w[j], 3))
report.show("pilot, mean orders per zone-week, weeks 0 to 39", report.fixed(level, 1))
report.show("pre-period RMSPE, orders per zone-week", report.fixed(rmspe, 1))
report.show("pre-period RMSPE, percent of the pilot's level", report.percent(rmspe / level))
report.show("estimate, gap over weeks 40 to 51, orders per zone-week", report.fixed(est, 1))
report.show("estimate, relative to the synthetic control", report.percent(est / float(synthetic[post].mean())))
report.show("equal-weight average of the donors, pre-period RMSPE, orders per zone-week",
            report.fixed(synth.rmspe(y[pilot], y[donors].T, w_eq, rows=pre), 1))
report.show("equal-weight average of the donors, estimate, gap over weeks 40 to 51, orders per zone-week",
            report.fixed(float(gap_eq[post].mean()), 1))
report.show("expected effect (simulator), ATT for the pilot, weeks 40 to 51, orders per zone-week",
            report.fixed(P.panel("dark-store-pilot")["truth"]["att_pilot_post"], 1))
report.show("expected effect (simulator), relative, weeks 40 to 51",
            report.percent(P.panel("dark-store-pilot")["truth"]["att_pilot_post_rel"]))

fig, ax = new_figure()   # the pilot against its synthetic control over all 52 weeks
ax.plot(s["week"], y[pilot], color=ACCENT, label="pilot zone")
ax.plot(s["week"], synthetic, color=INK, linestyle="--", label="synthetic control")
ax.axvline(P.PILOT_OPEN, color=MUTED, linewidth=0.8)
ax.set_xlabel("week")
ax.set_ylabel("orders per zone-week")
ax.legend(loc="lower left")
save(fig, "pilot-against-synthetic")
```

Output:

```text
donors (n): 32
donors with weight above 0.001 (n): 11
weight on z-north-02: 0.453
weight on z-hill-06: 0.224
weight on z-north-13: 0.082
weight on z-hill-09: 0.059
weight on z-north-04: 0.040
pilot, mean orders per zone-week, weeks 0 to 39: 7035.6
pre-period RMSPE, orders per zone-week: 81.4
pre-period RMSPE, percent of the pilot's level: 1.2%
estimate, gap over weeks 40 to 51, orders per zone-week: 496.9
estimate, relative to the synthetic control: 7.0%
equal-weight average of the donors, pre-period RMSPE, orders per zone-week: 1904.5
equal-weight average of the donors, estimate, gap over weeks 40 to 51, orders per zone-week: -1396.2
expected effect (simulator), ATT for the pilot, weeks 40 to 51, orders per zone-week: 539.7
expected effect (simulator), relative, weeks 40 to 51: 7.7%
figure: figures/pilot-against-synthetic.svg
```

Of the donors, 11 take weight above 0.001, and a few zones carry most of the weight, as the table shows.

| Zone | Weight |
| --- | --- |
| z-north-02 | 0.453 |
| z-hill-06 | 0.224 |
| z-north-13 | 0.082 |
| z-hill-09 | 0.059 |
| z-north-04 | 0.040 |

The fit is close: the pilot averages 7035.6 orders per zone-week over weeks 0 to 39, and its synthetic control misses by 81.4 orders per zone-week, or 1.2% of that level. That miss is the pre-period root mean squared prediction error (RMSPE), the typical size of the synthetic control's error over those weeks. The control is the weighted average of these zones.

An equal-weight average of the same donors does worse. Its pre-period error is 1904.5 orders per zone-week, and it puts the effect at -1396.2 orders per zone-week, the wrong sign, because the donors run above the pilot's level.

The estimate, the mean gap over weeks 40 to 51, is 496.9 orders per zone-week, 7.0% of the synthetic control's level.

The simulator's expected effect on the pilot over the same weeks is 539.7 orders per zone-week, or 7.7%. The estimate falls short of it because of this draw's noise: the same fit on the simulator's noise-free panel returns 539.7 orders per zone-week, the expected effect itself, so the shortfall is not the design's.

Here the truth is known, because the simulator gives the pilot a no-store path that the donors can track, so the assumption above holds by construction. The inference in this chapter comes from the [placebo test](#placebo-zones-and-rank), in its own section.

Figure 10.1 draws the pilot and its synthetic control over all 52 weeks. Before week 40 the pilot runs close to its synthetic control, and after it the pilot's line sits above.

*Figure 10.1. The pilot against its synthetic control.*

![Before the vertical line at week 40, the pilot's orders run close to the dashed synthetic control. After it, the pilot's line sits above the dashed line.](https://rollingedition.ai/books/causal-inference-for-data-scientists/2027.01.1/figures/pilot-against-synthetic.svg)

## Check the weights with pysyncon {#check-the-weights-with-pysyncon}

A second implementation checks [the fit by hand](#weights-by-hand) without sharing its code. The check uses pysyncon, version 1.7.1, and its `Synth` class, with the predictor weights fixed to ones through `custom_V`, so only the donor weights are fitted, as in the book. With `custom_V` set, `Synth` skips its outer search over predictor weights, so `optim_method`, which defaults to Nelder-Mead, is never used. The donor weights come from pysyncon's inner solver, SLSQP as in the book, run at SciPy's default tolerance with numerical gradients.

Example `pysyncon-agrees` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · pandas 3.1.2 · pysyncon 1.7.1 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""pysyncon's Synth, given the pilot's pre-period matrix, beside the book's hand-fitted weights. The predictor weights
are fixed to ones (`custom_V`), so the outer search over predictor weights never runs and `optim_method` is unused:
the donor weights come from pysyncon's inner SLSQP. The point the prose draws from it: the gap to the book's estimate
closes when that inner solver's tolerance is tightened, so the difference comes from where the solver stops."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np
import pandas as pd
from pysyncon import Synth

from lib import report, synth

s = synth.pilot_setup()
y, zone, pilot, donors, pre, post = (s[k] for k in ("y", "zone", "pilot", "donors", "pre", "post"))

# pysyncon's predictors are the pre-period weeks: one row per week, one column per donor, and the same series as Z
X0 = pd.DataFrame(y[donors][:, pre].T, index=pre, columns=[zone[j] for j in donors])
X1 = pd.Series(y[pilot, pre], index=pre, name="pilot")


def post_gap(W):
    """The pilot minus its synthetic control, averaged over weeks 40 to 51, in orders per zone-week."""
    return float((y[pilot, post] - (y[donors].T @ W)[post]).mean())


w_book, rmspe_book = synth.fit_weights(X0.to_numpy(), X1.to_numpy())
model = Synth()
model.fit(X0=X0, X1=X1, Z0=X0, Z1=X1, custom_V=np.ones(len(pre)))
w_py = np.asarray(model.W, dtype=float)

# The same inner solver, rerun on the rows as `fit` rescales them, with a tolerance tight enough to stop at the optimum.
X = pd.concat([X0, X1], axis=1)
Xs = X.divide(X.std(axis=1), axis=0)
W_tight = Synth.w_optimize(np.eye(len(pre)), Xs.drop(columns=X1.name).to_numpy(), Xs[X1.name].to_numpy(),
                           qp_options={"maxiter": 1000, "ftol": 1e-14})[0]

est_book, est_py, est_tight = post_gap(w_book), post_gap(w_py), post_gap(W_tight)
diff = est_py - est_book

report.show("book, SLSQP on the simplex, pre-period RMSPE, orders per zone-week", report.fixed(rmspe_book, 1))
report.show("pysyncon, inner SLSQP at default tolerance, pre-period RMSPE, orders per zone-week",
            report.fixed(synth.rmspe(y[pilot], y[donors].T, w_py, rows=pre), 1))
report.show("book, estimate, gap over weeks 40 to 51, orders per zone-week", report.fixed(est_book, 1))
report.show("pysyncon, inner SLSQP at default tolerance, estimate, gap over weeks 40 to 51, orders per zone-week",
            report.fixed(est_py, 1))
report.show("pysyncon, inner SLSQP with ftol 1e-14, estimate, gap over weeks 40 to 51, orders per zone-week",
            report.fixed(est_tight, 1))
report.show("estimate difference, pysyncon at default tolerance less book, orders per zone-week", report.fixed(diff, 2))
report.show("estimate difference, percent of the book's estimate", report.percent(diff / est_book))
report.show("largest weight difference, pysyncon at default tolerance against the book",
            report.fixed(np.abs(w_py - w_book).max(), 4))
report.show("predictor rows, largest standard deviation over smallest",
            report.fixed(float(X.std(axis=1).max() / X.std(axis=1).min()), 2))
# agreement: the estimates within 0.5 per cent, a bar set before the comparison
assert abs(diff / est_book) < 0.005, "the estimates differ by more than the stated tolerance"
assert abs(est_tight - est_book) < abs(diff), "tightening the inner solver should close the gap to the book"
```

Output:

```text
book, SLSQP on the simplex, pre-period RMSPE, orders per zone-week: 81.4
pysyncon, inner SLSQP at default tolerance, pre-period RMSPE, orders per zone-week: 81.4
book, estimate, gap over weeks 40 to 51, orders per zone-week: 496.9
pysyncon, inner SLSQP at default tolerance, estimate, gap over weeks 40 to 51, orders per zone-week: 496.5
pysyncon, inner SLSQP with ftol 1e-14, estimate, gap over weeks 40 to 51, orders per zone-week: 496.9
estimate difference, pysyncon at default tolerance less book, orders per zone-week: -0.37
estimate difference, percent of the book's estimate: -0.1%
largest weight difference, pysyncon at default tolerance against the book: 0.0097
predictor rows, largest standard deviation over smallest: 1.03
```

pysyncon gives the same pre-period RMSPE as the book, 81.4 orders per zone-week. Its estimate is 496.5 orders per zone-week, against the book's 496.9 orders per zone-week.

That is a difference of -0.37 orders per zone-week, or -0.1% of the book's estimate. The weights are not the same, though: the largest weight difference between pysyncon's solver at default tolerance and the book's is 0.0097. So agreement is judged on the pre-period error and the estimate, and the chapter does not claim the weights match.

The difference comes from where pysyncon's solver stops, not from the optimiser and not from the rescaling. pysyncon divides each predictor row by its standard deviation, but the largest is only 1.03 times the smallest, so the rescaled problem is almost the book's. Run with `ftol` set to 1e-14, pysyncon's own inner solver gives 496.9 orders per zone-week, the book's estimate to the printed digit. The loss is flat near its minimum, so weights that differ by up to 0.0097 fit almost equally well, and a solver that stops early moves the estimate in its last digits.

**Working rule:** When two implementations disagree in the third significant digit, first tighten each solver's tolerance and refit, to check that each solved its own problem. Only if the difference survives, compare what each does to the inputs, including every rescaling it applies by default.

## The pre-period fit {#the-pre-period-fit}

A poor fit means the synthetic control cannot track the pilot in the weeks where its weights were chosen. Its size is the pre-period RMSPE, the root mean squared prediction error over weeks 0 to 39. The pilot's is 81.4 orders per zone-week, and the gap that it has to be read against is 496.9. That comparison is what makes the gap readable. If the pre-period error were as large as the gap, the gap could be the weights failing to match the pilot, and nothing after week 40 could tell that apart from the store.

The fit says nothing about the post-period, because the weights never saw weeks 40 to 51. A tight pre-period fit shows that the donors can track the pilot, and it does not show that they keep tracking it. The pysyncon check and the California section print the same measure, so one yardstick applies to each fit.

**Working rule:** Report the pre-period RMSPE beside every gap, in the same units, and as a share of the level where the level is printed. Read the gap only when the error is small against it. When the error is not small, the gap is not an estimate, and a placebo rank will not rescue it.

## Placebo zones and rank {#placebo-zones-and-rank}

One gap has no spread a reader can see, so the comparison has to come from somewhere else. A **placebo test** is a check that repeats a causal analysis where no effect should exist, such as on places or dates that had no treatment. If it finds effects as large as the real one, the real result may come from chance or from the method, not the treatment. Here it treats each donor in turn as if it had opened in week 40, builds that donor's synthetic control from the other units, and divides the donor's post-period RMSPE by its pre-period RMSPE. That ratio says how far the series moved away from its own pre-period fit. The pilot's ratio is then ranked among the placebo ratios, largest first. A placebo donor's control leaves out the pilot, because the pilot is treated from week 40 and would otherwise sit inside it.

Example `placebo-ranks` (Python 3.13.16 · numpy 2.5.5 · pandas 3.1.2 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""Where the pilot zone ranks among placebo zones. Each of the 32 North and Hill zones is treated in turn as if it had
opened, with a synthetic control from the other 31; the pilot gets one from all 32. Each unit's post/pre RMSPE ratio
is then ranked. The point the prose draws from it: the pilot ranks first of 33, and the smallest permutation p this
design can give is 1 over 33."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

from lib import report, synth

s = synth.pilot_setup()
y, zone, pilot, donors, pre, post = (s[k] for k in ("y", "zone", "pilot", "donors", "pre", "post"))

# A placebo donor's control leaves out the pilot: the pilot is treated after week 40 and would sit inside it.
ratios = synth.placebo_ratios(y, pool=donors, pre=pre, post=post)
w, _ = synth.fit_weights(y[donors][:, pre].T, y[pilot, pre])
pilot_ratio = synth.rmspe(y[pilot], y[donors].T, w, rows=post) / synth.rmspe(y[pilot], y[donors].T, w, rows=pre)

n_units = len(ratios) + 1
rank = 1 + sum(r > pilot_ratio for r in ratios.values())     # 1 is the largest ratio
top = max(ratios, key=lambda i: (ratios[i], zone[i]))       # the largest placebo, ties by name
gap = float((y[pilot, post] - y[donors].T[post] @ w).mean())

report.show("units ranked (pilot and placebo donors, n)", report.count(n_units))
report.show("pilot post/pre RMSPE ratio", report.fixed(pilot_ratio, 2))
report.show(f"largest placebo ratio, {zone[top]}", report.fixed(ratios[top], 2))
report.show(f"pilot rank among {n_units} units (1 is largest)", report.count(rank))
report.show("smallest permutation p this design can give, 1 over the units", report.fixed(1 / n_units, 3))
report.show("estimate, gap over weeks 40 to 51, orders per zone-week", report.fixed(gap, 1))
```

Output:

```text
units ranked (pilot and placebo donors, n): 33
pilot post/pre RMSPE ratio: 6.33
largest placebo ratio, z-hill-05: 2.16
pilot rank among 33 units (1 is largest): 1
smallest permutation p this design can give, 1 over the units: 0.030
estimate, gap over weeks 40 to 51, orders per zone-week: 496.9
```

The pilot's post/pre ratio is 6.33, and its rank among the 33 units is 1, where 1 is the largest.

The largest placebo ratio is 2.16, for z-hill-05. The smallest permutation p this design can give is 0.030, one over the number of units, so the pilot sits at the best place the test allows.

A first place among 33 units says that, under this design, no placebo zone moved away from its own pre-period fit as far as the pilot did. It does not say the effect is 496.9 orders per zone-week with a band around it, and this chapter's estimate has none. The rank compares ratios, not effects. With that many units the test cannot report a p-value below 0.030, so it cannot be more precise than that. And a permutation test is only as good as its assumption that any zone could have been the treated one. The pilot was chosen, and the placebo zones were not chosen to resemble it, so the rank describes this design rather than a random assignment. [Chapter 6](#refuters-and-what-they-miss) showed that a placebo can pass while the answer is wrong, and the rank here has the same limit.

## Leaving out Harbour {#leaving-out-harbour}

The pilot is in Harbour, so the donor pool leaves out the other Harbour zones and draws its donors, 32 of them, from North and Hill. The reason is spillover: the other Harbour zones share the city's couriers with the pilot, so a store in the pilot zone could move their orders too. Then their paths no longer show what the pilot would have done without its store, and the weights would be fitted to a series that the store had touched. The companion book, *Experimentation and A/B Testing*, sets out how one user's treatment can reach another through shared couriers in its [section on users who share couriers](https://rollingedition.com/experimentation-and-ab-testing/s/users-who-share-couriers).

This is the no-interference assumption from [chapter 2](#the-assumptions-behind-an-estimate), applied to a donor pool. The exclusion is decided before any weight is fitted, and no fit can detect it. The simulator plants the spillover: from week 40, every other Harbour zone's orders rise by 3.0%. So here the exclusion is known to be needed, where real data would give only a reason to suspect it. The example below lets those zones in as donors, to show what they do.

Example `harbour-as-donors` (Python 3.13.16 · numpy 2.5.5 · pandas 3.1.2 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""What the pilot's synthetic control does when the other Harbour zones are let in as donors. The book's fit uses the 32
North and Hill zones; this one uses every zone except the pilot, 47 of them, 15 of which are Harbour and share the
city's couriers with the pilot. Both fit weeks 0 to 39. The point the prose draws from it: the Harbour zones take a
large share of the weight, the pre-period fit improves, and the estimate moves away from the expected effect, because
the simulator gives them a spillover that the donors then copy."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import panels as P
from lib import report, synth, world

s = synth.pilot_setup()
y, pilot, donors, pre, post = (s[k] for k in ("y", "pilot", "donors", "pre", "post"))
city = world.zones().city
allz = np.array([i for i in range(len(y)) if i != pilot])          # every zone but the pilot
harbour = allz[city[allz] == 1]                                    # the other Harbour zones among them

w_book, rmspe_book = synth.fit_weights(y[donors][:, pre].T, y[pilot, pre])
w_all, rmspe_all = synth.fit_weights(y[allz][:, pre].T, y[pilot, pre])
est_book = float((y[pilot, post] - (y[donors].T @ w_book)[post]).mean())
est_all = float((y[pilot, post] - (y[allz].T @ w_all)[post]).mean())

panel = P.panel("dark-store-pilot")
spill = float(panel["tau"][harbour][:, post].mean())               # the simulator's relative spillover, a truth
report.show("donors with the other Harbour zones (n)", report.count(len(allz)))
report.show("other Harbour zones among them (n)", report.count(len(harbour)))
report.show("weight on the other Harbour zones, total", report.fixed(float(w_all[city[allz] == 1].sum()), 3))
report.show("pre-period RMSPE with Harbour donors, orders per zone-week", report.fixed(rmspe_all, 1))
report.show("pre-period RMSPE without them, orders per zone-week", report.fixed(rmspe_book, 1))
report.show("estimate with Harbour donors, gap over weeks 40 to 51, orders per zone-week", report.fixed(est_all, 1))
report.show("estimate without them, gap over weeks 40 to 51, orders per zone-week", report.fixed(est_book, 1))
report.show("planted spillover on the other Harbour zones from week 40", report.percent(spill))
report.show("expected effect (simulator), ATT for the pilot, weeks 40 to 51, orders per zone-week",
            report.fixed(panel["truth"]["att_pilot_post"], 1))

# The same fit on the simulator's noise-free panel: how much of the miss is this draw's noise, not the design's.
mu = panel["mu1"]
w_mu, _ = synth.fit_weights(mu[donors][:, pre].T, mu[pilot, pre])
report.show("estimate on the simulator's noise-free panel, orders per zone-week",
            report.fixed(float((mu[pilot, post] - (mu[donors].T @ w_mu)[post]).mean()), 1))
```

Output:

```text
donors with the other Harbour zones (n): 47
other Harbour zones among them (n): 15
weight on the other Harbour zones, total: 0.536
pre-period RMSPE with Harbour donors, orders per zone-week: 74.1
pre-period RMSPE without them, orders per zone-week: 81.4
estimate with Harbour donors, gap over weeks 40 to 51, orders per zone-week: 400.6
estimate without them, gap over weeks 40 to 51, orders per zone-week: 496.9
planted spillover on the other Harbour zones from week 40: 3.0%
expected effect (simulator), ATT for the pilot, weeks 40 to 51, orders per zone-week: 539.7
estimate on the simulator's noise-free panel, orders per zone-week: 539.7
```

Let the Harbour zones in and the fit gets better while the estimate gets worse. The 15 other Harbour zones take 0.536 of the total weight, and the pre-period RMSPE falls from 81.4 to 74.1 orders per zone-week.

The estimate drops from 496.9 to 400.6 orders per zone-week, away from the expected effect of 539.7.

The cost is that any shock that hits only Harbour is absent from the donors. The chapter accepts that cost, because a donor that spills over would bias the gap directly.

## A synthetic California {#a-synthetic-california}

The same design runs on a dataset where nobody ran a store. The Centers for Disease Control and Prevention's (CDC) *Tax Burden on Tobacco* table records cigarette sales in packs per capita for each state and the District of Columbia, from 1970 to 2019. The book's copy is a derived table from the CDC's dataset 7nwe-3aj9, released under the Open Data Commons Attribution License 1.0, and the attribution is the CDC's Office on Smoking and Health for "The Tax Burden on Tobacco, 1970-2019". The question comes from Abadie, Diamond and Hainmueller (2010), who estimated the effect of California's tobacco control programme with this method ([doi:10.1198/jasa.2009.ap08746](https://doi.org/10.1198/jasa.2009.ap08746)).

The donor rule comes before any weight. Abadie, Diamond and Hainmueller drop from the donor pool the states that adopted another large-scale tobacco control programme in 1989 to 2000, and the states that raised cigarette taxes by 50 cents or more over 1989 to 2000. They also drop the District of Columbia. The excluded units are Massachusetts, Arizona, Oregon and Florida for the programmes; Alaska, Hawaii, Maryland, Michigan, New Jersey, New York and Washington for the taxes; and the District of Columbia. The pool that remains has 38 states, and the example uses that pool.

The design is outcome-only. Its weights use pre-period cigarette sales alone, 1970 to 1988, with no covariates. Abadie, Diamond and Hainmueller also match on retail price, income, the share of the population aged 15 to 24, beer consumption and lagged sales. This example drops those predictors, so its weights are not theirs, and its estimate is not theirs either. The book reports its own design.

Example `proposition-99` (Python 3.13.16 · numpy 2.5.5 · pandas 3.1.2 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""California's per-capita cigarette sales against a synthetic California, from the CDC table. The donor pool is the 38
states that Abadie, Diamond and Hainmueller (2010) keep (their exclusions are in lib/synth.py). The design is
outcome-only, with no covariates, so the weights are not theirs. Weights are fitted to 1970 to 1988; the gap after 1988
is the effect. California's post/pre fit ratio is ranked against the placebo states for two windows, 1989 to 2000 (the
window the donor screen covers) and 1989 to 2019, as in Abadie, Diamond and Hainmueller (2010), where each placebo
state's control is built from the other 37 donors and California."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import report, synth

s = synth.cdc_setup()
M, names, years = s["M"], s["names"], s["years"]     # 38 donors, then California in the last row
Y0, ca, donors = M[:-1], M[-1], names[:-1]
pre = np.flatnonzero((years >= 1970) & (years <= 1988))
post = np.flatnonzero(years >= 1989)
early = np.flatnonzero((years >= 1989) & (years <= 2000))
late = np.flatnonzero((years >= 2001) & (years <= 2019))

w, rmspe = synth.fit_weights(Y0[:, pre].T, ca[pre])
syn = Y0.T @ w
gap = ca - syn
n_units = len(M)

report.show("design", "outcome-only, no covariates, so the weights are not Abadie et al.'s")
report.show("donors (n)", report.count(len(donors)))
report.show("excluded units, programmes or tax rises in 1989 to 2000", ", ".join(s["excluded"]))
report.show("donors with weight above 0.001 (n)", report.count(int((w > 0.001).sum())))
report.show("pre-period RMSPE, packs per capita", report.fixed(rmspe, 2))
report.show("gap, 1989 to 2000, mean, packs per capita", report.fixed(float(gap[early].mean()), 2))
report.show("gap, 2001 to 2019, mean, packs per capita", report.fixed(float(gap[late].mean()), 2))
report.show("mean gap as a percent of the mean synthetic control, 1989 to 2000",
            report.percent(float(gap[early].mean() / syn[early].mean())))
report.show("mean gap as a percent of the mean synthetic control, 2001 to 2019",
            report.percent(float(gap[late].mean() / syn[late].mean())))

# Placebo in space: each state, California included, gets a control from the other states in the pool. California is the
# last row of M; its ratio is removed from the placebo ratios and ranked among all units, 1 being the largest.
for label, rows in (("1989 to 2000", early), ("1989 to 2019", post)):
    placebo = synth.placebo_ratios(M, pool=np.arange(n_units), pre=pre, post=rows)
    ca_ratio = placebo.pop(n_units - 1)
    rank = 1 + sum(r > ca_ratio for r in placebo.values())
    top = max(placebo, key=lambda i: (placebo[i], names[i]))
    report.show(f"California post/pre RMSPE ratio, {label}", report.fixed(ca_ratio, 2))
    report.show(f"largest placebo ratio, {label}, {names[top]}", report.fixed(placebo[top], 2))
    report.show(f"California rank among {n_units} units, {label} (1 is largest)", report.count(rank))
    report.show(f"permutation p, {label}", report.p_value(rank / n_units))

report.show("placebo donors (n)", report.count(n_units - 1))
report.show(f"smallest permutation p this design can give, 1 over {n_units}", report.fixed(1 / n_units, 3))
```

Output:

```text
design: outcome-only, no covariates, so the weights are not Abadie et al.'s
donors (n): 38
excluded units, programmes or tax rises in 1989 to 2000: Massachusetts, Arizona, Oregon, Florida, Alaska, Hawaii, Maryland, Michigan, New Jersey, New York, Washington, District of Columbia
donors with weight above 0.001 (n): 6
pre-period RMSPE, packs per capita: 1.66
gap, 1989 to 2000, mean, packs per capita: -19.46
gap, 2001 to 2019, mean, packs per capita: -16.68
mean gap as a percent of the mean synthetic control, 1989 to 2000: -24.4%
mean gap as a percent of the mean synthetic control, 2001 to 2019: -37.9%
California post/pre RMSPE ratio, 1989 to 2000: 12.36
largest placebo ratio, 1989 to 2000, Missouri: 26.12
California rank among 39 units, 1989 to 2000 (1 is largest): 3
permutation p, 1989 to 2000: p = 0.077
California post/pre RMSPE ratio, 1989 to 2019: 11.39
largest placebo ratio, 1989 to 2019, Missouri: 48.81
California rank among 39 units, 1989 to 2019 (1 is largest): 7
permutation p, 1989 to 2019: p = 0.179
placebo donors (n): 38
smallest permutation p this design can give, 1 over 39: 0.026
```

The pre-period RMSPE is 1.66 packs per capita, from 38 donors. Against that error, the gap is large: it averages -19.46 packs per capita over 1989 to 2000 and -16.68 over 2001 to 2019, as the table shows, with each range also as a percent of the mean synthetic control.

| Years | Mean gap, packs per capita | Mean gap, % of synthetic control |
| --- | --- | --- |
| 1989 to 2000 | -19.46 | -24.4% |
| 2001 to 2019 | -16.68 | -37.9% |

The estimand is the same as for the pilot: the ATT for California, the mean over each range of the sales California would have had without the programme less the sales it did have. The gap estimates it only under the assumption that [the pilot section](#why-an-average-of-donors-fails) already named, and the data cannot check that assumption. The donor screen covers 1989 to 2000 only, so the 2001 to 2019 gap, and any test over the long window, rest on donors that were not screened for later programmes or tax rises. No true effect exists for these data, so none is printed.

The placebo test is less kind to this design, and it runs as the paper runs it: each placebo state's control is built from the other donors and California. The 1989 to 2000 window leads, because the donor screen covers those years, and that choice comes from the screen, not from the result.

Over 1989 to 2000 California ranks 3 among the units (1 is largest), with p = 0.077, and over the longer 1989 to 2019 window it ranks 7, with p = 0.179.

Its post/pre ratio is 12.36 over the first window and 11.39 over the second, and the largest placebo ratio, for Missouri, is 48.81 over the longer window. Both windows were computed.

The smallest p this design can give is 0.026, one over the number of units. Over the longer window the placebo ranking does not single California out: Missouri's ratio is the largest, and several placebo states sit above California's. The weights and the pre-period RMSPE are the same in both windows, so the fall in rank from the short window to the long one comes from the post-period. Over the longer span, more placebo states drift from their own synthetic controls than over the shorter one. Nothing here shows California fitting better than most placebos, because no example prints placebo fits. The gap is large, but the inference attached to it is weak. Its p-value is the design's own, not the published study's, and it should not be quoted as one.

## Synthetic DiD, named {#synthetic-did-named}

Synthetic difference in differences, from Arkhangelsky, Athey, Hirshberg, Imbens and Wager (2021), re-weights donor units and pre-period weeks, then fits difference in differences with unit and time effects on the weighted data. That combines the synthetic control's weights with the unit fixed effects of [difference in differences](#two-groups-and-two-periods), and its unit weights allow an intercept, so they are not the synthetic control's weights. The authors say it is invariant to additive unit-level shifts, as difference in differences is, and that it allows for valid large-panel inference. They also say it is meant to weaken the reliance on parallel-trend assumptions by matching pre-exposure trends, as the synthetic control does ([Arkhangelsky et al., 2021](https://doi.org/10.1257/aer.20190159), *American Economic Review* 111(12): 4088–4118). The text read for this section was the arXiv working copy, 1812.09970. This book does not fit the estimator, and no example runs it.

## Decisions on the synthetic control {#decisions-on-the-synthetic-control}

- Write the donor rule before any weight is fitted. The pilot's pool leaves out the other Harbour zones for spillover. Proposition 99's pool is the states that Abadie, Diamond and Hainmueller keep, after their exclusions.
- Fit the weights on the pre-period only, non-negative and summing to one. Use SLSQP from equal weights, as the book does, and say which solver gave which weights. Before reading a difference between two implementations, tighten each solver's tolerance; compare their setups only if the difference survives.
- Report the pre-period RMSPE beside every gap, and read the gap only when the error is small against it.
- Rank the treated unit among placebo units, and state that a first place sets the smallest p the design can give, one over the number of units. Never read a rank as the size of the effect.
- For Proposition 99, say that the weights and the estimate are the book's own outcome-only design, not those of the published study, and do not quote the published study's inference for it. State the donor screen's period, and read any gap after it as resting on unscreened donors.
- For the California placebo test, lead with 1989 to 2000, the window the donor screen covers, and give 1989 to 2019 beside it with its own rank and p. That order comes from the screen, not from the result.
