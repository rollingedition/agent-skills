---
title: "Causal Inference for Data Scientists"
chapter: "Read the effect at a threshold"
chapter_id: read-the-effect-at-a-threshold
book: causal-inference-for-data-scientists
edition: 2026.12.2
verified: 2026-12-23
edition_code: WBPH-H9P3
canonical: https://rollingedition.com/causal-inference-for-data-scientists/read-the-effect-at-a-threshold
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Read the effect at a threshold,” chapter 11 of Causal Inference for Data Scientists, Edition 2026.12.2, examples passed Dec 23, 2026. By Rolling Edition, https://rollingedition.com/causal-inference-for-data-scientists/read-the-effect-at-a-threshold. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Read the effect at a threshold

By the end of this chapter you can read what a rule does at its own line, using only the users near it. You'll fit a straight line on each side of the line and read the gap between the two fits where they meet it. You'll correct that gap for the curve that the straight lines miss, and see what such a correction cannot reach. You'll test whether users have moved across the line, and drop the users nearest it to see how much of the estimate they carried.

The app's delivery rule has one line in it. A basket of 4,000 cents or more ships with free delivery, and a smaller basket pays the fee. Nobody picks which side a user lands on, since the rule places each basket by its total. A user with a 3,990-cent basket and one with a 4,010-cent basket differ by 20 cents of basket, and only the second gets free delivery. So comparing users on the two sides can say what the rule does, without randomising anyone, if nothing else changes at the line. The catch is that the rule is visible to the users it sorts. A user with 3,700 cents can add an item and reach the line, and some of them do.

This is a **regression discontinuity** (RD): an estimate of the effect at a threshold of a running variable, from the units on either side of it. Here the running variable is the basket, in cents, and the threshold is the line. The quantity this chapter estimates is the **effect at the line**: how much free delivery changes the share of users who return, for baskets at the line, in the free-delivery scenario only. It is not the effect for every user, and the last section says why that matters.

The scenario has 60,000 users, each with one basket. The simulator has a known effect at the line, and the examples print it beside every estimate: 6.0%. No estimate from the data ever sees that number, so it is the only check on how far an estimate is off.

## Fit each side of the line at 4,000 cents {#a-sharp-line-at-4000-cents}

The rule has no exceptions, so the line is **sharp**: every user at or above it gets free delivery, and no user under it does. With a sharp line, the estimate is the gap between the two sides where they meet the line, so the outcome on each side has to be read at the line itself.

Take the users within a **bandwidth** of the line, a distance in cents on each side, and fit a straight line to the return indicator on each side. That is a **local linear fit**: local, because only the users inside the bandwidth count, and linear, because the fit is a line. Each fit's value at the line is its intercept, and the difference between the two intercepts is the estimate at the line. The window weights users by distance, so the users nearest the line count most.

Cattaneo, Idrobo and Titiunik, in their monograph, [*A Practical Introduction to Regression Discontinuity Designs: Foundations*](https://arxiv.org/abs/1911.09511) (2019), treat the local linear fit as the default point estimator in most applications. They warn that higher-order polynomials overfit and give unreliable results near the boundary, and at the line the boundary of each fit is the line itself. They also recommend choosing the bandwidth in a data-driven, automatic way, so that the choice is not a specification search. This chapter does not implement a data-driven choice. It uses three fixed bandwidths, 200, 400 and 600 cents, and asks how far the estimate moves across them.

Example `rd-by-hand` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2026.12.2:

```python
"""The local linear effect at the free-delivery line, by a fit on each side at bandwidths 200, 400 and 600 cents, each with
its count of users and its 95% interval, beside the simulator's effect at the line. The simulator's expected returns get
the 400-cent fit twice: as they are, and with the extra returns of the users who top up taken out. The figure draws the
binned return rates either side of the line, with the 400-cent fits (binned-outcomes)."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import rd, report, world
from lib.figures import save

LINE = world.LINE_CENTS                                   # free delivery at 4,000 cents or more
w = world.scenario("free-delivery-line")
x = w.observed["basket_cents"].astype(float)              # the running variable: the basket, in cents
y = w.observed["returned"].astype(float)                  # 1 if the user returned, 0 if not

truth = world.expected_difference("free-delivery-line", "effect at the line")
report.show("users, all baskets (n)", report.count(len(x)))
report.show("true effect (simulator), effect at the line, in percentage points", report.percent(truth))

for h in (200, 400, 600):
    r = rd.local_linear(x, y, LINE, h)                    # each side's intercept at the line, then the difference
    n = r["n_plus"] + r["n_minus"]
    report.show(f"users within {h} cents of the line (n)", report.count(n))
    report.show(f"local linear effect at the line, bandwidth {h} cents, in percentage points",
                f"{report.percent(r['effect'])} [{report.percent(r['lo'])}, {report.percent(r['hi'])}]")

# the same fit on the simulator's expected returns, one per user, so no sampling noise; the second takes out the extra
# returns of the users who top up (the bump the simulator adds to each buncher's return rate)
p = w.planted["p_return"]
p0 = p - world.RETURN_BUNCHER_BUMP * w.planted["buncher"]
report.show("expected local linear effect at the line (simulator), bandwidth 400 cents, in percentage points",
            report.percent(rd.local_linear(x, p, LINE, 400)["effect"]))
report.show("expected local linear effect at the line, top-up users' extra returns taken out (simulator), "
            "bandwidth 400 cents, in percentage points",
            report.percent(rd.local_linear(x, p0, LINE, 400)["effect"]))

# the figure: 100-cent bins of the observed rates, the h = 400 local linear fit on each side, and the users per bin
edges = np.arange(3000, 5001, 100)
fig, counts = rd.binned_figure(x, y, edges, LINE)
report.show("users in the 100-cent bin just above the line (n)", report.count(counts[list(edges).index(LINE)]))
save(fig, "binned-outcomes")
```

Output:

```text
users, all baskets (n): 60,000
true effect (simulator), effect at the line, in percentage points: 6.0%
users within 200 cents of the line (n): 3,960
local linear effect at the line, bandwidth 200 cents, in percentage points: 8.0% [0.5%, 15.5%]
users within 400 cents of the line (n): 6,257
local linear effect at the line, bandwidth 400 cents, in percentage points: 10.3% [5.1%, 15.6%]
users within 600 cents of the line (n): 8,583
local linear effect at the line, bandwidth 600 cents, in percentage points: 10.3% [6.1%, 14.6%]
expected local linear effect at the line (simulator), bandwidth 400 cents, in percentage points: 11.8%
expected local linear effect at the line, top-up users' extra returns taken out (simulator), bandwidth 400 cents, in percentage points: 6.0%
users in the 100-cent bin just above the line (n): 1,739
figure: figures/binned-outcomes.svg
```

Every bandwidth puts the estimate above the true effect of 6.0%, the value the simulator set. At 200 cents the estimate is 8.0% [0.5%, 15.5%], at 400 cents it is 10.3% [5.1%, 15.6%], and at 600 cents it is 10.3% [6.1%, 14.6%]. The 600-cent interval starts above the truth.

Users who top up to the line return more whatever the line does, and the fit at the line counts those extra returns as the line's. On the simulator's expected returns, the 400-cent fit gives 11.8%. With the top-up users' extra returns taken out, it gives 6.0%, the true effect, so the whole gap belongs to the top-up users. Every user who tops up lands between 4,000 and 4,149 cents, inside all three windows, so the bandwidth changes how much weight they carry, not whether they are in. The interval narrows because the window holds more users, from 3,960 within 200 cents of the line to 8,583 within 600 cents. This breaks the first assumption, which [what the estimate covers](#what-an-rd-estimates) states.

Figure 11.1 draws the binned shares of users who returned, in 100-cent bins of basket, with the 400-cent fit on each side and a dotted line at the free-delivery line. The gap between the two fitted lines at the dotted line is the 400-cent estimate.

*Figure 11.1. The share of users who returned, binned by 100 cents of basket, with a local linear fit on each side of the line.*

![The two fitted lines meet the free-delivery line at different heights, and the gap between them at the line is larger than the simulator's true effect](https://rollingedition.ai/books/causal-inference-for-data-scientists/2026.12.2/figures/binned-outcomes.svg)

**Working rule:** Report the estimate at the line at more than one bandwidth. When it moves a lot across them, say that the answer depends on the bandwidth, and do not report the one that looks best. A stable estimate across bandwidths is not evidence that the assumption holds: a bias from who sits at the line moves every bandwidth together, as here.

## Correct the bias and write the interval by hand {#bias-corrected-estimate}

The [local linear fit](#a-sharp-line-at-4000-cents) is a straight line, and a line cannot bend to follow a curve, so the estimate carries a bias at the line that depends on how the curve bends there. That is the bias the correction below is built for. Cattaneo, Idrobo and Titiunik show that the leading bias of a local linear estimator depends on the second derivatives of the regression functions. A conventional interval treats the estimate as if that bias were negligible. They warn that such an interval gives incorrect inferences unless the bias is negligible, and recommend a robust bias correction instead (section 4.3).

A **bias correction** subtracts an estimate of the bias from the conventional estimate. The one used here is the construction of Calonico, Cattaneo and Farrell, set out in the supplemental appendix to their paper on optimal bandwidth choice, sections S.2.2 and S.2.3 of [arXiv 1809.00236](https://arxiv.org/abs/1809.00236), which credits Calonico, Cattaneo and Titiunik (2014) with the robust correction. The bias estimate comes from a second fit, the **pilot**: a quadratic, one order higher than the straight line, fitted on each side with its own bandwidth. The pilot's curvature gives the bias, and the corrected estimate is the conventional one less that bias. Here the pilot bandwidth equals the bandwidth, so the ratio between them is one. The monograph's practical recipe sets the pilot equal to the bandwidth and picks that bandwidth to minimise mean squared error. This chapter keeps the first half and fixes the bandwidths.

The robust interval adds the variability of the bias estimate to the variance. The standard correction leaves that variability out, which is why it performs poorly in applications, Cattaneo, Idrobo and Titiunik report (section 4.3). The robust interval is therefore wider. The bandwidths here are fixed and chosen from no data, so this chapter claims no coverage for its intervals. In one sample, an interval either contains the true effect or does not, and that is all these examples can say.

Example `rd-bias-corrected` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2026.12.2:

```python
"""The effect at the free-delivery line at bandwidth 400 cents: the local linear estimate with its conventional interval, and
the bias-corrected estimate with its robust interval, with the pilot for the curvature equal to the bandwidth (lib/rd.py).
It prints the estimated bias correction, the corrected estimate at pilots of 300 and 600 cents as points only, and the
corrected estimate on the simulator's expected returns, beside the simulator's effect at the line. Bandwidths are fixed,
so no coverage claim is made."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

from lib import rd, report, world

LINE = world.LINE_CENTS
BANDWIDTH = 400          # cents on each side of the line
PILOT = 400              # the pilot bandwidth for the curvature, equal to the bandwidth (rho = 1)
w = world.scenario("free-delivery-line")
x = w.observed["basket_cents"].astype(float)
y = w.observed["returned"].astype(float)
expected = w.planted["p_return"]                          # the simulator's expected return per user (a truth)

truth = world.expected_difference("free-delivery-line", "effect at the line")
conv = rd.local_linear(x, y, LINE, BANDWIDTH)
bc = rd.bias_corrected(x, y, LINE, BANDWIDTH, b=PILOT)
n = conv["n_plus"] + conv["n_minus"]

report.show("users within 400 cents of the line (n)", report.count(n))
report.show("true effect (simulator), effect at the line, in percentage points", report.percent(truth))
report.show("conventional local linear effect, bandwidth 400 cents, in percentage points",
            f"{report.percent(conv['effect'])} [{report.percent(conv['lo'])}, {report.percent(conv['hi'])}]")
report.show("estimated bias correction, pilot 400 cents, in percentage points", report.percent(bc["bias"]))
report.show("bias-corrected effect, bandwidth 400 cents, pilot 400 cents, in percentage points",
            f"{report.percent(bc['effect'])} [{report.percent(bc['lo'])}, {report.percent(bc['hi'])}]")
report.show("robust interval width less conventional width, in percentage points",
            report.percent((bc["hi"] - bc["lo"]) - (conv["hi"] - conv["lo"])))

# points only: the prose needs the estimate at each pilot, not an interval for it
for pilot in (300, 600):
    r = rd.bias_corrected(x, y, LINE, BANDWIDTH, b=pilot)
    report.show(f"bias-corrected effect, bandwidth 400 cents, pilot {pilot} cents, in percentage points",
                report.percent(r["effect"]))

# the same correction on the expected returns, one per user, so no sampling noise
report.show("expected bias-corrected effect (simulator), bandwidth 400 cents, pilot 400 cents, in percentage points",
            report.percent(rd.bias_corrected(x, expected, LINE, BANDWIDTH, b=PILOT)["effect"]))
```

Output:

```text
users within 400 cents of the line (n): 6,257
true effect (simulator), effect at the line, in percentage points: 6.0%
conventional local linear effect, bandwidth 400 cents, in percentage points: 10.3% [5.1%, 15.6%]
estimated bias correction, pilot 400 cents, in percentage points: 2.8%
bias-corrected effect, bandwidth 400 cents, pilot 400 cents, in percentage points: 7.5% [-0.2%, 15.3%]
robust interval width less conventional width, in percentage points: 5.0%
bias-corrected effect, bandwidth 400 cents, pilot 300 cents, in percentage points: 6.7%
bias-corrected effect, bandwidth 400 cents, pilot 600 cents, in percentage points: 10.5%
expected bias-corrected effect (simulator), bandwidth 400 cents, pilot 400 cents, in percentage points: 11.2%
```

Fitted both ways, the window within 400 cents of the line, with 6,257 users, gives a conventional estimate of 10.3% [5.1%, 15.6%]. The correction that the pilot's curvature gives is 2.8%.

With a pilot at 400 cents, the bias-corrected estimate is 7.5% [-0.2%, 15.3%]. Its robust interval is wider than the conventional one by 5.0%.

The correction does move this sample's estimate, but not because the return curve bends. The simulator's expected returns are close to straight near the line, so there is almost no smoothing bias to remove. On them the correction takes the 400-cent estimate only from 11.8% to 11.2%.

In this sample the move to 7.5% [-0.2%, 15.3%] is mostly noise in the pilot's curvature. With a pilot of 300 cents the same correction gives 6.7%, and with 600 cents 10.5%. What keeps every estimate above the true effect is the users who top up, a bias that comes from who sits at the line, and no correction for curvature can remove it. The [density test](#bunching-at-the-line) in the next section shows them.

The robust interval's lower end is below zero, so in this sample it does not show a positive effect where the conventional one did. It is the honest interval here, and it does not make the estimate correct.

**Working rule:** When a bias-corrected estimate and a conventional one differ, quote the bias-corrected estimate with its robust interval. Run the correction at a second pilot too. When the estimate swings with the pilot, read the correction as noise in the curvature, not as a bias found. The correction removes curvature bias only, and the conventional interval leaves out the variability of the correction, so it understates the uncertainty.

## Test whether users pile up at the line {#bunching-at-the-line}

The estimate at the line assumes users cannot move across it, and here they can. Users who top up to reach the line are the book's **bunchers**, and their top-ups leave fewer baskets under the line and more over it. The word for that pile-up, bunching, comes from Saez (2010), who uses it for people at a kink in a budget set. A kink is a change of slope, and this line makes a jump, so the book uses the word for the pile-up at the line as its own term.

The **density test** looks for that pile-up as a jump in the density of the running variable at the line. McCrary's test, cited by the title of its 2006 working paper, *Manipulation of the Running Variable in the Regression Discontinuity Design: A Density Test*, is a Wald test that the log density jumps by zero at the line. The book's version reports McCrary's log ratio, with each side's density estimated from a local quadratic of the empirical distribution, the kind of smoothing Cattaneo, Jansson and Ma use, without binning the data first. Cattaneo, Idrobo and Titiunik date the test to McCrary's 2008 article and state the concern behind it: if units can systematically raise their score, the density above the cutoff is higher, and an RD with an abrupt change in counts at the cutoff is less credible (section 5.2).

The book's version takes its standard error from a bootstrap over users rather than from the analytic variance. The quadratic is the natural choice Cattaneo, Jansson and Ma name, and the default in their software. The chapter has a second reason for it: a line is least reliable at exactly the boundary the test looks across.

Example `bunching` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2026.12.2:

```python
"""Bunching at the free-delivery line, and the density test at the line by hand (lib/rd.py). It counts the observed baskets
from 3,400 to 3,999 cents and from 4,000 to 4,149 cents, and the simulator's natural baskets in the upper band before any
top-up. The density test runs on the observed baskets, then on the natural baskets, which have no jump, as the check
that the test is quiet when nothing bunches. Each log density ratio comes with its bootstrap interval over users and a
p-value from the normal approximation."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

import numpy as np

from lib import rd, report, world

LINE = world.LINE_CENTS
BANDWIDTH = 400          # cents on each side of the line
w = world.scenario("free-delivery-line")
x = w.observed["basket_cents"].astype(float)        # the observed baskets, with the top-ups
natural = w.planted["natural"].astype(float)        # the simulator's baskets before any top-up (a truth, printed only)

below = np.count_nonzero((x >= 3400) & (x < LINE))
above = np.count_nonzero((x >= LINE) & (x < 4150))
report.show("observed baskets from 3,400 to 3,999 cents (n)", report.count(below))
report.show("observed baskets from 4,000 to 4,149 cents (n)", report.count(above))
report.show("true natural baskets from 4,000 to 4,149 cents (simulator, before top-ups)",
            report.count(np.count_nonzero((natural >= LINE) & (natural < 4150))))

obs = rd.density_jump(x, LINE, BANDWIDTH, world.stream("analysis/bunching/density-observed"), reps=500)
lo, hi = obs["theta"] - rd.Z95 * obs["se"], obs["theta"] + rd.Z95 * obs["se"]
report.show("density test with the bunchers, log density ratio at 4,000 cents, bandwidth 400 cents",
            f"{report.fixed(obs['theta'], 3)} {report.interval(lo, hi, 3)} {report.p_value(obs['p'])}")

nat = rd.density_jump(natural, LINE, BANDWIDTH, world.stream("analysis/bunching/density-natural"), reps=500)
lo, hi = nat["theta"] - rd.Z95 * nat["se"], nat["theta"] + rd.Z95 * nat["se"]
report.show("density test without the bunchers (simulator), log density ratio at 4,000 cents",
            f"{report.fixed(nat['theta'], 3)} {report.interval(lo, hi, 3)} {report.p_value(nat['p'])}")
report.show("true jump in the density (simulator), natural baskets, log ratio", report.fixed(0.0, 3))
```

Output:

```text
observed baskets from 3,400 to 3,999 cents (n): 3,741
observed baskets from 4,000 to 4,149 cents (n): 2,593
true natural baskets from 4,000 to 4,149 cents (simulator, before top-ups): 999
density test with the bunchers, log density ratio at 4,000 cents, bandwidth 400 cents: 1.475 [1.355, 1.594] p < 0.001
density test without the bunchers (simulator), log density ratio at 4,000 cents: -0.017 [-0.145, 0.111] p = 0.794
true jump in the density (simulator), natural baskets, log ratio: 0.000
```

The band over the line, from 4,000 to 4,149 cents, holds 2,593 baskets, where the simulator's natural baskets, before any top-up, put 999. Under the line, from 3,400 to 3,999 cents, there are 3,741 baskets.

The density test on the observed baskets gives a log density ratio at the line of 1.475 [1.355, 1.594] p < 0.001. On the natural baskets, with the bunchers taken out, it gives -0.017 [-0.145, 0.111] p = 0.794. The true jump in the density (simulator) for the natural baskets is 0.000, which is zero by construction, because the simulator puts no jump there.

A log ratio is read through its exponential: the exponential of the value is the density on the right of the line over the density on the left of it. In this sample, the test is quiet when nothing bunches and loud when the bunchers are in the data. It measures the pile-up, not who formed it. It also looks only for a jump in the density at the line, so a test that finds none shows that the counts are smooth there, not that no user moved.

**Working rule:** Run the density test on the running variable before reading any estimate at the line. If it jumps, the users above the line are a mix of those the rule placed there and those who moved, and the estimate at the line answers a question about that mix. Report the [donut](#the-donut-design) estimate beside the full one, as the next section does.

## Drop the users near the line {#the-donut-design}

If the [bunchers](#bunching-at-the-line) are the trouble, the direct check is to drop the users nearest the line and fit again. Cattaneo, Idrobo and Titiunik name this the donut hole approach. It excludes the units near the cutoff, repeats the estimation on the rest, and uses the result as a sensitivity check even when no manipulation is suspected (section 5.4). The **donut design** is that check, with a **donut** of chosen width around the line. It costs two things: precision, because the fit runs on fewer users, and the extrapolation across the 150 cents on each side, which leans harder on the second assumption.

Example `donut` (Python 3.13.16 · numpy 2.5.5 · scipy 1.18.1), passing in Edition 2026.12.2:

```python
"""The effect at the free-delivery line with a donut: the users whose baskets fall within 150 cents of the line, on both
sides, are dropped, and the local linear fit at bandwidth 400 cents runs on the rest. The 150 cents is the scenario's
top-up band, the first 150 cents above the line. It prints each fit beside the other, with the count of users in its
window and its conventional 95% interval, and the simulator's effect at the line. The simulator's expected returns get
the same two fits, with no sampling noise (the expected lines)."""
import lib  # first, so threads and seeds are fixed before any numeric import
import lib.settings  # noqa: F401  (thread limits for numba and joblib)

from lib import rd, report, world

LINE = world.LINE_CENTS
BANDWIDTH = 400          # cents on each side of the line
DONUT = 150              # cents dropped on each side of the line
w = world.scenario("free-delivery-line")
x = w.observed["basket_cents"].astype(float)
y = w.observed["returned"].astype(float)

keep = rd.donut_keep(x, LINE, DONUT)
full = rd.local_linear(x, y, LINE, BANDWIDTH)
donut = rd.local_linear(x, y, LINE, BANDWIDTH, keep=keep)

truth = world.expected_difference("free-delivery-line", "effect at the line")
report.show("users dropped inside the donut, 150 cents each side (n)", report.count(int((~keep).sum())))
report.show("true effect (simulator), effect at the line, in percentage points", report.percent(truth))
for label, r in (("no donut", full), ("donut", donut)):
    n = r["n_plus"] + r["n_minus"]
    report.show(f"users within 400 cents of the line, {label} (n)", report.count(n))
    report.show(f"{label} effect at the line, bandwidth 400 cents, in percentage points",
                f"{report.percent(r['effect'])} [{report.percent(r['lo'])}, {report.percent(r['hi'])}]")

# the same two fits on the simulator's expected returns, one per user, so no sampling noise: a truth, printed beside
expected = w.planted["p_return"]
report.show("expected no donut effect at the line (simulator), bandwidth 400 cents, in percentage points",
            report.percent(rd.local_linear(x, expected, LINE, BANDWIDTH)["effect"]))
report.show("expected donut effect at the line (simulator), bandwidth 400 cents, in percentage points",
            report.percent(rd.local_linear(x, expected, LINE, BANDWIDTH, keep=keep)["effect"]))
```

Output:

```text
users dropped inside the donut, 150 cents each side (n): 3,356
true effect (simulator), effect at the line, in percentage points: 6.0%
users within 400 cents of the line, no donut (n): 6,257
no donut effect at the line, bandwidth 400 cents, in percentage points: 10.3% [5.1%, 15.6%]
users within 400 cents of the line, donut (n): 2,901
donut effect at the line, bandwidth 400 cents, in percentage points: 11.3% [-4.5%, 27.1%]
expected no donut effect at the line (simulator), bandwidth 400 cents, in percentage points: 11.8%
expected donut effect at the line (simulator), bandwidth 400 cents, in percentage points: 6.0%
```

Dropping every user within 150 cents of the line on both sides removes 3,356 users, and the fit at 400 cents runs on the rest. The 150-cent width comes from the scenario's design: the top-ups land in the first 150 cents above the line, as the counts in the bunching section suggest, and the 150 cents below is a symmetric choice. On real data, read the width off a histogram of the basket near the line, and report the estimate at more than one width.

Its fit at 400 cents, on 2,901 users, is 11.3% [-4.5%, 27.1%]. Without the donut, the same bandwidth, on 6,257 users, gives 10.3% [5.1%, 15.6%].

On the simulator's expected returns, the donut removes the whole push of the top-up users: the fit without it gives 11.8%, and the fit with it gives 6.0%. In this sample the donut estimate lands further from the true effect than the full fit does, and its interval is wide enough to hold both the true effect and zero.

**Working rule:** When the density test jumps, report the donut estimate beside the full-sample estimate, and say how many users the donut dropped. Read the wider interval as the price of dropping them, not as a failure of the donut.

## What the estimate covers {#what-an-rd-estimates}

Every estimate in this chapter is the effect at the line. It uses the users whose baskets fall inside the bandwidth. It says nothing directly about a user with a basket far from the line, or about a user who would never come near it. [Chapter 7](#late-is-not-ate) makes the same point about compliers: the local average treatment effect (LATE) is not the average treatment effect (ATE). The parallel has a limit. This line is sharp, so every user takes what the line assigns, chapter 7's split into compliers, always-takers and never-takers does not arise, and the group the estimate covers is the users at the line, including those who topped up to reach it.

The word *effect* is safe only once the assumptions are stated, and two carry the estimate. First, without free delivery, the share who return would change smoothly through the line: nothing about the users at the line would change there except through the rule. Second, a straight line within the bandwidth is close enough to the curve. The data cannot confirm either. Each user is seen with one basket, so no user is observed on both sides of the line with the same basket, and the density test checks only for a jump in the count of baskets at the line.

The simulator breaks the first assumption on purpose. Its natural baskets and its return curve are smooth through the line, but the users who top up return more whatever the line does, and all of them land above it, so the users at the line differ across it in more than the rule. That is the pile-up the density test finds and the push the [donut](#the-donut-design) removes. On a real line nothing says either way, which is why the density test and the donut come first. Under the assumptions, the difference free delivery makes at the line is the effect at the line, and the estimate answers that question for the users near the line. To read the estimate for everyone, an analysis would need another design, or a model that extends the fit away from the line on assumptions of its own. This book does not do either.

A close-election design, which compares the narrow winners and narrow losers of a vote, is another use of the same idea on real data, and this chapter runs none of it. The reference implementations for these methods are rdrobust and rddensity. Both are licensed under the GNU General Public License version 3 (GPL-3.0-only), so this book names them and neither runs nor copies them.

## Decisions on the threshold {#decisions-on-the-threshold}

The chapter made these decisions. Each one can be checked against an output.

- Name the estimand as the effect at the line, for the free-delivery scenario, and say which users it covers.
- Fit local lines at more than one fixed bandwidth, report every one, and read the spread as a sensitivity result.
- Quote the bias-corrected estimate with its robust interval, with the pilot equal to the bandwidth, and report how far it moves with the pilot.
- Run the density test before reading any estimate at the line. A jump means users moved across it.
- When the density jumps, show the donut estimate beside the full sample, and say how many users it dropped.

The book leaves two things open: choosing a bandwidth from the data, which this chapter does not do, and checking a live line for a pile-up, where the simulator planted its bunchers for the test to find.
