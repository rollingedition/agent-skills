---
title: "Causal Inference for Data Scientists"
chapter: "Estimate a rollout that came in waves"
chapter_id: estimate-a-rollout-that-came-in-waves
book: causal-inference-for-data-scientists
edition: 2027.01.1
verified: 2027-01-01
edition_code: A1BQ-CVHM
canonical: https://rollingedition.com/causal-inference-for-data-scientists/estimate-a-rollout-that-came-in-waves
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Estimate a rollout that came in waves,” chapter 9 of Causal Inference for Data Scientists, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/causal-inference-for-data-scientists/estimate-a-rollout-that-came-in-waves. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Estimate a rollout that came in waves

By the end of this chapter you can estimate a rollout whose zones opened in three waves, with estimators that compare each wave only with zones that were still closed or never opened, and you can say what two-way fixed effects puts into its one number. Wave 1's [dark stores](#two-groups-and-two-periods) opened in week 52, wave 2 in week 60 and wave 3 in week 68, twelve zones each, and twelve zones never opened. [Chapter 8](#two-groups-and-two-periods) compared wave 1 with the never-opened zones and left the later waves out. A regression with zone effects, week effects and one treated indicator takes in all three waves at once. On the clean rollout its pooled coefficient is 275.40 orders per zone-week. The average treatment effect on the treated (ATT) over treated zone-weeks is 355.57, and the coefficient's relative distance from it is -22.5%. The coefficient is not an ATT, and the rest of this chapter says what it is and what would estimate the ATT.

## Staggered adoption and two-way fixed effects {#staggered-adoption-and-two-way-fixed-effects}

**Staggered adoption** is a rollout in which groups get the same change at different times. Groups that don't have it yet can serve as the comparison for those that do. Here the change is the store, and the zones open in different weeks.

A **cohort** is a group of units, such as people, shops or regions, that start something in the same period. In a rollout done in stages, it's the group that first gets the treatment at the same time. Here a cohort is the set of zones that open in the same week. There are three cohorts of twelve zones, and the never-opened zones are the group that never gets a store.

**Two-way fixed effects (TWFE)** is a regression for repeated measurements of the same units that gives each unit and each period its own constant, plus a term for being treated. It can mislead when units start treatment at different times and effects vary. It is the regression behind this chapter's pooled coefficient: orders on zone effects, week effects and an indicator that is 1 for a zone-week from its opening week on. With one cohort that is the [2 by 2](#two-groups-and-two-periods) of chapter 8. With three, the one indicator has to stand for three openings at once.

The estimand this chapter works toward is the ATT over treated zone-weeks: the mean, over every treated zone-week, of the orders that the zone placed less the orders that it would have placed without the store. Its assumptions are chapter 8's, applied to each cohort. Parallel trends, as [chapter 8 sets it out](#parallel-trends-cannot-be-tested), says that without its store, each cohort's orders would have moved like the comparison zones'. No anticipation says no zone moved before its own opening. The no-interference assumption from [chapter 2](#the-assumptions-behind-an-estimate) carries over. No data can check parallel trends for a cohort after it opens, because the cohort's orders without the store are never recorded. The clean rollout holds parallel trends for every cohort by construction, and each truth in this chapter is the simulator's expected value. Nothing in the logs confirms that construction.

Two-way fixed effects goes wrong when effects grow. [de Chaisemartin and D'Haultfœuille (2020)](https://doi.org/10.1257/aer.20181169) show that the TWFE coefficient is a weighted sum of several difference in differences, and that some of its weights can be negative. They note that the negative weights matter when effects differ across groups or periods, and here the effects do differ. The truths the examples print rise with event time, from 43.74 at the opening week to 303.81 at a lag of seven weeks, so a comparison that uses an already-opened zone as its control subtracts the growth in that zone's effect. In this design none of the weights is negative, as [the comparisons inside TWFE](#the-comparisons-inside-twfe) shows.

Example `twfe-against-truth` (Python 3.13.16 · numpy 2.5.5 · pandas 3.1.2 · pyfixest 0.70.1 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""Two-way fixed effects on the clean rollout, against the simulator's truth. One pooled coefficient over every zone-week,
from pyfixest and from the book's own double demeaning: the two agree, and both sit well below the effect on treated
zone-weeks. The point the prose draws from it rests on the relative line at the end."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np
import pandas as pd
import pyfixest as pf

from lib import panels as P, report, staggered as S

panel = P.panel("dark-store-rollout")
y = panel["y"]                                         # zones by weeks: observed orders
D = S.treated_matrix(panel["open_week"], y.shape[1])   # 1 on treated zone-weeks, every wave from its opening week
truth = panel["truth"]["att_overall"]                  # the simulator's ATT over treated zone-weeks, expected orders

by_hand = S.twfe_by_hand(y, D)                         # double demeaning; standard error clustered by zone
zone, week = np.indices(y.shape)                       # zone and week labels for every zone-week
frame = pd.DataFrame({"orders": y.ravel(), "treated": D.ravel(),
                      "zone": zone.ravel(), "week": week.ravel()})
# one pooled coefficient on `treated`, zone and week fixed effects, errors clustered by zone (CRV1)
fit = pf.feols("orders ~ treated | zone + week", data=frame, vcov={"CRV1": "zone"})
pyfixest_coef, pyfixest_se = float(fit.coef()["treated"]), float(fit.se()["treated"])
assert abs(pyfixest_coef - by_hand["coef"]) < 1e-6     # the two routes give the same coefficient

report.show("zones (n)", report.count(y.shape[0]))
report.show("zone-weeks (n)", report.count(y.size))
report.show("treated zone-weeks (n)", report.count(D.sum()))
report.show("clusters for the standard errors (zones, n)", report.count(y.shape[0]))
report.show("TWFE pooled coefficient, pyfixest (orders per zone-week)", report.fixed(pyfixest_coef, 2))
report.show("TWFE pooled coefficient, by hand (orders per zone-week)", report.fixed(by_hand["coef"], 2))
report.show("standard error, pyfixest, by zone (orders per zone-week)", report.fixed(pyfixest_se, 2))
report.show("standard error, by hand, by zone (orders per zone-week)", report.fixed(by_hand["se"], 2))
report.show("true effect (simulator), ATT over treated zone-weeks (orders per zone-week)", report.fixed(truth, 2))
report.show("TWFE pooled coefficient minus the true effect, relative", report.percent(pyfixest_coef / truth - 1))
```

Output:

```text
zones (n): 48
zone-weeks (n): 3,744
treated zone-weeks (n): 648
clusters for the standard errors (zones, n): 48
TWFE pooled coefficient, pyfixest (orders per zone-week): 275.40
TWFE pooled coefficient, by hand (orders per zone-week): 275.40
standard error, pyfixest, by zone (orders per zone-week): 23.25
standard error, by hand, by zone (orders per zone-week): 23.01
true effect (simulator), ATT over treated zone-weeks (orders per zone-week): 355.57
TWFE pooled coefficient minus the true effect, relative: -22.5%
```

The pyfixest coefficient and the book's own double demeaning print the same value, so the library and the by-hand version agree at the printed precision. The standard error by zone is 23.25 from pyfixest and 23.01 by hand. The two differ in the small-sample factor, which each counts differently, as in [chapter 8](#standard-errors-by-zone). The clusters are the 48 zones, twice the 24 of chapter 8's 2 by 2, so the clustered error rests on more zones and is less rough than there.

## The comparisons inside TWFE {#the-comparisons-inside-twfe}

The pooled coefficient is a weighted sum of 2 by 2 comparisons, and the example splits it into nine. Three compare a cohort with the never-opened zones, as chapter 8 did. Three compare an earlier cohort with a later cohort that has not yet opened. Three compare a later cohort with an earlier cohort that is already open, so the already-treated zones serve as the control.

Those last three have a name. A **forbidden comparison**, in difference in differences with groups treated at different times, is one that uses an already treated group as the control. If the effect on that group is still growing, the growth is subtracted as if it were the normal trend, which biases the estimate. Here each is a 2 by 2 whose control group is already treated in both windows. Baker and colleagues' practitioner's guide ([the 2026 review in the *Journal of Economic Literature*](https://doi.org/10.1257/jel.20251650); this chapter read its 2025 working copy, [arXiv 2503.13323](https://arxiv.org/abs/2503.13323)), describe complex difference in differences designs as aggregations of 2 by 2 comparisons between units whose treatment changes and units whose treatment does not. Under that reading, an already-treated zone is a unit whose treatment does not change over those two periods, so it counts among the units whose treatment does not change.

Example `twfe-decomposed` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The TWFE estimate on the clean rollout, split into the 2 by 2 comparisons it is made of. Each comparison has a weight,
found by solving for the weights that rebuild TWFE from the comparisons; the weights sum to one, and here, where the effect
grows, each comparison that uses an already-treated zone as its control gets a negative estimate. The point the prose draws from it: the
already-treated comparisons carry a small share of the weight, and their estimates are negative."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import panels as P, report, staggered as S
from lib.figures import ACCENT, INK, MUTED, new_figure, save

panel = P.panel("dark-store-rollout")
y, open_week = panel["y"], panel["open_week"]
truth = panel["truth"]["att_overall"]               # the true ATT over treated zone-weeks, for the figure's line

rows, gap = S.twfe_decomposition(y, open_week)      # weights and 2 by 2 estimates, from the outcomes only
assert gap < 1e-9                                   # the weighted comparisons rebuild the TWFE weights exactly
total = sum(r["weight"] * r["estimate"] for r in rows)
assert abs(sum(r["weight"] for r in rows) - 1.0) < 1e-9
assert abs(total - S.twfe_by_hand(y, S.treated_matrix(open_week, y.shape[1]))["coef"]) < 1e-6


def opens(g):
    return f"zones opening week {g}"

order = {"treated against never": 0, "earlier against later": 1, "later against already treated": 2}
rows.sort(key=lambda r: (order[r["kind"]], int(open_week[r["treated"][0]]), int(open_week[r["control"][0]])))
for i, r in enumerate(rows, start=1):
    t_g, c_g = int(open_week[r["treated"][0]]), int(open_week[r["control"][0]])
    control = "never opened" if c_g < 0 else opens(c_g)
    label = f"{i}. {r['kind']}, {opens(t_g)}, control {control}"
    report.show(f"{label}, share of TWFE weight", report.percent(r["weight"]))
    report.show(f"{label}, estimate (orders per zone-week)", report.fixed(r["estimate"], 2))

already = sum(r["weight"] for r in rows if r["kind"] == "later against already treated")
report.show("sum of the weights", report.fixed(sum(r["weight"] for r in rows), 3))
report.show("share of TWFE weight on already-treated controls", report.percent(already))
report.show("true effect (simulator), ATT over treated zone-weeks (orders per zone-week)", report.fixed(truth, 2))

fig, ax = new_figure(height=3.4)
for r in rows:
    bad = r["kind"] == "later against already treated"
    ax.scatter(100 * r["weight"], r["estimate"], s=38, color=ACCENT if bad else MUTED, zorder=3)
ax.axhline(truth, color=INK, linestyle="--", label="true effect (simulator)")
ax.axhline(0, color=INK, linewidth=0.6)
ax.set_xlabel("share of the TWFE weight (%)")
ax.set_ylabel("estimate, orders per zone-week")
ax.scatter([], [], color=ACCENT, label="control already treated")
ax.scatter([], [], color=MUTED, label="other comparisons")
ax.legend(loc="center right", fontsize=9)
save(fig, "twfe-comparisons")
```

Output:

```text
1. treated against never, zones opening week 52, control never opened, share of TWFE weight: 25.9%
1. treated against never, zones opening week 52, control never opened, estimate (orders per zone-week): 401.40
2. treated against never, zones opening week 60, control never opened, share of TWFE weight: 20.7%
2. treated against never, zones opening week 60, control never opened, estimate (orders per zone-week): 340.01
3. treated against never, zones opening week 68, control never opened, share of TWFE weight: 13.0%
3. treated against never, zones opening week 68, control never opened, estimate (orders per zone-week): 199.85
4. earlier against later, zones opening week 52, control zones opening week 60, share of TWFE weight: 8.0%
4. earlier against later, zones opening week 52, control zones opening week 60, estimate (orders per zone-week): 155.27
5. earlier against later, zones opening week 52, control zones opening week 68, share of TWFE weight: 15.9%
5. earlier against later, zones opening week 52, control zones opening week 68, estimate (orders per zone-week): 301.85
6. earlier against later, zones opening week 60, control zones opening week 68, share of TWFE weight: 9.2%
6. earlier against later, zones opening week 60, control zones opening week 68, estimate (orders per zone-week): 201.52
7. later against already treated, zones opening week 60, control zones opening week 52, share of TWFE weight: 2.8%
7. later against already treated, zones opening week 60, control zones opening week 52, estimate (orders per zone-week): -8.97
8. later against already treated, zones opening week 68, control zones opening week 52, share of TWFE weight: 3.1%
8. later against already treated, zones opening week 68, control zones opening week 52, estimate (orders per zone-week): -84.02
9. later against already treated, zones opening week 68, control zones opening week 60, share of TWFE weight: 1.5%
9. later against already treated, zones opening week 68, control zones opening week 60, estimate (orders per zone-week): -60.23
sum of the weights: 1.000
share of TWFE weight on already-treated controls: 7.4%
true effect (simulator), ATT over treated zone-weeks (orders per zone-week): 355.57
figure: figures/twfe-comparisons.svg
```

The weights come from the data. The code solves for the weights that rebuild the pooled coefficient from the nine estimates. The nine comparisons fix the weights uniquely, and the rebuild is exact, which the code asserts. The first comparison, a cohort of wave 1 against the never-opened zones, carries 25.9% of the weight. The nine estimates run from -84.02 to 401.40, and the pooled coefficient averages them. Each one estimates a different comparison, and the spread is the point of the figure. The pooled coefficient's estimand is a weighted average of the zone-week effects, with weights set by when each cohort opened. It is not the ATT over treated zone-weeks.

The three forbidden comparisons carry 7.4% of the weight together, and all three estimates are negative. [de Chaisemartin and D'Haultfœuille (2020)](https://doi.org/10.1257/aer.20181169) give the mechanism. A control that is already treated carries its own effect in both windows, so the comparison subtracts how much that effect grew between them. If effects were constant, it would subtract nothing. In this design all nine weights are positive. The trouble in these three is the sign of their estimates, not negative weights.

Figure 9.1 draws each estimate against its share of the TWFE weight, with the three already-treated comparisons marked.

*Figure 9.1. Each 2 by 2 estimate against its share of the TWFE weight, with the true effect.*

![Nine points plot each 2 by 2 estimate against its share of the TWFE weight. The three comparisons that use already-treated zones sit below zero at weights under four percent, and the dashed line of the true effect lies above all three of them.](https://rollingedition.ai/books/causal-inference-for-data-scientists/2027.01.1/figures/twfe-comparisons.svg)

The six other comparisons sit above zero, and one of them, the first treated-against-never comparison, lies above the dashed line of the true ATT, though each point targets its own window, so its distance from that line is not that comparison's bias. The figure shows the spread that the pooled average hides.

Example `twfe-weights-by-event-time` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""Where TWFE's miss comes from, on the clean rollout. TWFE puts no negative weight on any treated zone-week in this design,
so the miss is not a sign problem. Its weights lean toward the first weeks after an opening: event times 0 to 9 carry a
larger share of the weight than of the treated zone-weeks, and event times 18 to 25 carry much less. The effect is still
ramping in those early weeks. The miss is measured against the ATT, the mean effect over treated zone-weeks. The
expected-outcome lines are the simulator's check, printed only: they run TWFE on expected outcomes, with no draw in them,
and they are not an analysis step. The point the prose draws from it rests on the band lines and the two "only" lines:
the same weights miss by about as much when the effect depends on weeks since opening alone, and hardly at all when it
depends on the cohort alone."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import panels as P, report, staggered as S

panel = P.panel("dark-store-rollout")
y, open_week = panel["y"], panel["open_week"]
tr = S.treated_matrix(open_week, y.shape[1]) > 0             # True on treated zone-weeks
w = S.twfe_cell_weights(tr)                                   # TWFE's weight on each zone-week
k = np.arange(y.shape[1])[None, :] - open_week[:, None]      # event time: weeks since the zone's opening week
mu0, mu1 = panel["mu0"], panel["mu1"]                        # simulator's expected outcomes, printed checks only
diff = mu1 - mu0                                             # the simulator's expected effect in each zone-week
att = float(diff[tr].mean())                                 # the ATT against which every miss is measured

for lo, hi in ((0, 9), (10, 17), (18, 25)):                  # all three cohorts; waves 1 and 2; wave 1 only
    m = tr & (k >= lo) & (k <= hi)
    report.show(f"event times {lo} to {hi}, share of TWFE weight", report.percent(w[m].sum()))
    report.show(f"event times {lo} to {hi}, share of treated zone-weeks", report.percent(m.sum() / tr.sum()))
    report.show(f"event times {lo} to {hi}, true effect (simulator)", report.fixed(diff[m].mean(), 1))
report.show("negative TWFE weights on treated zone-weeks (n)", report.count(int((w[tr] < 0).sum())))


def effect_by(key):
    """TWFE on expected outcomes when each treated zone-week takes the mean effect of its key, relative to the ATT."""
    a = np.zeros_like(diff)
    for v in np.unique(key[tr]):
        m = tr & (key == v)
        a[m] = diff[m].mean()
    return S.twfe_by_hand(mu0 + a, tr)["coef"] / att - 1


# Simulator check, printed only: TWFE on expected outcomes, not an analysis step.
twfe_mu = S.twfe_by_hand(mu1, tr)["coef"]
report.show("TWFE on expected outcomes, simulator (orders per zone-week)", report.fixed(twfe_mu, 2))
report.show("TWFE on expected outcomes, relative to the truth", report.percent(twfe_mu / att - 1))
report.show("effect by event time only, TWFE relative to the truth", report.percent(effect_by(k)))
report.show("effect by cohort only, TWFE relative to the truth",
            report.percent(effect_by(np.broadcast_to(open_week[:, None], diff.shape))))

# Each 2 by 2 comparison's part of the expected miss: its TWFE weight times its expected-outcome gap from the ATT.
rows, _ = S.twfe_decomposition(y, open_week)
part = {}
for r, c in zip(rows, S.comparison_list(open_week, y.shape[1])):
    gap = float((S.comparison_vector(y.shape, c) * mu1).sum()) - att   # simulator check, printed only
    part[r["kind"]] = part.get(r["kind"], 0.0) + r["weight"] * gap
assert abs(sum(part.values()) - (twfe_mu - att)) < 1e-6      # the parts add up to the expected miss
for kind, g in part.items():
    report.show(f"{kind}, share of the expected miss", report.percent(g / (twfe_mu - att)))
    report.show(f"{kind}, part of the expected miss (orders per zone-week)", report.fixed(g, 1))
```

Output:

```text
event times 0 to 9, share of TWFE weight: 73.3%
event times 0 to 9, share of treated zone-weeks: 55.6%
event times 0 to 9, true effect (simulator): 213.4
event times 10 to 17, share of TWFE weight: 22.4%
event times 10 to 17, share of treated zone-weeks: 29.6%
event times 10 to 17, true effect (simulator): 485.9
event times 18 to 25, share of TWFE weight: 4.3%
event times 18 to 25, share of treated zone-weeks: 14.8%
event times 18 to 25, true effect (simulator): 628.0
negative TWFE weights on treated zone-weeks (n): 0
TWFE on expected outcomes, simulator (orders per zone-week): 280.76
TWFE on expected outcomes, relative to the truth: -21.0%
effect by event time only, TWFE relative to the truth: -20.7%
effect by cohort only, TWFE relative to the truth: 0.7%
treated against never, share of the expected miss: 6.2%
treated against never, part of the expected miss (orders per zone-week): -4.6
earlier against later, share of the expected miss: 52.9%
earlier against later, part of the expected miss (orders per zone-week): -39.6
later against already treated, share of the expected miss: 40.9%
later against already treated, part of the expected miss (orders per zone-week): -30.6
```

In this design TWFE puts 0 negative weights on treated zone-weeks, so negative weights are not what makes the pooled number miss here.

The weights lean toward the first weeks after an opening. Event times 0 to 9 get 73.3% of the weight from 55.6% of the treated zone-weeks, and event times 18 to 25 get 4.3% from 14.8%.

The effect is still ramping up over those early weeks. Its true average is 213.4 orders per zone-week for event times 0 to 9 and 628.0 for event times 18 to 25, so the weights pull the pooled number down.

The miss is systematic, not a draw. On expected outcomes TWFE still misses by -21.0%, so most of the -22.5% comes from the weights. If the effect depended only on the weeks since opening, the same weights would still miss by -20.7%. If it depended only on the cohort, they would miss by 0.7%. The miss comes from time since opening, not from cohorts differing.

Measured against the ATT, the forbidden comparisons give 40.9% of the expected miss, or -30.6 orders per zone-week. The earlier-against-later comparisons, whose windows end before a cohort's effect has grown, give 52.9%. The already-treated comparisons are one route to the tilt, and not the main one. An estimator that weights each treated zone-week equally, as the ATT does, avoids the tilt, and the next two sections build two of them.

## Group-time effects by hand {#group-time-effects-by-hand}

The other route is to estimate each cohort against clean controls and then average. A **group-time effect**, written ATT(g, t), is the average effect of a treatment in period t on the units first treated in period g. Estimating each one separately, against units still untreated, avoids using early starters as the comparison for late ones. Here it is the ATT for cohort g in week t: the mean, over cohort g's zones, of the orders that they placed in week t less the orders that they would have placed without the store. Under parallel trends with the chosen controls, it equals the cohort's change from the week before it opens to week t, less the controls' change over the same weeks, which is what the example computes. [Callaway and Sant'Anna (2021)](https://doi.org/10.1016/j.jeconom.2020.12.001) estimate these effects this way, and they state the choice of control as an assumption, one for never-treated groups and one for not-yet-treated groups.

The controls can be of two kinds. The first is the never-opened zones, which chapter 8 used. The second is zones that open later, which chapter 8 left to this section. **Not-yet-treated zones**, or more generally not-yet-treated units, are areas that will get a change later but haven't had it yet. When a change is rolled out in stages, they can serve as the comparison group for the units that already have it. In week t they are the zones of later cohorts that are still closed. Wave 2 is closed through week 59, so through that week its zones can serve as controls for wave 1, if they did not anticipate their own opening.

The example runs both kinds of control. The never-opened zones are the headline control, as in chapter 8. The not-yet-treated run adds each later wave's closed weeks, and it rests on no anticipation by those waves before their own opening ([chapter 8's decision](#decisions-on-the-first-wave)). Each cohort's base is the week before it opens, not chapter 8's week 43. Chapter 8 measured its leads and lags from week 43 on [the event study](#the-event-study), because that was the first week of its window. Here each cohort's change runs from the last week it was closed, so the base has to move with the opening.

Example `group-time-by-hand` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""Group-time effects on the clean rollout, by hand: each opening cohort's change from the week before it opened, less the
controls' change over the same weeks. The controls are the never-opened zones, the headline here, and the zones not yet
open at that week (with the never-opened zones), the not-yet-treated run. Averaging them by event time and overall gives
an estimate beside the simulator's truth, computed over the same cells. The point the prose draws from it: the lead
sits near zero, and the overall estimate is set beside the truth under each control."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

from lib import panels as P, report, staggered as S

panel = P.panel("dark-store-rollout")
y, open_week = panel["y"], panel["open_week"]
sizes = S.cohort_sizes(open_week)                     # zones per opening cohort, 12 each
att = S.group_time_att(y, open_week, control="never")  # {(opening week, week): effect}, base week = opening - 1

# the simulator's effect in the same cells, averaged the same way: the truth beside each estimate
diff = panel["mu1"] - panel["mu0"]
true_cells = {(g, t): float(diff[open_week == g, t].mean()) for (g, t) in att}
event = S.aggregate_event_time(att, sizes)            # {event time: (effect, zone-weeks)}
event_true = S.aggregate_event_time(true_cells, sizes)
overall, zone_weeks = S.overall_att(att, sizes)
overall_true, _ = S.overall_att(true_cells, sizes)
assert abs(overall_true - panel["truth"]["att_overall"]) < 1e-6   # the truth agrees with the simulator's own

report.show("opening cohorts (n)", report.count(len(sizes)))
report.show("zones per cohort (n)", report.count(sizes[52]))
report.show("never-opened control zones (n)", report.count((open_week < 0).sum()))
report.show("base week for every cohort", "the week before it opens")
for g in sorted(sizes):
    for k in (0, 7):                                  # the opening week and seven weeks on
        t = g + k
        if t < y.shape[1]:
            label = f"group opening week {g}, week {t}, event time {k}"
            report.show(f"{label}, effect (orders per zone-week)", report.fixed(att[(g, t)], 2))
            report.show(f"{label}, true effect (simulator)", report.fixed(true_cells[(g, t)], 2))
for k in (-2, 0, 7):
    label = f"event time {k}, all cohorts open at that lag"
    report.show(f"{label}, effect (orders per zone-week)", report.fixed(event[k][0], 2))
    report.show(f"{label}, true effect (simulator)", report.fixed(event_true[k][0], 2))
report.show("overall ATT, treated zone-weeks, effect (orders per zone-week)", report.fixed(overall, 2))
report.show("overall ATT, treated zone-weeks, true effect (simulator)", report.fixed(overall_true, 2))
report.show("overall ATT, relative to the truth", report.percent(overall / overall_true - 1))
att_nyt = S.group_time_att(y, open_week, control="not_yet")   # the same cells, controls not yet open or never opened
overall_nyt, _ = S.overall_att(att_nyt, sizes)
report.show("overall ATT, not-yet-treated and never-opened controls, effect (orders per zone-week)", report.fixed(overall_nyt, 2))
report.show("overall ATT, not-yet-treated and never-opened controls, relative to the truth", report.percent(overall_nyt / overall_true - 1))
```

Output:

```text
opening cohorts (n): 3
zones per cohort (n): 12
never-opened control zones (n): 12
base week for every cohort: the week before it opens
group opening week 52, week 52, event time 0, effect (orders per zone-week): 23.75
group opening week 52, week 52, event time 0, true effect (simulator): 42.25
group opening week 52, week 59, event time 7, effect (orders per zone-week): 257.83
group opening week 52, week 59, event time 7, true effect (simulator): 293.49
group opening week 60, week 60, event time 0, effect (orders per zone-week): 28.08
group opening week 60, week 60, event time 0, true effect (simulator): 45.70
group opening week 60, week 67, event time 7, effect (orders per zone-week): 299.92
group opening week 60, week 67, event time 7, true effect (simulator): 317.41
group opening week 68, week 68, event time 0, effect (orders per zone-week): -19.42
group opening week 68, week 68, event time 0, true effect (simulator): 43.27
group opening week 68, week 75, event time 7, effect (orders per zone-week): 253.75
group opening week 68, week 75, event time 7, true effect (simulator): 300.54
event time -2, all cohorts open at that lag, effect (orders per zone-week): -5.03
event time -2, all cohorts open at that lag, true effect (simulator): 0.00
event time 0, all cohorts open at that lag, effect (orders per zone-week): 10.81
event time 0, all cohorts open at that lag, true effect (simulator): 43.74
event time 7, all cohorts open at that lag, effect (orders per zone-week): 270.50
event time 7, all cohorts open at that lag, true effect (simulator): 303.81
overall ATT, treated zone-weeks, effect (orders per zone-week): 340.92
overall ATT, treated zone-weeks, true effect (simulator): 355.57
overall ATT, relative to the truth: -4.1%
overall ATT, not-yet-treated and never-opened controls, effect (orders per zone-week): 340.79
overall ATT, not-yet-treated and never-opened controls, relative to the truth: -4.2%
```

Averaging the group-time effects by event time, the weeks since each cohort's opening, weights each cohort by its zones. At event time -2, the lead shared by all cohorts, the estimate is -5.03 against a simulator value of 0.00. A lead is a pre-period difference, not an ATT. It uses the same base, g − 1, so the lead at -2 is the change from week g − 2 to week g − 1 read backwards, the opposite direction from chapter 8's leads, which ran forward from week 43. At event time 7 the estimate is 270.50 against 303.81.

The overall figure averages every post-opening cell, weighted by cohort size. It is 340.92 against an ATT over treated zone-weeks of 355.57, a relative distance of -4.1%.

With not-yet-treated and never-opened controls, the overall is 340.79, a relative distance of -4.2%. The two agree here, as they should when no wave anticipates its opening.

Event time 0 is the one number here to read with care. The estimate is 10.81 against a truth of 43.74. Every event time is one week per cohort, and the errors at the other lags are as large. The shared cause is that every cell of a cohort uses the same base week, g − 1, so one noisy base week moves the whole cohort. A single cohort's cell can be negative: wave 3's is -19.42 where its truth is 43.27. Event time 0 looks bad only because its truth is small. The chapter does not read event time 0 as an estimate of the effect at opening, and the overall figure is the one to use.

## The imputation estimator {#imputation-estimator}

An **imputation estimator** is a way to estimate a treatment's effect: use untreated data to predict what each treated unit would have had without the treatment. The gap between actual and predicted estimates that unit's effect, if the untreated pattern would have held for it, and the gaps are averaged. [Borusyak, Jaravel and Spiess (2024)](https://doi.org/10.1093/restud/rdae007) take this route with the zone-week as the unit. They fit the zone and week effects on untreated zone-weeks only: the never-opened zones, and each cohort's weeks before its opening. They then impute what each treated zone-week would have had without the store, take the difference as that zone-week's effect, and form a weighted sum of those effects. No treated zone-week enters the fit, so an earlier cohort's treated weeks cannot serve as a control for a later one. Their paper shows the estimator is efficient under unrestricted heterogeneity in its leading case, with homoskedastic, uncorrelated errors, among linear unbiased estimators. In a [2021 paper](https://doi.org/10.1016/j.jeconom.2020.09.006), Sun and Abraham describe an event-study alternative that is free of the already-treated comparisons that [the comparisons inside TWFE](#the-comparisons-inside-twfe) shows, and this chapter names it without running it.

Example `imputation` (Python 3.13.16 · numpy 2.5.5 · pandas 3.1.2 · pyfixest 0.70.1 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The imputation estimator on the clean rollout: zone and week effects fitted on untreated zone-weeks only, each treated
zone-week's effect as its outcome minus the imputed untreated outcome. The effects are averaged by event time, the
overall ATT is computed by hand from those rows, and pyfixest's did2s is printed beside it. The point the prose draws
from it: the overall estimate is within about 3 percent of the truth, and did2s gives the same value to two decimals."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np
import pandas as pd
import pyfixest as pf

from lib import panels as P, report, staggered as S

panel = P.panel("dark-store-rollout")
y, open_week = panel["y"], panel["open_week"]
D = S.treated_matrix(open_week, y.shape[1])
truth = panel["truth"]

tau = S.impute_effects(y, open_week)                  # treated zone-weeks: outcome minus imputed untreated outcome
rows = S.imputation_event_rows(tau, open_week)        # {event time: (effect, zone-weeks)}
zone_weeks = sum(n for _, n in rows.values())
overall = sum(m * n for m, n in rows.values()) / zone_weeks   # by hand, from the event-time rows
assert abs(overall - np.nanmean(tau)) < 1e-9          # the same as the mean over every treated zone-week

zone, week = np.indices(y.shape)
frame = pd.DataFrame({"orders": y.ravel(), "treated": D.ravel(), "zone": zone.ravel(), "week": week.ravel()})
# the two-stage estimator: untreated zone-weeks fix the zone and week effects, then the treated coefficient
did2s = pf.did2s(frame, yname="orders", first_stage="~ 0 | zone + week", second_stage="~ treated",
                 treatment="treated", cluster="zone")
did2s_coef = float(did2s.coef()["treated"])

report.show("treated zone-weeks (n)", report.count(zone_weeks))
for k in (0, 7, 16):                                  # the opening week, a week and a half later, and the mid-run lag
    m, n = rows[k]
    report.show(f"event time {k}, effect (orders per zone-week)", report.fixed(m, 2))
    report.show(f"event time {k}, zone-weeks (n)", report.count(n))
    report.show(f"event time {k}, true effect (simulator)", report.fixed(truth[f"att_event_{k:02d}"], 2))
report.show("overall ATT, imputation, by hand (orders per zone-week)", report.fixed(overall, 2))
report.show("overall ATT, pyfixest did2s (orders per zone-week)", report.fixed(did2s_coef, 2))
report.show("true effect (simulator), ATT over treated zone-weeks (orders per zone-week)",
            report.fixed(truth["att_overall"], 2))
report.show("imputation overall, relative to the truth", report.percent(overall / truth["att_overall"] - 1))
report.show("did2s, relative to the truth", report.percent(did2s_coef / truth["att_overall"] - 1))
```

Output:

```text
treated zone-weeks (n): 648
event time 0, effect (orders per zone-week): 27.25
event time 0, zone-weeks (n): 36
event time 0, true effect (simulator): 43.74
event time 7, effect (orders per zone-week): 271.35
event time 7, zone-weeks (n): 36
event time 7, true effect (simulator): 303.81
event time 16, effect (orders per zone-week): 479.05
event time 16, zone-weeks (n): 24
event time 16, true effect (simulator): 546.89
overall ATT, imputation, by hand (orders per zone-week): 345.76
overall ATT, pyfixest did2s (orders per zone-week): 345.76
true effect (simulator), ATT over treated zone-weeks (orders per zone-week): 355.57
imputation overall, relative to the truth: -2.8%
did2s, relative to the truth: -2.8%
```

At the three printed lags, the imputation estimate sits below its truth in this draw. At event time 0 the estimate is 27.25 against 43.74, from 36 zone-weeks.

At event time 16, the longest lag printed, it is 479.05 against 546.89, from 24 zone-weeks.

The overall ATT over treated zone-weeks, computed by hand from the event rows, is 345.76. pyfixest's 0.70.1 two-stage `did2s`, whose overall ATT is the same point estimate, gives 345.76, the same to two decimals. Against the truth of 355.57, the imputation overall sits -2.8% from it. That is close, and it is one sample, so it does not show that this estimator is more accurate than the group-time one.

## No estimator repairs the trend {#no-estimator-repairs-the-trend}

Chapter 8's [chosen first wave](#the-chosen-first-wave) comes back here, with the same design: wave 1 was picked on its rise in weeks 40 to 51, which in the simulator is noise, and a trend was then planted on its zones, so they would have grown faster even without the stores. The question is what each staggered estimator does to it.

Example `chosen-wave` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The chosen-wave rollout: wave 1 was picked for the steepest pre-period trend in untreated orders, so its zones
would have grown faster even without the stores. The 2 by 2 for wave 1, then TWFE, group-time and imputation over
all waves, each beside the simulator's truth. The point the prose draws from it rests on the 2 by 2 and the overall
lines: every estimator sits above the truth, and the 2 by 2 sits furthest above it. Group-time is nearest only in this
realised draw: run on expected outcomes, it is about as far above the truth as TWFE. Expected outcomes are the
simulator's check, printed only."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import did, panels as P, report, staggered as S

panel = P.panel("dark-store-rollout-chosen")
y, open_week = panel["y"], panel["open_week"]
mu1 = panel["mu1"]                                    # the simulator's expected outcomes, with the store
diff = mu1 - panel["mu0"]                             # the simulator's expected effect in each zone-week
truth = panel["truth"]["att_overall"]

# the first wave's 2 by 2 against the never-opened zones: weeks 40 to 51 before, 52 to 59 after
first = did.first_wave_two_by_two(panel)
est_2x2 = did.two_by_two(y, first["treated"], first["never"], first["pre"], first["post"])
truth_2x2 = float(diff[np.ix_(first["treated"], first["post"])].mean())

D = S.treated_matrix(open_week, y.shape[1])
twfe = S.twfe_by_hand(y, D)["coef"]                  # the pooled TWFE coefficient over every zone-week
att = S.group_time_att(y, open_week)                 # group-time effects, never-opened controls
sizes = S.cohort_sizes(open_week)
gt_overall, _ = S.overall_att(att, sizes)
att_nyt = S.group_time_att(y, open_week, control="not_yet")   # controls: not yet open, plus never-opened
gt_nyt, _ = S.overall_att(att_nyt, sizes)
tau = S.impute_effects(y, open_week)                 # the imputation estimator's effect in each treated zone-week
imputed = float(np.nanmean(tau))

# Simulator check, printed only: the same estimators on the expected outcomes, with no draw in them.
twfe_mu = S.twfe_by_hand(mu1, D)["coef"]
gt_mu, _ = S.overall_att(S.group_time_att(mu1, open_week), sizes)

report.show("wave 1 zones (n)", report.count(first["treated"].size))
report.show("never-opened zones (n)", report.count(first["never"].size))
report.show("true effect (simulator), wave 1 against never, weeks 52 to 59 (orders per zone-week)",
            report.fixed(truth_2x2, 3))
report.show("2 by 2, wave 1 against never, weeks 52 to 59 (orders per zone-week)", report.fixed(est_2x2, 2))
report.show("2 by 2, relative to its truth", report.percent(est_2x2 / truth_2x2 - 1))
report.show("true effect (simulator), ATT over treated zone-weeks (orders per zone-week)", report.fixed(truth, 3))
report.show("TWFE pooled coefficient (orders per zone-week)", report.fixed(twfe, 2))
report.show("TWFE, relative to the truth", report.percent(twfe / truth - 1))
report.show("group-time overall ATT, never-opened controls (orders per zone-week)", report.fixed(gt_overall, 2))
report.show("group-time overall ATT, never-opened controls, relative to the truth", report.percent(gt_overall / truth - 1))
report.show("group-time overall ATT, not-yet-treated and never-opened controls, relative to the truth", report.percent(gt_nyt / truth - 1))
report.show("imputation overall ATT (orders per zone-week)", report.fixed(imputed, 2))
report.show("imputation overall ATT, relative to the truth", report.percent(imputed / truth - 1))
report.show("TWFE on expected outcomes, simulator, relative to the truth", report.percent(twfe_mu / truth - 1))
report.show("group-time on expected outcomes, simulator, relative to the truth", report.percent(gt_mu / truth - 1))
```

Output:

```text
wave 1 zones (n): 12
never-opened zones (n): 12
true effect (simulator), wave 1 against never, weeks 52 to 59 (orders per zone-week): 171.406
2 by 2, wave 1 against never, weeks 52 to 59 (orders per zone-week): 306.94
2 by 2, relative to its truth: 79.1%
true effect (simulator), ATT over treated zone-weeks (orders per zone-week): 355.137
TWFE pooled coefficient (orders per zone-week): 437.27
TWFE, relative to the truth: 23.1%
group-time overall ATT, never-opened controls (orders per zone-week): 399.88
group-time overall ATT, never-opened controls, relative to the truth: 12.6%
group-time overall ATT, not-yet-treated and never-opened controls, relative to the truth: 13.7%
imputation overall ATT (orders per zone-week): 536.46
imputation overall ATT, relative to the truth: 51.1%
TWFE on expected outcomes, simulator, relative to the truth: 23.9%
group-time on expected outcomes, simulator, relative to the truth: 23.6%
```

The 2 by 2 on wave 1 is the furthest from its truth. It is 306.94 against a truth of 171.406, a relative distance of 79.1%. That estimate is for wave 1 over weeks 52 to 59 only, so it is not on the same scale as the lines below.

The overall lines are set against one truth on this panel, the ATT over all treated zone-weeks, which is 355.137. The pooled coefficient is not an ATT, but its number is read against this truth for comparison. Each line sits above it: TWFE by 23.1%, group-time with never-opened controls by 12.6% and imputation by 51.1%. Imputation is the furthest of the three, and group-time with never-opened controls is the nearest.

Group-time with never-opened controls is nearest, but that is not a repair, since it is still above its truth. This run is reported as it came out. Two causes are at work. The planted trend pushes every estimator above the truth. The choice on weeks 40 to 51 made wave 1's week 51 high in this draw. Week 51 is group-time's base week for wave 1, so every wave-1 cell is measured from a high base, and that pulls group-time down. On expected outcomes, with no draw, group-time lands about as far from the truth as TWFE: 23.6% against 23.9%. So group-time comes out nearest because of the choice, not because it handles the trend better. Group-time with not-yet-treated controls lands close to the never-opened one, at 13.7%, so the choice of controls does not repair the trend either. The reason no estimator repairs the trend is in the models: each one has zone and week effects and no zone-specific trend, and the trend belongs to wave 1 alone. Any comparison that subtracts a control's change leaves wave 1's trend in the answer, and the imputation's fit takes wave 1's pre-period weeks, which carry the trend, as untreated weeks and fits its zone effects to them. No estimator here is crowned on this panel.

## Decisions on the rollout {#decisions-on-the-rollout}

- **The pooled coefficient is reported as a pooled number, never as the ATT.** Its weights lean on the first weeks after an opening, as [the comparisons inside TWFE](#the-comparisons-inside-twfe) shows, so the estimates of the ATT over treated zone-weeks come from group-time or imputation.
- **Imputation and group-time sit side by side.** On [the clean rollout](#staggered-adoption-and-two-way-fixed-effects) both land below the truth by a few percent, and on [the chosen wave](#no-estimator-repairs-the-trend) neither is repaired. One sample cannot tell the two apart by accuracy, so the chapter reports both and crowns neither.
- **Each cohort's base is the week before it opens.** [Chapter 8's event study](#the-event-study) used week 43 for a single window. With three openings, one shared base would measure each cohort's change over a different length of closed time, so each cohort gets the week before its own opening.
- **Event time 0 is not read as an effect at opening.** Its error is large relative to its small truth, and every cell shares its cohort's base week. The chapter uses the overall figure for what the stores did.
- **Intervals are not printed for group-time or imputation.** When one is added, cluster it by zone as [chapter 8's standard errors](#standard-errors-by-zone) do, with the 48 zones here.

**Working rule:** When a rollout's zones open in waves, report the pooled coefficient only beside a group-time or imputation estimate of the ATT over treated zone-weeks, and name each one's estimand. Where a wave's trend before its opening gives reason to doubt parallel trends for that wave, don't rely on these numbers for that wave, because no staggered estimator here removes a trend that belongs to one wave. [Chapter 10](#why-an-average-of-donors-fails) builds a control for one zone from the other zones and checks it against the period before the opening.
