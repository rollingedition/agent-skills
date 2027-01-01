---
title: "Causal Inference for Data Scientists"
chapter: "Compare before and after against zones that waited"
chapter_id: compare-before-and-after-against-zones-that-waited
book: causal-inference-for-data-scientists
edition: 2027.01.1
verified: 2027-01-01
edition_code: A1BQ-CVHM
canonical: https://rollingedition.com/causal-inference-for-data-scientists/compare-before-and-after-against-zones-that-waited
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Compare before and after against zones that waited,” chapter 8 of Causal Inference for Data Scientists, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/causal-inference-for-data-scientists/compare-before-and-after-against-zones-that-waited. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Compare before and after against zones that waited

By the end of this chapter you can estimate what the first wave of dark stores did to a zone's orders, by comparing that wave's zones before and after the opening with zones that never got a store. You can read an event study's leads as evidence about trends before the opening, and you can see a design break when the first wave is chosen by its trend. A dark store, in this book, is a stocking site that fills only delivery orders. The company chose which zones opened first, so the zones that opened are not like the zones that did not, which is where [chapter 1 ends](#what-is-still-rough). [Chapter 1](#the-gap-before-the-pass) left the gap before the pass unsubtracted, because nothing showed that the buyers' starting level matched anyone else's. This chapter subtracts each zone's own starting level, and what makes that subtraction an estimate is a comparison group.

## Two groups and two periods {#two-groups-and-two-periods}

The comparison has two groups and two periods. The treated group is the twelve zones of wave 1, which got a dark store in week 52. The comparison group is the twelve never-treated zones, which never get a store in the data. The periods are the weeks before the opening, weeks 40 to 51, and the weeks after it, weeks 52 to 59. The window ends in week 59, the week before wave 2 opens, and the comparison group holds no wave-2 zone. [Chapter 4](#hold-the-methods-to-a-randomised-benchmark) checked its methods against a randomised benchmark; this chapter has none, because the company chose the first wave.

**Difference in differences (DiD)** is a way to estimate an effect without a randomised test: take the change over time in the treated group and subtract the change in an untreated group. It assumes that both would have changed alike without the treatment. This two-group, two-period form of it is the **2 by 2**: the change in the treated zones' orders, less the change in the comparison zones' orders. Each change is taken over the same two periods, so anything that moves all zones alike in those weeks cancels out. The formula takes the four cell means as its inputs:

```text
DiD = (treated after - treated before) - (control after - control before)
```

The estimand is the **average treatment effect on the treated (ATT)**, from [chapter 1](#the-naive-difference). Here it is the mean, over wave-1 zone-weeks in weeks 52 to 59, of the orders that the zones placed less the orders they would have placed without the store.

The DiD's expected value equals that ATT if two things hold. It is the expected value that does, not any one estimate.

**Parallel trends** is the assumption that, without the treatment, the treated and comparison groups' outcomes would have changed by the same amount on average. Difference in differences relies on it to read the extra change as the effect. Here it says that, without the store, the treated zones' orders would have moved by the same amount as the comparison zones' orders. Nothing in the logs can check it, because the treated zones' orders in weeks 52 to 59 without a store are never recorded.

**No anticipation** is the assumption, in before-and-after comparisons, that a treatment changes nothing before it starts. If people react early, for example to an announcement, the earlier period is no longer a clean baseline. Here it says that no store moved its zone's orders before it opened.

The other assumptions from [chapter 2](#the-assumptions-behind-an-estimate), one version of the store and no spillover between zones, are the ones the simulator builds in as well. For the clean rollout it builds in all of them, so parallel trends and no anticipation hold by construction. This is the chapter's one caveat about the simulator. The one place it breaks parallel trends on purpose is the [chosen first wave](#the-chosen-first-wave).

The formula takes four cell means, which the example prints: each group's average orders in each period. What matters is the two changes. The treated zones' orders rose by 159.2 orders per zone-week from weeks 40 to 51 to weeks 52 to 59, and the comparison zones' rose by 6.8. Each group holds the twelve zones that the design sets out, and the printed counts confirm them.

Example `two-by-two` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The 2 by 2 DiD for the first wave of dark stores: its zones before and after against the never-treated zones, over
weeks 40 to 51 (before) and 52 to 59 (after). It prints the simulator's ATT for wave-1 zone-weeks in the same weeks
beside the estimate. The point the prose draws from it: the difference of changes lands near that truth, and it rests
on the control zones changing the way the treated zones would have without the store."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import did, report
from lib import panels as P

panel = P.panel("dark-store-rollout")
y = panel["y"]
wave = panel["wave"]

treated_zones = np.flatnonzero(wave == 1)    # the 12 zones that open in wave 1, at week 52
never_zones = np.flatnonzero(wave == 0)      # the 12 Harbour zones that never open
pre = np.arange(40, 52)                      # weeks 40 to 51, before the first opening
post = np.arange(52, 60)                     # weeks 52 to 59, the first eight weeks after it

att = did.two_by_two(y, treated_zones, never_zones, pre, post)
cells = did.cell_means(y, treated_zones, never_zones, pre, post)

# the truth in the same cells: expected orders with the store minus without it, over wave-1 zone-weeks in weeks 52 to 59
mu_gap = panel["mu1"] - panel["mu0"]
true_att = float(mu_gap[np.ix_(treated_zones, post)].mean())

report.show("zones treated in wave 1 (n)", report.count(len(treated_zones)))
report.show("never-treated zones (n)", report.count(len(never_zones)))
report.show("treated, before, orders per zone-week", report.fixed(cells["treated_pre"], 1))
report.show("treated, after, orders per zone-week", report.fixed(cells["treated_post"], 1))
report.show("control, before, orders per zone-week", report.fixed(cells["control_pre"], 1))
report.show("control, after, orders per zone-week", report.fixed(cells["control_post"], 1))
report.show("treated change, after less before, orders per zone-week",
            report.fixed(cells["treated_post"] - cells["treated_pre"], 1))
report.show("control change, after less before, orders per zone-week",
            report.fixed(cells["control_post"] - cells["control_pre"], 1))
report.show("2 by 2 DiD, ATT for wave-1 zone-weeks, weeks 52 to 59, orders per zone-week", report.fixed(att, 2))
report.show("true effect (simulator), ATT for wave-1 zone-weeks, weeks 52 to 59, orders per zone-week",
            report.fixed(true_att, 3))
report.show("DiD minus the true ATT, relative to the true ATT", report.percent(att / true_att - 1))
```

Output:

```text
zones treated in wave 1 (n): 12
never-treated zones (n): 12
treated, before, orders per zone-week: 8638.1
treated, after, orders per zone-week: 8797.3
control, before, orders per zone-week: 9404.3
control, after, orders per zone-week: 9411.1
treated change, after less before, orders per zone-week: 159.2
control change, after less before, orders per zone-week: 6.8
2 by 2 DiD, ATT for wave-1 zone-weeks, weeks 52 to 59, orders per zone-week: 152.41
true effect (simulator), ATT for wave-1 zone-weeks, weeks 52 to 59, orders per zone-week: 173.095
DiD minus the true ATT, relative to the true ATT: -12.0%
```

The 2 by 2 lands below the truth, at a relative distance of -12.0%. The DiD comes to 152.41 orders per zone-week, against a true ATT of 173.095 from the simulator. This example prints no interval, so the interval for this estimate is in the [standard errors section](#standard-errors-by-zone).

Notice that this is one sample, and one sample shows how far an estimate landed on that sample. It cannot separate a biased method from a noisy one. On this sample the 2 by 2 lands below the truth by less than one standard error, which noise alone explains, so the run gives no reason to blame the method either.

## Parallel trends cannot be tested {#parallel-trends-cannot-be-tested}

The obvious check on parallel trends is to look before the opening: if the treated and comparison zones moved together in weeks 40 to 51, the trends look parallel. The practitioner's guide by Baker, Callaway, Cunningham, Goodman-Bacon and Sant'Anna ([the 2026 review in the *Journal of Economic Literature*](https://doi.org/10.1257/jel.20251650); this chapter read its 2025 working copy) explains why that check is weaker than it looks. The parallel trends assumption for an [event study](#the-event-study) restricts the untreated orders after the opening, which the treated zones never show. A check on the weeks before the opening measures differences in trend, but in the wrong periods.

A pre-period check can still be useful. The guide notes that a difference in trends that is not rejected is often read as evidence that parallel trends holds, and that such a result can be uninformative, for instance when the pre-period is measured too far before the treatment starts. So the pre-period is evidence to read, not a gate to pass. A clean pre-period therefore does not prove parallel trends. It rules out only the trends that the pre-period can show. The next section does that reading, and the [chosen wave](#the-chosen-first-wave) shows what it can miss.

## The event study {#the-event-study}

An **event study**, in causal inference, estimates the gap between treated and untreated units separately for each period before and after a treatment starts, measured from one baseline period. Gaps near zero before the start support the comparison without proving it, and the gaps after it trace the effect over time. Here it repeats the [2 by 2](#two-groups-and-two-periods) for each week relative to the opening, against the same comparison zones. Event time counts weeks from the opening: event time 0 is week 52, the first week with a store.

**Leads**, in an event study, are the periods before a treatment starts, each with its own estimate of how the gap between the treated and comparison groups differs from a baseline period. Those estimates should be near zero; if they aren't, the groups may already have been moving apart before the treatment. Here the leads are the event times before the opening, and each one estimates a pre-trend.

A **pre-trend** is a difference in how the treated and comparison groups were already changing before the treatment began. Finding one casts doubt on a difference-in-differences estimate, which assumes the two would have moved together without the treatment. For a lead here, that difference is how far the treated zones' orders moved from week 43 to that week, less how far the comparison zones' orders moved.

In an event study, **lags** are the periods from the moment a treatment starts onward, each with its own estimated effect. They show how the effect grows or fades, while the leads, the periods before, check for earlier differences. Here they are event time 0 and the event times after it, and each one estimates the store's effect in that week, measured against week 43.

```text
orders[i,t] = zone[i] + week[t] + sum over k other than -9 of beta[k] * (wave1[i] * [week t is event time k]) + error[i,t]
```

The formula has zone and week fixed effects, which absorb each zone's level and each week's shared movement, plus one term per event time for the wave-1 zones. Week 43, event time -9, is left out, so each beta[k] is measured against it.

Week 43 is the baseline. The usual choice is the week before the opening, event time -1, which is week 51 here. This chapter uses week 43 because it is the first week of the window. Each lead then reads as how far the gap between the groups has drifted since the window opened, so a pre-trend shows as a line that climbs from zero, as the chosen run's does. The cost is that every lead and every lag is measured from week 43, so a noisy week 43 moves them all together.

This script runs the event study for wave 1 over weeks 43 to 59, with each estimate's interval from zone-clustered standard errors, [explained below](#standard-errors-by-zone). The sample is 43 to 59; week 43 omitted (event time -9), which gives eight leads, the baseline and eight lags. Each line prints the estimate beside the simulator's true effect in the same week.

Example `event-study` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The event study for the first wave of dark stores, against the never-treated zones over weeks 43 to 59, with week 43
as the omitted baseline. Each lead is a pre-period difference, the treated zones' change from week 43 minus the control
zones' change, and each lag is the effect in that week against week 43. It prints each event time's coefficient with its
zone-clustered interval beside the simulator's true effect in the same weeks, a joint test that all eight leads are zero,
and the mean of the leads and of the lags, which share the baseline. The figure draws the same estimates, with the
baseline week as a hollow point at zero. The point the prose draws from it: the leads sit near zero, which is consistent
with parallel trends and cannot prove it, and the lags rise with the ramp the simulator planted."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np
from scipy import stats

from lib import did, report
from lib import panels as P
from lib.figures import ACCENT, INK, MUTED, new_figure, save

OPEN = 52                                    # wave 1 opens in week 52
REF = 43                                     # the omitted baseline week: event time -9
weeks = np.arange(43, 60)                    # weeks 43 to 59: eight leads, the baseline, eight lags

panel = P.panel("dark-store-rollout")
wave = panel["wave"]
sample = np.flatnonzero((wave == 1) | (wave == 0))   # wave-1 zones and the never-treated zones
treated = wave[sample] == 1
y = panel["y"][np.ix_(sample, weeks)]

est, cov = did.event_study_cov(y, treated, OPEN, weeks, REF)   # {event time: (coefficient, se)}, and the CR1 covariance
G = int(treated.size)                                # clusters: the zones in the sample

# the truth in each event time: expected orders with the store minus without it, over wave-1 zones in that week
mu_gap = panel["mu1"] - panel["mu0"]
truth = {j: float(mu_gap[wave == 1, OPEN + j].mean()) for j in sorted(est)}

report.show("zones in the sample (n)", report.count(G))
report.show("treated, wave 1 (n)", report.count(int(treated.sum())))
report.show("weeks in the event study", "43 to 59; week 43 omitted (event time -9)")
report.show("baseline, omitted", f"event time -9, week {REF}")
report.show("interval", f"95% from zone-clustered CR1 standard errors, {G} zones, t with {G - 1} degrees of freedom")
report.show("leads whose interval excludes zero (of 8)", str(did.show_event_study(est, OPEN, G, truth, ref_week=REF)))
did.show_joint_leads(est, cov, G)
did.show_lead_lag_means(est, truth)

fig, ax = new_figure()
ks = sorted(est)
ax.axhline(0, color=MUTED, linewidth=0.8)
ax.errorbar(ks, [est[j][0] for j in ks], fmt="o", color=ACCENT, ecolor=ACCENT, capsize=2,
            yerr=[stats.t.ppf(0.975, G - 1) * est[j][1] for j in ks], label="estimate, 95% interval")
ax.scatter([-9], [0], s=36, facecolors="none", edgecolors=INK, zorder=3, label="baseline")
ax.plot(ks, [truth[j] for j in ks], color=INK, linestyle="--", label="true effect (simulator)")
ax.axvline(-0.5, color=MUTED, linewidth=0.8)
ax.set_xlabel("weeks since opening")
ax.set_ylabel("orders per zone-week")
ax.tick_params(labelsize=11)                # larger type: the figure is read on a phone too
ax.legend(loc="upper left", fontsize=11)
save(fig, "event-study-with-truth")
```

Output:

```text
zones in the sample (n): 24
treated, wave 1 (n): 12
weeks in the event study: 43 to 59; week 43 omitted (event time -9)
baseline, omitted: event time -9, week 43
interval: 95% from zone-clustered CR1 standard errors, 24 zones, t with 23 degrees of freedom
lead (pre-trend), event time -8, week 44, treated minus control change from week 43, orders per zone-week: -75.83 [-174.90, 23.23]
true effect (simulator), wave-1 zones, week 44: 0.000
lead (pre-trend), event time -7, week 45, treated minus control change from week 43, orders per zone-week: -13.00 [-115.80, 89.80]
true effect (simulator), wave-1 zones, week 45: 0.000
lead (pre-trend), event time -6, week 46, treated minus control change from week 43, orders per zone-week: -35.75 [-125.05, 53.55]
true effect (simulator), wave-1 zones, week 46: 0.000
lead (pre-trend), event time -5, week 47, treated minus control change from week 43, orders per zone-week: -85.67 [-205.70, 34.37]
true effect (simulator), wave-1 zones, week 47: 0.000
lead (pre-trend), event time -4, week 48, treated minus control change from week 43, orders per zone-week: -75.00 [-222.20, 72.20]
true effect (simulator), wave-1 zones, week 48: 0.000
lead (pre-trend), event time -3, week 49, treated minus control change from week 43, orders per zone-week: -91.58 [-183.24, 0.07]
true effect (simulator), wave-1 zones, week 49: 0.000
lead (pre-trend), event time -2, week 50, treated minus control change from week 43, orders per zone-week: 11.92 [-92.08, 115.91]
true effect (simulator), wave-1 zones, week 50: 0.000
lead (pre-trend), event time -1, week 51, treated minus control change from week 43, orders per zone-week: -61.83 [-178.38, 54.71]
true effect (simulator), wave-1 zones, week 51: 0.000
lag, event time 0, week 52, effect in that week against week 43, wave-1 zones, orders per zone-week: -38.08 [-153.45, 77.28]
true effect (simulator), wave-1 zones, week 52: 42.253
lag, event time 1, week 53, effect in that week against week 43, wave-1 zones, orders per zone-week: 23.17 [-81.24, 127.58]
true effect (simulator), wave-1 zones, week 53: 82.781
lag, event time 2, week 54, effect in that week against week 43, wave-1 zones, orders per zone-week: 128.00 [-0.48, 256.48]
true effect (simulator), wave-1 zones, week 54: 121.655
lag, event time 3, week 55, effect in that week against week 43, wave-1 zones, orders per zone-week: 24.83 [-75.16, 124.82]
true effect (simulator), wave-1 zones, week 55: 158.943
lag, event time 4, week 56, effect in that week against week 43, wave-1 zones, orders per zone-week: 157.50 [53.23, 261.77]
true effect (simulator), wave-1 zones, week 56: 194.709
lag, event time 5, week 57, effect in that week against week 43, wave-1 zones, orders per zone-week: 220.83 [107.42, 334.24]
true effect (simulator), wave-1 zones, week 57: 229.015
lag, event time 6, week 58, effect in that week against week 43, wave-1 zones, orders per zone-week: 206.67 [62.74, 350.59]
true effect (simulator), wave-1 zones, week 58: 261.922
lag, event time 7, week 59, effect in that week against week 43, wave-1 zones, orders per zone-week: 196.00 [56.94, 335.06]
true effect (simulator), wave-1 zones, week 59: 293.485
leads whose interval excludes zero (of 8): 0
joint test, all 8 leads zero, F (CR1, 8 and 23 degrees of freedom): 1.11
joint test, all 8 leads zero, p (CR1, 8 and 23 degrees of freedom): 0.3929
mean of the 8 leads, orders per zone-week: -53.3
mean of the 8 lags, orders per zone-week: 114.9
mean true effect over the 8 lags (simulator), orders per zone-week: 173.095
figure: figures/event-study-with-truth.svg
```

No lead's interval excludes zero, and the joint test does not reject. The count of leads whose interval excludes zero is 0, out of eight, and the joint test of all eight leads gives F = 1.11 with p = 0.3929. Eight separate 95% intervals flag at least one lead more often than one time in twenty when nothing is wrong, so the joint test is the fairer read of the eight together. The leads share week 43, so their common sign is one draw. The data holds no pre-opening trend that the intervals can see. That is consistent with parallel trends, and [what a clean pre-period can and cannot show](#parallel-trends-cannot-be-tested) is set out there.

*Figure 8.1. Wave 1's event study, with the true effect, by weeks since opening.*

![Points with vertical intervals by weeks since opening: eight leads sit below zero, each interval spanning it, before the opening, and the lags after it sit mostly below a dashed line of the true effect that climbs week by week. A hollow point at zero marks the week-43 baseline.](https://rollingedition.ai/books/causal-inference-for-data-scientists/2027.01.1/figures/event-study-with-truth.svg)

Look at Figure 8.1 from left to right. The points left of the vertical line are the leads, and they sit below zero, each interval spanning it. The hollow point at zero is the week-43 baseline, which is not estimated. The points to the right are the lags, and the dashed line of the true effect climbs through them as the simulator's effect rises. Most lag estimates sit below that dashed line.

The eight lags average 114.9 orders per zone-week, against a mean true effect of 173.095 over the same weeks. The eight leads average -53.3. The lags sit below their truths by about as much as the leads sit below zero, because both are measured from the same week-43 baseline. A low baseline pulls the lags down along with the leads.

At week 59, the last lag, the estimate is 196.00 [56.94, 335.06], against a truth of 293.485, and the truth lies inside that interval.

The week-55 lag is the one that misses: 24.83 [-75.16, 124.82] against a truth of 158.943, and that interval lies entirely below its truth. A 95% interval misses its truth in about one run in twenty. But this miss is not an independent draw from that one-in-twenty: the lags move together through the shared baseline. The sample's noise is the point made in [the first section](#two-groups-and-two-periods). The other lags' intervals contain their truths.

## The chosen first wave {#the-chosen-first-wave}

The company chose the first wave, and the choice can break the design. Suppose the zones whose orders rose most steeply in weeks 40 to 51 got the store first. Wave 1 is twelve of the zones that the rollout later treats, picked on that rise. In the simulator a zone's untreated orders are flat, so the rise the choice picks up is pure noise. The script then adds an extra weekly trend of 0.15% a week to those zones, starting in week 30. Parallel trends fails on purpose here, so this is a case where the answer is known.

Before you run it: will the 2 by 2 on the chosen wave land above the truth, below it, or on it, and will the leads show anything?

Example `chosen-wave-leads` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2027.01.1:

```python
"""The 2 by 2 and the event study when the first wave is chosen on its realised orders. Wave 1 is the twelve zones whose
orders rose most steeply in weeks 40 to 51. The simulator's untreated orders get that slope from noise alone, so the choice
picks zones that happened to rise, and then the simulator plants a weekly trend of 0.15% on wave 1 from week 30. The
2 by 2 over those weeks compares the chosen zones with zones that never open, and the event study on the same zones and
weeks, baseline week 43, puts the leads in the selection weeks. It prints both against the simulator's true ATT for
wave-1 zone-weeks, with a joint test that all eight leads are zero. The observed data cannot split the leads into the
part from the planted trend and the part from the choice, so no line does. The point the prose draws from it: the
planted trend biases the 2 by 2, and the choice inflates the leads."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import did, report
from lib import panels as P

panel = P.panel("dark-store-rollout-chosen")
y = panel["y"]
wave = panel["wave"]
OPEN = 52
REF = 43
weeks = np.arange(43, 60)

treated_zones = np.flatnonzero(wave == 1)
never_zones = np.flatnonzero(wave == 0)
pre = np.arange(40, 52)
post = np.arange(52, 60)

att = did.two_by_two(y, treated_zones, never_zones, pre, post)
cells = did.cell_means(y, treated_zones, never_zones, pre, post)
mu_gap = panel["mu1"] - panel["mu0"]
true_att = float(mu_gap[np.ix_(treated_zones, post)].mean())

report.show("planted trend, wave-1 zones, relative per week (simulator)", f"{100 * P.CHOSEN_TREND:.2f}%")
report.show("planted trend starts, week", str(P.CHOSEN_TREND_WEEK))
report.show("wave 1 chosen on, weeks 40 to 51", "slope of untreated realised orders")
report.show("zones in wave 1 (n)", report.count(len(treated_zones)))
report.show("never-treated zones (n)", report.count(len(never_zones)))
report.show("treated, before, orders per zone-week", report.fixed(cells["treated_pre"], 1))
report.show("control, before, orders per zone-week", report.fixed(cells["control_pre"], 1))
report.show("2 by 2 DiD, ATT for wave-1 zone-weeks, weeks 52 to 59, orders per zone-week", report.fixed(att, 2))
report.show("true effect (simulator), ATT for wave-1 zone-weeks, weeks 52 to 59, orders per zone-week",
            report.fixed(true_att, 3))
report.show("2 by 2 minus the true ATT, relative to the true ATT", report.percent(att / true_att - 1))

# the event study on the same zones and weeks as event-study.py, baseline week 43
sample = np.flatnonzero((wave == 1) | (wave == 0))
treated = wave[sample] == 1
est, cov = did.event_study_cov(y[np.ix_(sample, weeks)], treated, OPEN, weeks, REF)
report.show("interval", f"95% from zone-clustered CR1 standard errors, {sample.size} zones, t with "
                        f"{sample.size - 1} degrees of freedom")
truth = {j: float(mu_gap[treated_zones, OPEN + j].mean()) for j in est}
report.show("leads whose interval excludes zero (of 8)", str(did.show_event_study(est, OPEN, int(sample.size), truth,
                                                                                    ref_week=REF)))
did.show_joint_leads(est, cov, int(sample.size))
```

Output:

```text
planted trend, wave-1 zones, relative per week (simulator): 0.15%
planted trend starts, week: 30
wave 1 chosen on, weeks 40 to 51: slope of untreated realised orders
zones in wave 1 (n): 12
never-treated zones (n): 12
treated, before, orders per zone-week: 8401.8
control, before, orders per zone-week: 9408.6
2 by 2 DiD, ATT for wave-1 zone-weeks, weeks 52 to 59, orders per zone-week: 306.94
true effect (simulator), ATT for wave-1 zone-weeks, weeks 52 to 59, orders per zone-week: 171.406
2 by 2 minus the true ATT, relative to the true ATT: 79.1%
interval: 95% from zone-clustered CR1 standard errors, 24 zones, t with 23 degrees of freedom
lead (pre-trend), event time -8, week 44, treated minus control change from week 43, orders per zone-week: 102.00 [10.05, 193.95]
true effect (simulator), wave-1 zones, week 44: 0.000
lead (pre-trend), event time -7, week 45, treated minus control change from week 43, orders per zone-week: 55.92 [-25.29, 137.12]
true effect (simulator), wave-1 zones, week 45: 0.000
lead (pre-trend), event time -6, week 46, treated minus control change from week 43, orders per zone-week: 81.92 [-23.34, 187.17]
true effect (simulator), wave-1 zones, week 46: 0.000
lead (pre-trend), event time -5, week 47, treated minus control change from week 43, orders per zone-week: 190.42 [51.98, 328.86]
true effect (simulator), wave-1 zones, week 47: 0.000
lead (pre-trend), event time -4, week 48, treated minus control change from week 43, orders per zone-week: 195.92 [94.56, 297.27]
true effect (simulator), wave-1 zones, week 48: 0.000
lead (pre-trend), event time -3, week 49, treated minus control change from week 43, orders per zone-week: 160.42 [68.64, 252.20]
true effect (simulator), wave-1 zones, week 49: 0.000
lead (pre-trend), event time -2, week 50, treated minus control change from week 43, orders per zone-week: 143.50 [66.40, 220.60]
true effect (simulator), wave-1 zones, week 50: 0.000
lead (pre-trend), event time -1, week 51, treated minus control change from week 43, orders per zone-week: 201.83 [91.08, 312.59]
true effect (simulator), wave-1 zones, week 51: 0.000
lag, event time 0, week 52, effect in that week against week 43, wave-1 zones, orders per zone-week: 269.83 [146.88, 392.79]
true effect (simulator), wave-1 zones, week 52: 41.553
lag, event time 1, week 53, effect in that week against week 43, wave-1 zones, orders per zone-week: 194.25 [101.31, 287.19]
true effect (simulator), wave-1 zones, week 53: 81.533
lag, event time 2, week 54, effect in that week against week 43, wave-1 zones, orders per zone-week: 332.08 [212.01, 452.16]
true effect (simulator), wave-1 zones, week 54: 120.001
lag, event time 3, week 55, effect in that week against week 43, wave-1 zones, orders per zone-week: 412.17 [283.08, 541.25]
true effect (simulator), wave-1 zones, week 55: 157.017
lag, event time 4, week 56, effect in that week against week 43, wave-1 zones, orders per zone-week: 458.33 [323.69, 592.98]
true effect (simulator), wave-1 zones, week 56: 192.638
lag, event time 5, week 57, effect in that week against week 43, wave-1 zones, orders per zone-week: 435.17 [285.10, 585.23]
true effect (simulator), wave-1 zones, week 57: 226.919
lag, event time 6, week 58, effect in that week against week 43, wave-1 zones, orders per zone-week: 484.83 [370.33, 599.34]
true effect (simulator), wave-1 zones, week 58: 259.914
lag, event time 7, week 59, effect in that week against week 43, wave-1 zones, orders per zone-week: 527.83 [383.11, 672.56]
true effect (simulator), wave-1 zones, week 59: 291.672
leads whose interval excludes zero (of 8): 6
joint test, all 8 leads zero, F (CR1, 8 and 23 degrees of freedom): 4.45
joint test, all 8 leads zero, p (CR1, 8 and 23 degrees of freedom): 0.0023
```

The 2 by 2 on the chosen wave lands above the truth, at a relative distance of 79.1%. It comes to 306.94 orders per zone-week, against a true ATT of 171.406. The four cell means cannot separate the trend that the choice put in from the effect, so the 2 by 2 by itself gives no warning.

The leads give the warning, and the joint test backs it. Six of the eight leads have intervals that exclude zero, and every lead is positive. The joint test of all eight rejects, at F = 4.45 with p = 0.0023. The week-48 lead is 195.92 [94.56, 297.27], an interval well above zero.

The leads flag this run for two reasons, and the logs cannot separate them. Only the simulator can. The planted trend carries into weeks 52 to 59, and that is what biases the 2 by 2. The choice was made on weeks 40 to 51, the same weeks that the leads measure, so the leads show the steep run that got the zones chosen, whether or not it continues. That inflates them. A lead can show only the weeks that it covers. A trend that began after week 51 would leave the leads flat, and the 2 by 2 would also be wrong. A flat lead does not clear the design, for the reason in [parallel trends cannot be tested](#parallel-trends-cannot-be-tested).

The lags in this run sit far above their truths. The week-59 lag is 527.83 [383.11, 672.56] against a truth of 291.672. The trend continues after the opening, and the lags measure it.

A way to keep the design rather than drop it comes from [Rambachan and Roth](https://doi.org/10.1093/restud/rdad018) (2023). Instead of requiring parallel trends to hold exactly, one of their restrictions bounds how far the violation after the opening can be, relative to the differences in trend seen before it, and reports intervals that cover the effect under that restriction. This chapter names their approach and does not run it. The design question returns in [chapter 9](#no-estimator-repairs-the-trend), where the staggered estimators meet this same chosen trend.

## Standard errors by zone {#standard-errors-by-zone}

How wide the 2 by 2's interval is depends on which orders count as independent evidence. Three versions are printed. A **cluster-robust standard error** is a standard error that allows for observations in the same group, such as customers in one city, moving together. An ordinary one treats every row as independent, so it's usually too small when whole groups are treated. Here the group is the zone: each zone counts as one unit of noise, because the store is assigned to whole zones. HC1, the robust standard error for a regression, treats each zone-week as independent. The regression in the script runs on 480 zone-weeks, and it recovers the [2 by 2](#two-groups-and-two-periods) estimate. The example also runs a zone bootstrap, the [bootstrap from chapter 3](#intervals-by-bootstrap) with zones in place of users, which resamples zones within each arm, with 500 resamples. Its method line states that the regression with zone and week fixed effects gives the 2 by 2, and that the statsmodels and pyfixest regressions agree on it.

Example `cluster-by-zone` (Python 3.13.16 · numpy 2.5.5 · pandas 3.1.2 · pyfixest 0.70.1 · scipy 1.18.1 · statsmodels 0.15.0), passing in Edition 2027.01.1:

```python
"""The 2 by 2 for the first wave of dark stores, with three standard errors: HC1 treating zone-weeks as independent,
zone-clustered (CR1, from statsmodels and from pyfixest), and a bootstrap that resamples zones. The regression with zone
and week fixed effects gives the 2 by 2 exactly, which the example checks. pyfixest's default CRV1 leaves the zone fixed
effects out of its small-sample correction; counted, it matches statsmodels. The point the prose draws from it: the HC1
error is too small for this design, and clustering by zone matches how the store was assigned."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np
import statsmodels.api as sm
from scipy import stats

from lib import did, report, world
from lib import panels as P

fixed = report.fixed
panel = P.panel("dark-store-rollout")
y, t_zones, c_zones, pre, post, fr = did.first_wave_two_by_two(panel).values()   # wave-1 zones, never-treated, weeks 40 to 59
G = len(t_zones) + len(c_zones)                       # zones: the clusters

# the 2 by 2 by hand, then the same estimate from the regression with zone and week fixed effects
att = did.two_by_two(y, t_zones, c_zones, pre, post)
X, y_reg = did.fixed_effects_design(fr)             # constant, the DiD term in column 1, zone and week dummies
hc1 = sm.OLS(y_reg, X).fit(cov_type="HC1")
cl = sm.OLS(y_reg, X).fit(cov_type="cluster", cov_kwds={"groups": fr["zone"]})
b_pf, se_pf = did.pyfixest_crv1(fr)                   # pyfixest's default small-sample option
_, se_full = did.pyfixest_crv1(fr, "full")            # zone fixed effects counted, as statsmodels counts them
assert abs(hc1.params[1] - att) < 1e-6 and abs(b_pf - att) < 1e-6   # regressions equal the 2 by 2

crit = stats.t.ppf(0.975, G - 1)                      # zones as clusters: t with G - 1 degrees of freedom
lo_b, hi_b = did.zone_bootstrap(lambda t, c: did.two_by_two(y, t, c, pre, post),   # the 2 by 2 on resampled zones
                                t_zones, c_zones, world.stream("analysis/cluster-by-zone/bootstrap"), B=500)
true_att = float((panel["mu1"] - panel["mu0"])[np.ix_(t_zones, post)].mean())

report.show("zones (n)", report.count(G))
report.show("zone-weeks in the regression (n)", report.count(len(y_reg)))
report.show("2 by 2 DiD, ATT for wave-1 zone-weeks, weeks 52 to 59, orders per zone-week", fixed(att, 2))
report.show("true effect (simulator), ATT for wave-1 zone-weeks, weeks 52 to 59, orders per zone-week",
            fixed(true_att, 3))
report.show("standard error, HC1, zone-weeks as independent, statsmodels", fixed(hc1.bse[1], 2))
report.show("standard error, zone-clustered, statsmodels", fixed(cl.bse[1], 2))
report.show("standard error, zone-clustered, by hand (lib.did, CR1)",
            fixed(did.cr1_se(X, y_reg - X @ cl.params, fr["zone"])[1], 2))
report.show("standard error, zone-clustered, pyfixest CRV1, default (zone fixed effects not counted)", fixed(se_pf, 2))
report.show("standard error, zone-clustered, pyfixest CRV1, fixed effects counted", fixed(se_full, 2))
report.show("interval, zone-clustered, statsmodels", report.interval(att - crit * cl.bse[1], att + crit * cl.bse[1], 2))
report.show("interval, zone bootstrap, percentile", report.interval(lo_b, hi_b, 2))
report.show(f"interval, HC1, t with {G - 1} degrees of freedom",
            report.interval(att - crit * hc1.bse[1], att + crit * hc1.bse[1], 2))
report.show("method", f"zone-clustered CR1 standard errors ({G} zones; t with {G - 1} degrees of freedom), "
                       "bootstrap over zones B = 500 within arms; regression from statsmodels and pyfixest equals the 2 by 2")
```

Output:

```text
zones (n): 24
zone-weeks in the regression (n): 480
2 by 2 DiD, ATT for wave-1 zone-weeks, weeks 52 to 59, orders per zone-week: 152.41
true effect (simulator), ATT for wave-1 zone-weeks, weeks 52 to 59, orders per zone-week: 173.095
standard error, HC1, zone-weeks as independent, statsmodels: 18.85
standard error, zone-clustered, statsmodels: 24.40
standard error, zone-clustered, by hand (lib.did, CR1): 24.40
standard error, zone-clustered, pyfixest CRV1, default (zone fixed effects not counted): 23.78
standard error, zone-clustered, pyfixest CRV1, fixed effects counted: 24.40
interval, zone-clustered, statsmodels: [101.93, 202.88]
interval, zone bootstrap, percentile: [107.87, 193.32]
interval, HC1, t with 23 degrees of freedom: [113.42, 191.39]
method: zone-clustered CR1 standard errors (24 zones; t with 23 degrees of freedom), bootstrap over zones B = 500 within arms; regression from statsmodels and pyfixest equals the 2 by 2
```

The clustering follows the assignment. The store went to whole zones, so the unit of noise is the zone. In this simulator a zone's noise is independent from week to week, so the gap between HC1 and the clustered error comes from effects that differ by zone: the store's effect scales with each zone's level, so a zone's weeks after the opening err in the same direction. In a real panel a zone's weeks can be correlated as well, which this simulator does not do. HC1 counts each zone-week as separate evidence, while the store was assigned to whole zones, so it is too small here. The HC1 standard error is 18.85, and the zone-clustered one is 24.40.

The intervals follow the same pattern. The clustered interval is [101.93, 202.88], and the zone bootstrap is [107.87, 193.32]. HC1 gives [113.42, 191.39], with the same t as the clustered interval, so the two widths differ only by their standard errors. All three contain the true ATT, and the HC1 interval is still the narrowest, which in this sample means it understates the uncertainty most.

With 24 zones, even the clustered error is rough. The clustered interval is a t interval with 23 degrees of freedom, and the bootstrap resamples only twelve zones in each arm, so few clusters make every clustered number less stable than the sample size suggests. The run also prints pyfixest's clustered standard error. Its default is 23.78, against the statsmodels value of 24.40, and the two libraries' coefficients agree. The gap comes from the small-sample correction. By default pyfixest leaves the zone fixed effects, which sit inside the clusters, out of that correction. Counted in full, its error is 24.40, the statsmodels value, and this chapter quotes that as the clustered error. With twelve zones in each arm, we would run a wild cluster bootstrap rather than the zone bootstrap here, since the zone bootstrap can give intervals that are too narrow with so few zones. This book doesn't run the wild bootstrap, because its package isn't pinned.

## Decisions on the first wave {#decisions-on-the-first-wave}

- **The comparison is the never-treated zones**, as [the two groups](#two-groups-and-two-periods) set out. Wave 2 opens in week 60, so through week 59 its zones would be valid not-yet-treated comparisons, unless they anticipated the store. The chapter keeps a group that never opens, so no anticipation of week 60 can enter, and it leaves not-yet-treated comparisons to [chapter 9](#group-time-effects-by-hand).
- **The event study omits week 43 and reports every lead with its interval**, as [the event study](#the-event-study) explains. The leads are not used to choose the design. They are read as evidence and reported beside the 2 by 2.
- **Errors cluster by zone, and the bootstrap resamples zones within each arm**, as [standard errors by zone](#standard-errors-by-zone) explains. The HC1 interval is printed for comparison and is not the one the chapter quotes.

**Working rule:** When a rollout's first wave was picked from the data, report the 2 by 2 beside its event study, with the joint test of the leads, and name the weeks that the leads cover. If the wave was chosen on those same weeks, expect the leads to be inflated by the choice. If the leads reject, don't quote the 2 by 2 as the effect: bound it, as [Rambachan and Roth](https://doi.org/10.1093/restud/rdad018) do, or move to a design that needs no parallel group, as in [chapter 10](#why-an-average-of-donors-fails).
