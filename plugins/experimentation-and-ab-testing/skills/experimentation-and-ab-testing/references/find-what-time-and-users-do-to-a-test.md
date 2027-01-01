---
title: "Experimentation and A/B Testing"
chapter: "Find what time and other users do to a test"
chapter_id: find-what-time-and-users-do-to-a-test
book: experimentation-and-ab-testing
edition: 2027.01.3
verified: 2027-01-01
edition_code: V4T2-Q9YD
canonical: https://rollingedition.com/experimentation-and-ab-testing/find-what-time-and-users-do-to-a-test
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Find what time and other users do to a test,” chapter 9 of Experimentation and A/B Testing, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/experimentation-and-ab-testing/find-what-time-and-users-do-to-a-test. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Find what time and other users do to a test

This chapter separates an effect that fades, or grows, from the effect that a change keeps once users have settled into it. It then measures what happens when one user's treatment reaches other users through a shared resource, and it picks a design that measures the effect that the team will ship. Every design here is run on simulated data, and each run is read against its own truth.

The redesigned home feed drew more orders in its first days than in its fourth week, and the product lead needs to know what it will draw once users have settled into it. The delivery discount that helped its treated users made every courier in their city a little later, so a test that gives the discount to some users may not measure what shipping it to every user would do. [Chapter 1's seventh rough item](#what-is-still-rough) left the first question open and did not raise the second.

## Novelty and primacy {#novelty-and-primacy}

A change's effect isn't fixed on the day that users first meet it. A novelty effect is the part of a change's effect that comes from its being new: it starts high and fades as users get used to it. A test that ends too early can then overstate what the change will do in the long run. A primacy effect is the opposite: it starts low and grows as users learn the change. A test read after two weeks reads whatever the change is doing at that point, which may be one of these and not the lasting effect. Sadeghi and colleagues define both terms and build a long-term estimator for them with a difference-in-differences method ([Sadeghi et al., 2022](https://doi.org/10.1080/00401706.2022.2124309)). This chapter's example does not use that estimator. It reads each day's treatment and control means directly.

The home feed's test gives established users their first look on day 0, and lapsed users come back over the first week. Each user's days since first exposure run from their own first look, so the same calendar day can be an early day for one user and a late day for another.

Example `effect-by-exposure-day` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""Home-feed's effect on orders per user, by day since each user's first exposure and by calendar day, against the truth.

The 56-day test gives 30,000 established users their first look on day 0 and 10,000 lapsed users on days 0 to 6. Each
day's effect is the treatment mean minus the control mean of that day's completed orders, as a share of control's mean.
The days-since-exposure lines carry the point: each day's interval is wider than the truth's whole fall.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

import numpy as np

from lib import designs, world
from lib.figures import ACCENT, INK, new_figure, save

NAME = "home-feed"
SHOW = 28  # days 0 to 27 after exposure, and calendar days 0 to 27
run = world.run_experiment(NAME)
pop = run.population
control, treated = world.EXPERIMENTS[NAME].arms
designs.split_gate(run.labels, (control, treated), (0.5, 0.5))

# Truth: expected completed orders per user on days 0 to 33 (a user first exposed on day 6 reaches day 33 at offset 27).
truth_days = np.arange(34)
expected = designs.expected_by_day(NAME, pop.users, pop.first_exposure, truth_days)
orders = run.observed.orders.T  # (days, users), days -28 to 55
zeros = np.zeros(len(pop.first_exposure), dtype=np.int64)
offsets = np.arange(SHOW)
series = {}
for label, first in (("days since exposure", pop.first_exposure), ("calendar day", zeros)):
    est = designs.column_relatives(designs.at_offsets(orders, run.days, first, offsets), run.labels, control, treated)
    truth = designs.truth_at_offsets(expected, truth_days, first, offsets, control, treated)
    designs.print_effects(label, est, truth)
    series[label] = (est, truth)
assert series["days since exposure"][1][0] > series["days since exposure"][1][-1], "novelty decays in the planted truth"

fig, (left, right) = new_figure(columns=2)
for ax, (label, (est, truth)) in zip((left, right), series.items()):
    rels = np.array([r.rel for r in est])
    lows = np.array([r.low for r in est])
    highs = np.array([r.high for r in est])
    ax.errorbar(offsets, rels, yerr=[rels - lows, highs - rels], fmt="o", ms=3, color=ACCENT, ecolor=ACCENT, lw=0.8)
    ax.plot(offsets, truth, color=INK, linestyle="--", label="true effect (simulator)")
    ax.axhline(0, color=INK, lw=0.6)
    ax.set_xlabel(label)
left.set_ylabel("orders per user, relative to control")
right.legend(loc="upper right")
save(fig, "effect-by-days-since-exposure")
```

Output:

```text
split check (SRM), p: 0.025
days since exposure  0: +7.0% (95% interval [-3.3%, +17.3%]), n = 19,776 and 20,224; true effect (simulator) +8.0%
days since exposure  1: +4.8% (95% interval [-5.3%, +15.0%]), n = 19,776 and 20,224; true effect (simulator) +7.2%
days since exposure  2: +12.0% (95% interval [+1.5%, +22.5%]), n = 19,776 and 20,224; true effect (simulator) +6.5%
days since exposure  3: +11.2% (95% interval [+1.0%, +21.4%]), n = 19,776 and 20,224; true effect (simulator) +5.9%
days since exposure  4: +12.0% (95% interval [+1.7%, +22.3%]), n = 19,776 and 20,224; true effect (simulator) +5.5%
days since exposure  5: -0.2% (95% interval [-9.7%, +9.3%]), n = 19,776 and 20,224; true effect (simulator) +5.1%
days since exposure  6: -1.2% (95% interval [-11.7%, +9.3%]), n = 19,776 and 20,224; true effect (simulator) +4.8%
days since exposure  7: -2.9% (95% interval [-12.6%, +6.8%]), n = 19,776 and 20,224; true effect (simulator) +4.6%
days since exposure  8: -5.6% (95% interval [-15.4%, +4.2%]), n = 19,776 and 20,224; true effect (simulator) +4.4%
days since exposure  9: +1.1% (95% interval [-8.7%, +11.0%]), n = 19,776 and 20,224; true effect (simulator) +4.3%
days since exposure 10: +0.6% (95% interval [-9.0%, +10.3%]), n = 19,776 and 20,224; true effect (simulator) +4.2%
days since exposure 11: -0.9% (95% interval [-10.5%, +8.6%]), n = 19,776 and 20,224; true effect (simulator) +4.1%
days since exposure 12: +8.9% (95% interval [-1.1%, +18.8%]), n = 19,776 and 20,224; true effect (simulator) +4.0%
days since exposure 13: +2.0% (95% interval [-8.4%, +12.4%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 14: -6.4% (95% interval [-16.0%, +3.1%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 15: -1.2% (95% interval [-11.0%, +8.6%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 16: +3.7% (95% interval [-6.4%, +13.8%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 17: +2.7% (95% interval [-7.5%, +12.8%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 18: +11.3% (95% interval [+1.0%, +21.6%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 19: -0.8% (95% interval [-10.3%, +8.7%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 20: -7.1% (95% interval [-17.0%, +2.8%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 21: +1.8% (95% interval [-8.2%, +11.8%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 22: +0.7% (95% interval [-9.1%, +10.4%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 23: +6.7% (95% interval [-3.6%, +17.1%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 24: -3.6% (95% interval [-13.2%, +6.0%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 25: -0.8% (95% interval [-10.1%, +8.6%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 26: +1.6% (95% interval [-8.0%, +11.2%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
days since exposure 27: +2.4% (95% interval [-8.2%, +12.9%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day  0: +10.0% (95% interval [-0.5%, +20.4%]), n = 19,776 and 20,224; true effect (simulator) +6.3%
calendar day  1: +11.1% (95% interval [+0.5%, +21.7%]), n = 19,776 and 20,224; true effect (simulator) +5.9%
calendar day  2: +6.8% (95% interval [-3.5%, +17.1%]), n = 19,776 and 20,224; true effect (simulator) +5.6%
calendar day  3: +9.5% (95% interval [-0.5%, +19.5%]), n = 19,776 and 20,224; true effect (simulator) +5.4%
calendar day  4: +3.1% (95% interval [-6.5%, +12.7%]), n = 19,776 and 20,224; true effect (simulator) +5.3%
calendar day  5: -0.7% (95% interval [-10.3%, +8.8%]), n = 19,776 and 20,224; true effect (simulator) +5.2%
calendar day  6: +2.0% (95% interval [-8.7%, +12.8%]), n = 19,776 and 20,224; true effect (simulator) +5.2%
calendar day  7: +0.6% (95% interval [-9.3%, +10.6%]), n = 19,776 and 20,224; true effect (simulator) +4.9%
calendar day  8: +0.2% (95% interval [-10.0%, +10.4%]), n = 19,776 and 20,224; true effect (simulator) +4.6%
calendar day  9: +4.5% (95% interval [-5.5%, +14.6%]), n = 19,776 and 20,224; true effect (simulator) +4.4%
calendar day 10: -2.4% (95% interval [-11.7%, +6.9%]), n = 19,776 and 20,224; true effect (simulator) +4.3%
calendar day 11: +5.6% (95% interval [-4.3%, +15.4%]), n = 19,776 and 20,224; true effect (simulator) +4.2%
calendar day 12: +3.3% (95% interval [-6.3%, +12.9%]), n = 19,776 and 20,224; true effect (simulator) +4.1%
calendar day 13: -2.5% (95% interval [-12.8%, +7.8%]), n = 19,776 and 20,224; true effect (simulator) +4.0%
calendar day 14: -3.4% (95% interval [-13.0%, +6.1%]), n = 19,776 and 20,224; true effect (simulator) +4.0%
calendar day 15: +1.1% (95% interval [-8.7%, +11.0%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day 16: +2.1% (95% interval [-7.8%, +12.0%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day 17: +2.1% (95% interval [-8.0%, +12.2%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day 18: +2.4% (95% interval [-7.5%, +12.2%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day 19: +2.2% (95% interval [-7.4%, +11.9%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day 20: -2.6% (95% interval [-13.0%, +7.8%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day 21: +5.9% (95% interval [-4.3%, +16.1%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day 22: -1.2% (95% interval [-10.9%, +8.5%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day 23: +3.8% (95% interval [-6.3%, +14.0%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day 24: -1.0% (95% interval [-10.7%, +8.8%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day 25: -2.4% (95% interval [-11.6%, +6.8%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day 26: +4.6% (95% interval [-5.2%, +14.3%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
calendar day 27: -0.1% (95% interval [-10.9%, +10.6%]), n = 19,776 and 20,224; true effect (simulator) +3.9%
figure: figures/effect-by-days-since-exposure.svg
```

Each day appears twice in this run, once counted from each user's first exposure and once by calendar day. Each line gives the estimate with its 95% interval, the two arm sizes, and the simulator's expected effect for that day. The split check for a sample-ratio mismatch (SRM) comes first, at p 0.025, which clears the book's threshold for a broken split, so the check finds no broken split.

Single days are too noisy to trace the fall that the simulator planted. The truth falls across the window, and the estimates do not follow it day by day. In each reading, n is control then treatment. Day 0 reads +7.0% (95% interval [-3.3%, +17.3%]), n = 19,776 and 20,224; true effect (simulator) +8.0%. Day 8 reads -5.6% (95% interval [-15.4%, +4.2%]), n = 19,776 and 20,224; true effect (simulator) +4.4%, so its estimate is below zero while its truth is positive. Day 27 reads +2.4% (95% interval [-8.2%, +12.9%]), n = 19,776 and 20,224; true effect (simulator) +3.9%. Each day's interval is wider than the whole fall in the truth, so one day cannot show the shape. The calendar-day lines show the same problem.

Figure 9.1 draws each day's estimate as a dot with its interval, with the truth as a dashed line. The left panel counts from each user's first exposure and the right panel counts calendar days.

*Figure 9.1. Each day's relative effect in percent, with its interval, against the expected effect (dashed), by days since exposure (left) and calendar day (right).*

![Two panels of dots with intervals: each day's estimate of the home feed's effect lies with its interval, and a dashed line for the true effect starts higher on the left and falls more smoothly than the dots](https://rollingedition.ai/books/experimentation-and-ab-testing/2027.01.3/figures/effect-by-days-since-exposure.svg)

The simulator plants a novelty effect, which the decaying truth shows, and no primacy effect. The run's single days are too noisy to show either. What the run shows is that single days are too noisy to read the shape. The next section pools the days into a window, the one that the team would have read.

## Two weeks against the long run {#two-weeks-against-the-long-run}

[Chapter 1's](#the-app-and-the-question) reorder-button test ran for two weeks and was read once, after the fortnight. Its estimate describes the first fortnight after each user's exposure. A team that ships on such a reading is betting that the fortnight stands for the long run, and that bet is only as good as the fortnight's fit to the rest.

Whole weeks are the convention [chapter 4](#whole-weeks-and-the-plan) gives for a test's length, and the two-week window in this section keeps to it.

Example `two-week-vs-long-run` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""Home-feed's two-week estimate against the 8-week estimate and the planted long-run effect, in relative orders per user.

Each user's two weeks run from their own first exposure (days 0 to 13 after it); the 8-week window is the whole 56-day
test. The long-run truth is the planted effect after the novelty has faded; each window's own truth is printed beside it.
The two-week line, beside its window's truth and the long run's, carries the point.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

import numpy as np

from lib import designs, plans, world

NAME = "home-feed"
run = world.run_experiment(NAME)
pop = run.population
control, treated = world.EXPERIMENTS[NAME].arms
designs.split_gate(run.labels, (control, treated), (0.5, 0.5))

days = np.arange(56)
expected = designs.expected_by_day(NAME, pop.users, pop.first_exposure, days)
orders = run.observed.orders.T  # (days, users), days -28 to 55
zeros = np.zeros(len(pop.first_exposure), dtype=np.int64)
windows = {
    "two weeks from exposure": (pop.first_exposure, 0, 14),
    "8 weeks (all 56 test days)": (zeros, 0, 56),
}
long_run = plans.load_truth(NAME)["truth"]["orders_per_user"]["long_run_relative"]
print(f"true effect (simulator), long run: {designs.pct(long_run)}")

estimates = {}
window_truths = []
for label, (first, start, length) in windows.items():
    values = designs.in_window(orders, run.days, first, start, length)
    r = designs.relative(values[run.labels == control], values[run.labels == treated])
    truth = designs.truth_relative(
        designs.in_window(expected[control], days, first, start, length),
        designs.in_window(expected[treated], days, first, start, length))
    estimates[label] = r
    window_truths.append(truth)
    print(f"{label}: {designs.relative_text(r)}; true effect (simulator), this window: {designs.pct(truth)}")

# The two-week window's planted truth sits above the long run: novelty is still in it. One run's interval is wider
# than that gap, so the estimate alone does not show it.
assert window_truths[0] > long_run, "novelty is in the two-week window's truth"
```

Output:

```text
split check (SRM), p: 0.025
true effect (simulator), long run: +4.0%
two weeks from exposure: +3.4% (95% interval [-0.5%, +7.3%]), n = 19,776 and 20,224; true effect (simulator), this window: +5.2%
8 weeks (all 56 test days): +3.1% (95% interval [-0.0%, +6.3%]), n = 19,776 and 20,224; true effect (simulator), this window: +4.2%
```

Three estimates sit side by side here, all in relative orders per user: the two-week estimate, the eight-week estimate that uses the whole test, and the long-run truth from the plan. The split check passes first. The two-week estimate is +3.4% (95% interval [-0.5%, +7.3%]), n = 19,776 and 20,224; true effect (simulator), this window: +5.2%, where n is control then treatment. The eight-week estimate is +3.1% (95% interval [-0.0%, +6.3%]), n = 19,776 and 20,224; true effect (simulator), this window: +4.2%. The long-run truth is +4.0%.

Each window has its own truth, because a user's first fortnight carries more novelty than the test as a whole. The two-week window's truth is above the long run's, and that gap is the novelty still in the window. The two-week estimate sits below its own window's truth, and its interval includes the long-run truth. So this run does not show the overshoot that a fading novelty would predict, where the two-week estimate lands above the long run. This run cannot show it. The interval is wide enough to hide the gap that the window's truth implies, and seeing that gap needs more users, or repeated runs of the test, than this example makes.

The eight-week estimate uses all of the test's days, and its interval also includes the long-run truth. It averages more days of the same users, so it is not a separate check on the two-week estimate, and the run does not show that it is closer to the long run.

**Working rule:** Report a two-week estimate under its own window, with that window's truth beside it when the simulator has one, and say that the long run may differ. A test read once, after the first fortnight, is a read of that fortnight. [Chapter 10](#ship-iterate-or-stop) makes its call on that basis.

## Holdouts and surrogates {#holdouts-and-surrogates}

Neither window in [the last section](#two-weeks-against-the-long-run) reaches the long run, and two designs exist to reach it. In product experiments, a holdout is a small share of users, chosen at random, who don't get a change after it launches to everyone else, often for months. Comparing them with the rest estimates the change's long-term effect. A holdout answers the long-run question directly, because its users are still on the old experience when the team reads the change later.

The other design uses a stand-in. A surrogate metric is a short-term measure chosen to stand in for a long-term outcome that takes too long to observe, such as early activity for a year's spending. It's a sound guide only if a change's effect on it predicts the effect on the outcome. A surrogate answers the question sooner, using a measure that moves within weeks, and the price is an assumption about how well that measure stands in for the outcome. Hohnhold and colleagues report that a short-term effect is not always predictive of the long-term effect, because users change how they behave once a product has launched ([Hohnhold et al., 2015](https://doi.org/10.1145/2783258.2788583)).

Surrogacy is the assumption that a treatment affects a long-term outcome only through earlier measurements, called surrogates. An effect on something quick to measure, such as first-month use, can stand in for the effect on yearly revenue only if the assumption holds. It is the key assumption among those that Athey and colleagues state for a surrogate index to recover the long-run effect. In their terms, the primary outcome must be independent of the treatment once the surrogates are known ([Athey et al., 2026](https://doi.org/10.1093/restud/rdaf087)). That is a stronger claim than "the surrogate correlates with the outcome," and it is the one a team has to check. A 2026 preprint by Chen reports that a surrogate's coverage collapses when that condition fails, though the index is efficient when it holds ([Chen, 2026](https://arxiv.org/abs/2609.30528)). That is a single author's simulation, not a settled result.

A 2026 workshop of experts gave a view that is judgement, not measurement: a single short-run effect on the long-run metric is often hard to beat, and "there is no substitute for a well-run long-term experiment" ([Sigerson et al., 2026](https://arxiv.org/abs/2608.08043)). Zhang and colleagues compare surrogate decisions with long-run decisions over 200 A/B tests at one company, and report that they mostly agree. The study uses one company's data, and this book reads it as a caution ([Zhang et al., 2023](https://arxiv.org/abs/2311.11922)).

No example in this chapter runs a holdout or a surrogate. The eight-week window in [the previous section](#two-weeks-against-the-long-run) is the chapter's own long-run check, and it is only as good as the test that produced it.

## Users who share couriers {#users-who-share-couriers}

The delivery discount raises a different problem from the home feed's: its users aren't alone. Interference, in an experiment, is when one user's outcome depends on which version other users get, such as when they share the same couriers. Comparing the groups then may not show what giving the change to everyone would do. SUTVA is the assumption that this doesn't happen. Strictly, that is SUTVA's no-interference part, the one that this chapter needs. A test that compares arm with arm is fair only when each user's outcome depends on their own arm and not on how others were assigned. Johari and colleagues state the assumption as the observation on one unit being unaffected by the particular assignment of treatments to the other units ([Johari et al., 2022](https://doi.org/10.1287/mnsc.2021.4247)).

In the delivery discount, the other units are the couriers. The simulator is built so that a treated user's extra orders load the couriers that control users in the same city also use. That load reaches control users as surely as treated ones, so it shows between a world in which everyone has the discount and one in which nobody does, not between the arms of one test. Johari and colleagues analyse this kind of two-sided market, and their result is a model result, not a measurement: which randomisation is biased depends on whether demand or supply is the constraint. Where supply is the constraint, randomising customers is biased; in a highly demand-constrained market, in their model's limit, it is not ([Johari et al., 2022](https://doi.org/10.1287/mnsc.2021.4247)). The simulator's couriers are shared within a city, so the app is the kind of market that their result describes; the book doesn't test their model. The user-level estimate is the right answer to a narrower question, and the next section shows the gap to the one that the team decides on.

## The user-level estimate {#the-user-level-estimate}

The user-level estimate randomises users and reads each user's orders. It answers a question the team can ask of a test: what does giving the discount to these users do to their orders? It does not answer the question that the team will decide on, which is what shipping the discount to every user does, once couriers are shared. Those are different quantities, and the simulator gives each a truth. A team that reads the user-level effect as the global one is reading the wrong quantity, and the example in this section shows how far apart the two are.

Before you read the output, decide whether a test that gives the discount to some users should find the same effect as shipping it to everyone.

Example `user-level-vs-global` (Python 3.13.16 · matplotlib 3.11.2 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""A user-level test of delivery-discount against the global effect of shipping it to everyone.

The discount's extra orders load the couriers, so delivery slows for everyone in the treated users' cities, and the
slower delivery cuts orders. The hour-12 lines carry the point: the two worlds differ, and the arms of one test can't.
Figure: delivery minutes per order by hour, for both worlds and both arms.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

import numpy as np

from lib import designs, stats, world
from lib.figures import ACCENT, MUTED, new_figure, save

NAME = "delivery-discount"
PEAK = 12  # the hour profile's lunch peak (plan 3.3)
run = world.run_experiment(NAME)
control, treated = world.EXPERIMENTS[NAME].arms
designs.split_gate(run.labels, (control, treated), (0.5, 0.5))

obs = run.observed
orders = obs.orders.sum(axis=1).astype(float)  # per user, over the 14 test days
est = designs.relative(orders[run.labels == control], orders[run.labels == treated])
print(f"user-level estimate, orders per user: {designs.relative_text(est)}")

# Truth: the user-level population's expected means, and the all-treated and all-control worlds.
user_c, user_t = world.expected_means(NAME, "orders_per_user")
user_truth = user_t / user_c - 1
global_truth = world.global_worlds(NAME)["relative"]
print(f"true effect (simulator), user-level: {designs.pct(user_truth)}")
print(f"true effect (simulator), global: {designs.pct(global_truth)}")
print(f"user-level truth minus global truth: {100 * (user_truth - global_truth):+.1f} percentage points")

peak = stats.difference(designs.minutes_per_order_at(obs, run.labels == control, PEAK),
                        designs.minutes_per_order_at(obs, run.labels == treated, PEAK))
per_hour = {arm: designs.minutes_by_hour(obs, run.labels == arm) for arm in (control, treated)}
worlds = designs.world_minutes_by_hour(NAME)  # expected values, truth only
assert (worlds["all treated"] >= worlds["all control"]).all(), "the all-treated world should never be faster"
print(f"true delivery minutes per order at hour {PEAK} (simulator): all control {worlds['all control'][PEAK]:.1f} min, "
      f"all treated {worlds['all treated'][PEAK]:.1f} min, all treated minus all control {designs.signed_minutes(worlds['all treated'][PEAK] - worlds['all control'][PEAK])} min")
print(f"within-test gap at hour {PEAK}, treatment minus control: {designs.signed_minutes(peak.diff)} min "
      f"(95% interval [{designs.signed_minutes(peak.low)}, {designs.signed_minutes(peak.high)}]), "
      f"n = {peak.n_a:,} and {peak.n_b:,} user-days")

fig, ax = new_figure()
ax.plot(np.arange(24), worlds["all control"], color=MUTED, linestyle="--", label="all control (simulator)")
ax.plot(np.arange(24), worlds["all treated"], color=ACCENT, linestyle="--", label="all treated (simulator)")
ax.plot(np.arange(24), per_hour[control], color=MUTED, label="control in the test")
ax.plot(np.arange(24), per_hour[treated], color=ACCENT, label="treatment in the test")
ax.set_xlabel("hour of the user-day")
ax.set_ylabel("delivery minutes per order")
fig.legend(loc="outside upper center", ncol=2)
save(fig, "delivery-time-by-hour")
```

Output:

```text
split check (SRM), p: 0.865
user-level estimate, orders per user: +7.3% (95% interval [+3.4%, +11.2%]), n = 20,017 and 19,983
true effect (simulator), user-level: +8.0%
true effect (simulator), global: +4.0%
user-level truth minus global truth: +4.0 percentage points
true delivery minutes per order at hour 12 (simulator): all control 28.2 min, all treated 29.8 min, all treated minus all control +1.7 min
within-test gap at hour 12, treatment minus control: 0.0 min (95% interval [-0.2, +0.2]), n = 931 and 1,026 user-days
figure: figures/delivery-time-by-hour.svg
```

Here the user-level test of the delivery discount, randomised by user, is read against its truths. The split check passes at p 0.865, and the user-level estimate is +7.3% (95% interval [+3.4%, +11.2%]), n = 20,017 and 19,983, where n is control then treatment.

Its truth for the user-level population is +8.0%.

The global effect, in an experiment, is the difference between the average outcome if everyone got the change and the average if nobody did. It's what launching to everyone would do, and a test that treats only some users can miss it when users affect one another. The global truth comes from two other worlds, one where everyone is treated and one where everyone is in control, computed over all the app's users in the two simulated worlds: it is +4.0%. The gap between the two truths is +4.0 percentage points.

The estimate is close to the user-level truth, and its interval includes both truths. So this run does not separate the two by its interval. What it shows is that the quantity that a user-level test can estimate and the quantity that the team needs differ by the gap between two truths, which the simulator states in advance. The global truth is labelled as a truth, not as an estimate, and no test in this example produces it.

Delivery time, hour by hour, is where the courier load shows, but not between the arms of one test. Treated and control users in a city share its couriers, so the extra orders slow both arms alike, and the gap between arms is zero by construction. The printed gap at the lunch hour is 0.0 min (95% interval [-0.2, +0.2]), n = 931 and 1,026 user-days, where n is control then treatment, and what little it shows comes from the cities and days on which each arm's orders fell. The gap is between worlds: all control 28.2 min, all treated 29.8 min, all treated minus all control +1.7 min. No sample size shows that gap in a comparison of arms. Only a comparison of worlds, or of whole cities treated and untreated, can show it, and [cities as clusters](#cities-as-clusters) prices that design. Figure 9.2 draws the two worlds as dashed lines and the test's two arms as solid ones, for every hour of the day.

*Figure 9.2. Delivery minutes per order at each hour of the user-day, in the all-control and all-treated worlds (simulator, dashed) and in the test's two arms (solid).*

![Delivery minutes per order for each hour of the day: the all-treated world's dashed line lies on or above the all-control world's, and the test's control and treatment lines lie on top of each other](https://rollingedition.ai/books/experimentation-and-ab-testing/2027.01.3/figures/delivery-time-by-hour.svg)

**Working rule:** A user-level test of a change that shares a resource reports its user-level effect, labelled as that. A decision to ship to everyone needs the global effect, and a design that randomises whole groups estimates something closer to it, at a price in units.

## Cities as clusters {#cities-as-clusters}

The [user-level estimate](#the-user-level-estimate) can't reach the global effect, so the design has to move to a larger unit. Cluster randomisation is an experiment design that assigns whole groups, such as cities or schools, to treatment or control instead of assigning individuals. It is used when people in the same group could affect each other's results. Here the groups are cities. A [switchback](#switchbacks) assigns each city's time blocks instead, alternating arms. When a change reaches a whole market at once, the market is the unit. This book covers cities that can be randomised. When they can't, and a change reaches them in waves, the analysis compares the cities that got it with the cities that waited: [Causal Inference for Data Scientists](https://rollingedition.com/causal-inference-for-data-scientists/s/two-groups-and-two-periods) covers that comparison, and [its chapter on waves](https://rollingedition.com/causal-inference-for-data-scientists/s/staggered-adoption-and-two-way-fixed-effects) covers a rollout that arrives in waves. [Chapter 3](#pick-the-unit-of-randomisation) said that this chapter works with cities for that reason, at the price of far fewer units than users.

The price is the design effect. A city's users share the city's conditions, so their orders are correlated within the city, even when the correlation is small. Hemming and colleagues give the variance inflation factor for clusters of fixed size as one plus the cluster size minus one, times the intracluster correlation ([Hemming et al., 2011](https://doi.org/10.1186/1471-2288-11-102)). The design effect is that factor, and the users that a user-randomised test needs are multiplied by it:

```
design effect = 1 + (users per city - 1) × ICC
```

The intracluster correlation (ICC) is the share of a measure's total variation that lies between groups rather than within them, such as between schools. The higher it is, the less new information each extra member of a group adds. Here the measure is a user's orders, and the groups are the cities. A small ICC still matters when a city holds many users, because the product of the two is what counts.

Example `cluster-power` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""Users a 5% orders-per-user effect needs when users are randomised, and when whole cities are (3 cities).

The inputs come from 14 simulated days of reorder-button's population at baseline. The city design's inflation is the
design effect 1 + (m - 1) x ICC, with m the users in a city and ICC the share of variance that lies between cities.
The `cities per arm` lines and the two three-city power lines carry the point: a longer test makes each city bigger,
not more numerous.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

import numpy as np

from lib import designs, stats, world

WEEKLY_USERS = world.EXPERIMENTS["reorder-button"].population_size // 2  # 40,000 users in a fortnight, so 20,000 a week
SIMS = 2_000
users = world.population("reorder-button").users
orders = world.simulate(users, np.arange(14))["baseline"].orders.sum(axis=1).astype(float)
mean, sd = orders.mean(), orders.std(ddof=1)
delta = 0.05 * mean  # a 5% relative effect, as an absolute difference
print(f"orders per user over 14 days: mean {mean:.3f}, sd {sd:.3f}, n = {len(orders):,}")

icc = designs.icc_oneway(orders, users.city)
icc_low, icc_high = designs.icc_interval(orders, users.city)
m = len(orders) / 3  # the average city's users
design_effect = 1 + (m - 1) * icc
print(f"city ICC: {icc:.5f} (95% interval [{icc_low:.5f}, {icc_high:.5f}]), users per city: {m:,.0f}")
print(f"design effect: {design_effect:.1f} (from {1 + (m - 1) * icc_low:.1f} to {1 + (m - 1) * icc_high:.1f} "
      f"over the ICC's interval)")

user_n = stats.sample_size_means(delta, sd)  # per arm, randomised by user
city_n = user_n * design_effect  # per arm, randomised by city
print(f"user-randomised: {user_n:,.0f} users per arm, {2 * user_n:,.0f} in all, {2 * user_n / WEEKLY_USERS:.1f} weeks "
      f"at {WEEKLY_USERS:,} new users a week")
print(f"city-randomised: {city_n:,.0f} users per arm, so {city_n / m:.1f} cities per arm at {m:,.0f} users per city")
# The limit as a city grows: the design effect tends to m x ICC, so cities per arm tend to user_n x ICC.
print(f"cities per arm with unlimited users per city: {user_n * icc:.1f}")

# Three cities: each simulated test treats one city and leaves two, and tests the three city means. Users per city
# scale with the weeks; the per-user SD and the ICC are held at their 14-day values.
power = {}
for weeks in (2, 8):
    wins = designs.cluster_power(3, sd, delta, icc, weeks * WEEKLY_USERS / 3, SIMS, world.stream("example/cluster-power"))
    power[weeks] = wins
    print(f"city-randomised, 3 cities, {weeks} weeks: power {designs.share_text(round(wins * SIMS), SIMS)} "
          f"of simulated tests at a 5% effect")
assert city_n > user_n, "clustering by city needs more users than randomising by user"
assert power[8] < 0.8, "three cities stay underpowered at eight weeks"
```

Output:

```text
orders per user over 14 days: mean 0.594, sd 1.151, n = 40,000
city ICC: 0.00093 (95% interval [0.00020, 0.03811]), users per city: 13,333
design effect: 13.4 (from 3.6 to 509.1 over the ICC's interval)
user-randomised: 23,537 users per arm, 47,074 in all, 2.4 weeks at 20,000 new users a week
city-randomised: 314,694 users per arm, so 23.6 cities per arm at 13,333 users per city
cities per arm with unlimited users per city: 21.8
city-randomised, 3 cities, 2 weeks: power 137 of 2,000 (6.8%, [5.8%, 8.0%]) of simulated tests at a 5% effect
city-randomised, 3 cities, 8 weeks: power 134 of 2,000 (6.7%, [5.7%, 7.9%]) of simulated tests at a 5% effect
```

The inputs are fourteen days of simulated orders from `reorder-button`'s population at baseline, not chapter 4's pre-test window, so the user count here is not chapter 4's count. The example prints the mean and spread of orders per user, then the ICC and the design effect that follows from it: 0.00093 (95% interval [0.00020, 0.03811]), users per city: 13,333. Three cities estimate the ICC poorly. Its interval is wide. The design effect is 13.4 (from 3.6 to 509.1 over the ICC's interval), and the cities-per-arm count rests on the point estimate. The cities also differ in size, and the formula uses the average city.

Users randomised by user need 23,537 users per arm, 47,074 in all, 2.4 weeks at 20,000 new users a week, by [chapter 4's formula](#sample-size-by-formula). Randomised by city, they need 314,694 users per arm, so 23.6 cities per arm at 13,333 users per city. The design effect holds the size of each city fixed, so the price is paid in cities, not in weeks. Even with unlimited users in each city, the test would need 21.8 cities in each arm, because a longer test makes each city bigger, not more numerous.

A city test with only three cities, one treated and two in control, comes next. The test compares the three city means. At two weeks the three-city test gives power 137 of 2,000 (6.8%, [5.8%, 8.0%]) of simulated tests at a 5% effect, and at eight weeks power 134 of 2,000 (6.7%, [5.7%, 7.9%]) of simulated tests at a 5% effect. Four times the users in each city leaves the power where it was. More users only sharpen each city's mean, and the noise that remains is the cities' own levels. The simulation draws new city means for each test, which approximates the cities' own levels as they vary from test to test. Kahan and colleagues find that few clusters inflate false-positive rates, and that small-sample corrections bring them back ([Kahan et al., 2016](https://doi.org/10.1186/s13063-016-1571-2)). This example applies no such correction, and it reports power, not error rates.

## Switchbacks {#switchbacks}

A switchback is an experiment that turns a change on and off over time in the same place, such as a city, in random order, and compares the on and off periods. It's used when users in one place affect each other. Here each city gets the delivery discount on some of its days and not others, so every city has both arms.

A block, in an experiment that switches whole markets between versions over time, is the unit that gets one version, such as one city for one day. All users in it see the same thing, which limits how much users of one version affect users of the other. In this section, a block is one city's day. Each city's blocks are assigned to arms in random order, with half treated, and each block's orders per user is one observation. The schedule is fixed before any data arrives, so the switchback example prints no split check: there are no assigned counts to check.

The sharp null is the hypothesis that a change has no effect on any single unit, not only that the average effect is zero. If it holds, every outcome would have been the same under any other assignment, and randomisation tests rely on that. In a switchback, it says that the change has no effect at any time point. Bojinov and colleagues propose an exact test for it. Their test resamples the assignment paths from the schedule's known mechanism, and their intervals come from a separate asymptotic result ([Bojinov et al., 2023](https://doi.org/10.1287/mnsc.2022.4583)). The book's test does the same. It re-draws the schedule many times from the mechanism that drew it, with half of each city's days treated, and counts how often a re-drawn schedule gives an estimate at least as far from zero as the real one. The simulator carries nothing from one day into the next, so no block needs dropping. The estimate compares blocks within the same city and the same day: a fit with one level for each city and one for each day (city and day fixed effects), so that the cities' levels and the days' shared swings drop out of the comparison. Its interval is a t interval from that fit.

Example `switchback` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""A switchback of delivery-discount, analysed as it was drawn: within city and day, with its p-value from re-drawing the schedule.

A block is one city's day, the simulator's time unit. The schedule is fixed before the data, so it prints no split
check. The courier loads follow the schedule, so the switchback's courier effects are in its own blocks. The estimate
and p lines carry the point.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

import numpy as np

from lib import designs, stats, world

DAYS = 14
rng = world.stream("example/switchback")
schedule = designs.switchback_schedule(len(world.CITIES), DAYS, rng)
print(f"blocks per arm by schedule: treated {schedule.sum()}, control {(~schedule).sum()} "
      f"(city by day, {schedule.size} blocks)")

full = world.make_users()
control, switchback = designs.switchback_arms(schedule, full.city, multiplier=1.08)  # delivery-discount's direct effect
tables = world.simulate(full, np.arange(DAYS), (control, switchback),
                        world.Scenario(np.zeros(world.N_USERS, dtype=np.int64), (switchback,)))
values = designs.block_values(tables, full.city, schedule, "control", "switchback")

est = designs.switchback_fit(values, schedule)
redraws = 2_000
p = designs.schedule_p(values, schedule, rng, redraws)
print(f"switchback estimate (city and day fixed effects), orders per user: {designs.pct(est.rel)} "
      f"(95% interval [{designs.pct(est.low)}, {designs.pct(est.high)}]), n = {est.n_b:,} treated and {est.n_a:,} control blocks")
print(f"randomisation p ({redraws:,} re-drawn schedules): {designs.p_text(p)}")
print(f"true effect (simulator), global: {designs.pct(world.global_worlds()['relative'])}")
```

Output:

```text
blocks per arm by schedule: treated 21, control 21 (city by day, 42 blocks)
switchback estimate (city and day fixed effects), orders per user: +3.3% (95% interval [+1.1%, +5.5%]), n = 21 treated and 21 control blocks
randomisation p (2,000 re-drawn schedules): 0.005
true effect (simulator), global: +4.0%
```

The switchback of the delivery discount runs for fourteen days. Its schedule gives treated 21, control 21 (city by day, 42 blocks). Analysed within city and day, the estimate is +3.3% (95% interval [+1.1%, +5.5%]), n = 21 treated and 21 control blocks. Re-drawing the schedule gives a p-value of 0.005, and the simulator's global truth is +4.0%.

Analysed as it was drawn, this switchback separates the discount's effect from zero, and its interval includes the global truth. Comparing all treated blocks with all control blocks, and ignoring city and day, would leave the cities' levels and the daily swings in the noise. The analysis, as much as the number of blocks, sets how much a switchback can say.

A 2026 preprint by Liu and Zhong gives randomisation tests for carryover and for non-anticipation under a switchback ([Liu and Zhong, 2026](https://arxiv.org/abs/2602.23257)). This chapter does not reproduce them.

## Carryover and wash-out {#carryover-and-wash-out}

The [switchback](#switchbacks) design assumed that each block stands alone. That holds only when the courier load from one block clears before the next. Carryover is the effect of one condition of an experiment lasting into the period when the next one is being measured. It matters in experiments that switch the same place or person back and forth, because it blurs the difference between the two. When the load does not clear, the estimate for each block mixes its own arm with the arm before it.

A wash-out period is a stretch of time left out of an experiment's analysis right after a switch between treatment and control. It gives the effects of the previous condition time to fade, so less of them leaks into the next one. In a switchback, it is the start of each block that follows a switch.

The app's simulator starts its couriers fresh each day, so it has no backlog to carry from one block to the next. To see carryover, this example uses a small queue model that is separate from the simulator. It runs eight cities over four weeks in four-hour blocks, and a share of the unserved courier work carries into the next hour. In this model the change acts only through the backlog that it leaves, so every effect arrives an hour or more late. The model's own truth is the effect of treating every hour against no hour, on the same orders.

Example `carryover` (Python 3.13.16 · numpy 2.6.0 · pandas 3.1.2 · pytest 9.2.0 · scipy 1.18.1 · statsmodels 0.15.0 · tea-tasting 2.0.0), passing in Edition 2027.01.3:

```python
"""A switchback of a courier change with and without a one-hour wash-out, on a small queue model.

The model is separate from the app's simulator, which has no courier backlog carried from one time block into the next.
Blocks are four hours; the wash-out drops the first hour of each block that follows a switch.
"""
import lib  # first: fixes threads and seeds before any numerical library loads

import numpy as np

from lib import designs, stats, world

CITIES, BLOCK, HOURS = 8, 4, 24 * 28
CAPACITY, CARRY, TRAVEL, WORK = 60.0, 0.5, 25.0, 0.8  # units an hour, share of backlog kept, minutes, treated work
rng = world.stream("example/carryover")
schedule = designs.switchback_schedule(CITIES, HOURS // BLOCK, rng)
orders = rng.poisson(57.0, size=(CITIES, HOURS)).astype(float)
treated_hour = np.repeat(schedule, BLOCK, axis=1)
minutes = designs.courier_backlog_minutes(orders, np.where(treated_hour, WORK, 1.0), CAPACITY, CARRY, TRAVEL)
truth = designs.global_minutes_effect(orders, CAPACITY, CARRY, TRAVEL, WORK)  # the same orders: common random numbers
print(f"true effect (queue model): {designs.signed_minutes(truth)} min")

biases = {}
for label, wash in [("no wash-out", 0), ("one-hour wash-out", 1)]:
    treated, control, dropped = designs.block_means(minutes, orders, schedule, BLOCK, wash)
    est = stats.difference(control, treated)
    biases[wash] = est.diff - truth
    print(f"switchback, {label}: {designs.minutes_text(est)}")
    print(f"bias, {label}: {designs.signed_minutes(biases[wash])} min")
    print(f"share of orders dropped, {label}: {dropped:.1%}")
assert abs(biases[1]) < abs(biases[0]), "the wash-out should shrink the carryover bias"
```

Output:

```text
true effect (queue model): -1.2 min
switchback, no wash-out: -0.8 min (95% interval [-0.9, -0.7]), n = 672 treated and 672 control blocks
bias, no wash-out: +0.4 min
share of orders dropped, no wash-out: 0.0%
switchback, one-hour wash-out: -1.1 min (95% interval [-1.2, -1.0]), n = 672 treated and 672 control blocks
bias, one-hour wash-out: +0.1 min
share of orders dropped, one-hour wash-out: 12.7%
```

A switchback with no wash-out is compared with one that drops the first hour of each block that follows a switch, on the same queue model. The queue model's true effect is -1.2 min. With no wash-out, the estimate is -0.8 min (95% interval [-0.9, -0.7]), n = 672 treated and 672 control blocks. Its bias, which is the estimate less the truth, is +0.4 min. Nothing is dropped in this arm: 0.0%.

With the one-hour wash-out, the estimate is -1.1 min (95% interval [-1.2, -1.0]), n = 672 treated and 672 control blocks. Its bias is +0.1 min. The wash-out costs 12.7% of orders. In this run the no-wash-out interval excludes the truth, so the carryover bias shows in the interval as well as in the point estimate. The intervals treat each block as independent, although the backlog links neighbouring blocks in a city. The wash-out's interval includes the truth. Only the wash-out changes between the two estimates, so the smaller bias is the wash-out's doing. One run cannot show how often the wash-out closes the gap.

The wash-out has a price, and the example prints it in orders, not in time. The drop applies only at switches, so a schedule that switches often gives up more orders. The team has to decide whether the drop is worth the lower bias, and it should write that decision into the plan before the test. A drop that the plan leaves out is a result the team must explain, not skip.

The same risk appears between one user's sessions when a test assigns sessions, as [chapter 3's session split](#split-by-session) did. What a user saw in one session can change what they do in the next, so one user's sessions aren't independent, and a session-randomised test has carryover between them. This chapter names that risk and does not run it.

**Working rule:** When a block's arm can act on the next block, drop the start of each block that follows a switch, and print the orders that the drop removes beside the estimate. A wash-out with no printed cost is not a design the team can defend.

## When time and sharing mislead {#when-time-and-sharing-mislead}

A readout that reads the first two weeks of a change, and nothing else, reports the fortnight. If the change fades, the team ships on an effect that is already fading. The fix is a longer window, or a plan that names the long-run check before the test, and a readout that says which window it reads.

A user-level readout of a change that shares a resource reports the effect on the users it reached. The team may read that as the effect of shipping, and then the readout misses the courier load that the global effect includes. The fix is to say which effect the readout estimates, and to design for the one that the decision needs.

A switchback analysed as if its blocks were unrelated, pooling cities and days, leaves the cities' levels and the days' swings in its noise. A team that then reads the p-value alone may call the change flat. The fix is to analyse within city and day, as the schedule was drawn, to take the p-value from re-drawing that schedule, and to print the block count and the interval beside it.

A wash-out chosen for its bias, without a printed drop, can look free. The fix is the drop in orders, printed next to the estimate, because that cost is what the decision depends on.

## Decisions on time and interference {#decisions-on-time-and-interference}

Each choice in this section names what a readout reads, what it estimates and what its design costs. Each is made before the data arrive, so the readout can be held to it. The first and third items are the promises that [chapter 10's readout](#ship-iterate-or-stop) keeps. The rest are design choices that this chapter's examples price in orders, cities or blocks, and a readout that leaves out the price has not made the choice.

- A test reads its effect under its own window, and the readout names that window and says the long run may differ ([two weeks against the long run](#two-weeks-against-the-long-run)).
- A long-run check is named in the plan before the test: a holdout, or a surrogate whose condition is stated and checked ([holdouts and surrogates](#holdouts-and-surrogates)).
- A user-level estimate is labelled as the user-level effect, and a decision to ship is read against the global effect ([the user-level estimate](#the-user-level-estimate)).
- A design for a market-wide change counts its cities, and it prints its design effect with the cities per arm that it needs, because more weeks don't add cities ([cities as clusters](#cities-as-clusters)).
- A switchback is analysed within city and day, as its schedule was drawn, with its p-value from re-drawing that schedule, and it reports its block count, its interval and that p together ([switchbacks](#switchbacks)).
- A wash-out is chosen with its cost in orders printed beside its bias ([carryover and wash-out](#carryover-and-wash-out)).

A test's reading belongs to its window and to its unit. Time shows when the window is wider than the effect's first weeks, and sharing shows when the unit is as wide as what users share; both are priced before the data arrive.
