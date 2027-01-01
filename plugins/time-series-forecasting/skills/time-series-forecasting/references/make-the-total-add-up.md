---
title: "Time Series Forecasting"
chapter: "Make the total add up"
chapter_id: make-the-total-add-up
book: time-series-forecasting
edition: 2027.01.1
verified: 2027-01-01
edition_code: 1597-9JHX
canonical: https://rollingedition.com/time-series-forecasting/make-the-total-add-up
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Make the total add up,” chapter 7 of Time Series Forecasting, Edition 2027.01.1, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/time-series-forecasting/make-the-total-add-up. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Make the total add up

You'll forecast the total demand of thirty clients two ways, choose between the two on decision windows, and split that total into client shares using only the history before each cutoff.

The supplier sets its one day-ahead purchase of power against the total demand of its clients, not against any one of them. [Chapter 6](#one-model-for-many-clients) forecast each client, and the total can be built from those forecasts or forecast on its own. This chapter asks whether the two agree, and which one to trust. Both are scored on the same windows as before, so the comparison is fair. The examples use Chapter 6's clients, windows and scale, so each number here is printed by an example you can run.

## Why the total needs a check {#why-the-total-needs-a-check}

Two forecasts of one quantity can disagree, because they are made by different routes. Here the quantity is the total demand of the thirty clients (`ALL30`) in each hour. One route adds up thirty client forecasts. The other fits one model to the total series. Both read the same readings, but each fails in its own way. The sum carries every client's error into the total. The total model sees only the total's own pattern, and the clients' separate patterns can disappear inside it.

The check matters because the supplier buys against the total, not against each client, and a total can miss even when every client is forecast well, if the clients' errors lean the same way in the same hour. The chapter therefore asks two questions, in order. First, do the parts add up to the whole in the data? Second, is a total forecast better than the sum of the parts on the windows that matter?

Coherent forecasts add up across the levels of a hierarchy: the forecasts for the parts, such as each store, sum to the forecast for the whole. Forecasts made separately for each level usually don't. Here the parts are the clients, and the whole is their total. Hyndman and Athanasopoulos's [*Forecasting: Principles and Practice*, 3rd ed., chapter 11](https://otexts.com/fpp3/hierarchical.html) names several ways to make forecasts coherent, and two matter here.

*Bottom-up* forecasting is a way to forecast a hierarchy, such as stores within regions: forecast every series at the lowest level, then add the forecasts up for each higher level. The totals then always agree with their parts. Here the lowest level is the clients, and the only level above them is the total.

*Top-down* forecasting is a way to forecast a hierarchy, such as stores within regions: forecast the total at the top, then divide it among the parts by proportions, often taken from past data. The parts then always add up to the total. Here the parts are the clients again. This chapter uses the two names only in those senses.

Coherence is a constraint, not a measure of accuracy. A total that adds up can still be worse than one that does not. So this chapter scores the total and each client separately, and it never accepts a forecast because its parts agree.

The book builds both totals by hand, in pandas, rather than with `hierarchicalforecast`. The hierarchy has one level, so each route is one sum or one split, and the runtime stays small. A method that combines the two routes optimally does exist. MinT, short for minimum trace, is a method for making forecasts at different levels of a hierarchy add up. It adjusts them all together, using how their errors vary together, so that the sum of their expected squared errors is as small as possible, assuming that the forecasts are unbiased. For that it needs the covariance matrix of the forecast errors ([Wickramasuriya, Athanasopoulos and Hyndman, 2019](https://doi.org/10.1080/01621459.2018.1448825); an open working paper is at [robjhyndman.com/papers/mint.pdf](https://robjhyndman.com/papers/mint.pdf)). Estimating that matrix is a project of its own, and this chapter does not take it on.

**Working rule:** Forecast the total both ways whenever a decision depends on it. Score both on the same windows, against the total and against each client. Keep the method that wins on the decision windows, and never accept a total because its parts add up.

## Sum the client forecasts {#sum-the-client-forecasts}

The bottom-up total is the sum, hour by hour, of the thirty client forecasts that [Chapter 6](#one-model-for-many-clients) made. For each cutoff, one global model forecasts every client for the next 24 hours, with lags 24 and 168 and the client identifier that Chapter 6 kept. The total's forecast for an hour is the sum of the thirty values for that hour. With `c` a client and `t` an hour, the rule is `total(t) = sum over c of forecast(c, t)`.

The sum adds up by construction, so the check that matters is on the data. The total series has to equal the sum of the thirty readings in every hour, or every score is measured against the wrong number. The exception is the clock-change hours. A clock-change flag sets a client's reading to missing, so the total is missing at 01:00 on Mar 31, 2013 and Mar 30, 2014, the gap hours, and at 01:00 on Oct 27, 2013 and Oct 26, 2014, the repeat hours.

Every score below is measured against the total, so the total has to match its parts first. The first example builds both totals and scores them, and its last lines check that match in each clock-free hour.

Example `total-bottom-up-and-direct` (Python 3.13.16 · holidays 0.111 · lightgbm 4.7.0 · mlforecast 1.1.0 · numpy 2.6.0 · pandas 2.3.3 · statsforecast 2.1.1 · utilsforecast 0.2.17), passing in Edition 2027.01.1:

```python
"""Forecasts the total of the thirty clients two ways, bottom-up (the sum of the client forecasts) and direct (one model on the
total), and chooses between them on the four decision windows by MAE on the total. The choice rests on the two decision-window
MAE lines; the standard cutoffs then report both beside seasonal naive, and the last two lines check the total and the scale."""
import pandas as pd

from lib.baselines import seasonal_scale
from lib.electricity import load
from lib.panel import ALL30, DECISION_CUTOFFS, check_decision_hours
from lib.scoring import actual_hours, score_windows
from lib.settings import EVAL_CUTOFFS, show
from lib.totals import (DIRECT_SCALED, METHODS, TOTAL, direct_windows, plain_mae, pooled_mae, total_checks,
                        total_forecasts, total_frame, total_scale_rows)

raw = load(ALL30)
total = total_frame(raw)  # the hourly sum of the thirty clients, after the start rule; missing in a clock-change hour
dec, cut = pd.to_datetime(DECISION_CUTOFFS), pd.to_datetime(EVAL_CUTOFFS)

dec_actual = actual_hours(total, dec)
# the direct model here uses the target setting the book chose: DIRECT_SCALED is False, so the direct total is unscaled
dec_mae = pooled_mae(dec_actual, total_forecasts(raw, dec), ["bottom-up", "direct"])
# the direct model's MAE with its target scaled (True) and unscaled (False)
direct_setting = {s: pooled_mae(dec_actual, direct_windows(raw, dec, scaled=s), ["direct"])["direct"]
                  for s in (True, False)}
# stops the run if the constant no longer names the setting with the lower MAE
if direct_setting[DIRECT_SCALED] != min(direct_setting.values()):
    raise ValueError("DIRECT_SCALED is not the target setting with the lower MAE on the decision windows")
show("decision cutoffs", len(dec))
# raises if a decision hour is a Portuguese holiday or reaches the held-out week; the count is printed for the record
show("decision holiday hours", check_decision_hours(dec_actual))
show("MAE bottom-up, decision windows", dec_mae["bottom-up"])
show("MAE direct, decision windows", dec_mae["direct"])
show("MAE direct with a scaled target, decision windows", direct_setting[True])
show("chosen direct target", "unscaled" if not DIRECT_SCALED else "scaled")
# the bottom-up total without the client identifier, which Chapter 6 also tried
show("MAE bottom-up without identifier, decision windows", plain_mae(raw, dec))
show("chosen total method", dec_mae.idxmin())

# the scale reads the readings before the first standard cutoff, and no later ones
scale = total_scale_rows(raw, cut[0])
scored, per_client = score_windows(actual_hours(total, cut), total_forecasts(raw, cut), METHODS, scale)
show("scored hours", len(scored))
# seasonal_scale returns one value per unique_id, so [TOTAL] picks the total's
show("MASE scale of the total", seasonal_scale(scale)[TOTAL])
for model in METHODS:
    show(f"MAE {model}", (scored["y"] - scored[model]).abs().mean())
for model in METHODS:
    show(f"MASE {model}", per_client.loc[TOTAL, model])
show("MAE bottom-up without identifier", plain_mae(raw, cut))
# the first cutoff is passed as first_cutoff; the scale check then runs on every cutoff in cut
for label, value in total_checks(raw, cut[0], cut).items():
    show(label, value)
```

Output:

```text
decision cutoffs: 4
decision holiday hours: 0
MAE bottom-up, decision windows: 1267.47
MAE direct, decision windows: 1678.62
MAE direct with a scaled target, decision windows: 1705.71
chosen direct target: unscaled
MAE bottom-up without identifier, decision windows: 1383.29
chosen total method: bottom-up
scored hours: 72
MASE scale of the total: 2689.26
MAE SeasonalNaive: 3639.41
MAE bottom-up: 2985.88
MAE direct: 3423.11
MASE SeasonalNaive: 1.35
MASE bottom-up: 1.11
MASE direct: 1.27
MAE bottom-up without identifier: 2837.66
clock-free hours where the total differs from the sum of the thirty clients: 0
scale changes after poisoning readings from each scored cutoff: 0
```

In every hour without a clock-change flag, the total equals the sum of the thirty clients. The check counts 0 hours that differ.

The clock-change hours need one more rule. The total is missing in those hours, but the forecast is not. Each forecast window still produces a value for every labelled hour, so the output grid has no holes that a downstream table would have to fill. The scoring refuses a forecast hour that has no reading, so a masked hour cannot be scored as a zero. No scored window in this chapter holds one.

The start rule applies to each client before the sum. A late starter's zeros before its first reading are not demand, so the rule drops them, as [Chapter 4](#meet-the-late-starters) showed for one client. The rule does not change the total, because a zero adds nothing to a sum, and a client that has not started contributes nothing either. The check above shows it. The rule does change each client's own forecast, because a model fitted on those zeros would learn them as low use.

The bottom-up total inherits the clients' errors, good and bad. Chapter 6 found that the model beats seasonal naive for 23 of the thirty clients on the standard cutoffs, and does worse for the rest. The comparison later in the chapter measures how much of that error reaches the total.

Only means add. The mean of a sum is the sum of the means, because expectation is linear. The median of a sum is not, in general, the sum of the medians, and the same holds for other quantiles. They add only in special cases, such as errors that move together perfectly. So the bottom-up total is a point forecast. A range for the total cannot be built by adding the clients' ranges. Chapter 8 returns to this for the intervals.

**Working rule:** Sum the client forecasts hour by hour, after checking that the total series equals the sum of its readings in every hour without a clock-change flag. Apply the start rule to each client before the sum, so no client's model is fitted to its zeros. Treat the sum as a point forecast, and do not take the sum of the clients' medians as the median of the total.

## Forecast the total directly {#forecast-the-total-directly}

In this book, the direct total is a forecast of a group's total made by one model fitted to the total's own history, instead of by adding up forecasts for each member. Here the group is the thirty clients, and that history is the total's readings of the 1,344 hours before the cutoff, which is 8 weeks, the same length as the clients' histories. Each client's history is cut by the start rule, its clock-change hours are filled from its own neighbours, as [Chapter 3](#mark-clock-change-hours-as-missing) does, and the readings are summed by hour. The total's history therefore has no missing hour.

The model uses the features the clients use. Its inputs are the total's readings 24 and 168 hours earlier, so no input comes from the day being forecast. Its target is the total as it is, not scaled. [Chapter 6](#score-thirty-clients-on-the-same-cutoffs) scales each client's target, because one model over clients of different sizes would otherwise fit the large ones. A single total has no such mix, so that reason does not carry over. On the decision windows, the unscaled target has the lower error, 1678.62 kWh against 1705.71 kWh with the target scaled, as [the first example](https://github.com/rollingedition/book-time-series-forecasting/blob/2680e1ee6bab9ea8350fd602592bef6b6329b173/examples/total-bottom-up-and-direct.py) shows, so the direct model uses it. The model is fitted once per cutoff, on that cutoff's history only, and it forecasts the next 24 hours. It is a LightGBM regressor inside mlforecast 1.1.0, with the settings of [Chapter 5](#measure-what-each-feature-adds).

The two totals differ in how they are built. The bottom-up total comes from one global model that forecasts every client, and the direct total from one model that forecasts the sum. The lags and the other settings are the same. The target scaling differs, and the decision windows choose it for the direct model alone.

The total is usually smoother than any client, because the clients' peaks partly cancel in the sum. A model fitted to a smoother series has less of its own noise to learn, which can help the direct total. The comparison later in the chapter tests whether it does on these windows, and the answer is not the one the smoothness suggests.

The model sees the total only through its history. It does not see which client a reading came from, or which client moved the total. That is the trade the direct method makes. It gets one smooth series and loses the clients' separate shapes. The bottom-up method keeps those shapes and must add thirty errors together.

Seasonal naive on the total is the baseline that both must beat. It forecasts each hour as the same hour the day before, as in [Chapter 2](#three-baselines-to-beat), applied to the total's history. It is scored on the same windows and against the same scale.

**Working rule:** Forecast the total directly with the clients' features, from the total's own history before each cutoff, and choose the target's scaling on the decision windows. Use the same windows for both methods, and score each against seasonal naive on the total. Report both methods, and not only the one you built.

## Compare the two totals {#compare-the-two-totals}

On the four decision windows, the [bottom-up total](#sum-the-client-forecasts) has the lower error, so it is the method chosen. Those windows are [Chapter 5's](#choose-on-decision-windows) four ordinary days before the held-out week, used only to choose: Nov 25, Nov 26, Dec 2 and Dec 3, 2014. [Chapter 6](#identify-each-client) chose the client identifier on the same days. Each method is scored by MAE on the total, and bottom-up's MAE there is 1267.47 kWh, against 1678.62 kWh for the [direct total](#forecast-the-total-directly). The example refuses to run if a decision hour falls on a Portuguese holiday, and it counts 0 such hours.

The standard cutoffs, Dec 29 to Dec 31, 2014, are the report. They are not used to choose. On these three windows the total has 72 scored hours. Its [MASE scale](#scale-errors-with-mase) is the mean absolute change between readings a day apart, taken over every reading before Dec 29, 2014, with the clock-change hours masked. That is the rule for a MASE scale from [Chapter 2](#take-the-mase-scale-from-history), as [Chapter 6](#score-thirty-clients-on-the-same-cutoffs) applies it to each client, here applied to the total, and it comes to 2689.26 kWh.

| Method | MAE (kWh) | MASE |
| --- | --- | --- |
| Seasonal naive | 3639.41 | 1.35 |
| Bottom-up | 2985.88 | 1.11 |
| Direct | 3423.11 | 1.27 |

MAE and MASE rank the methods alike here. MAE is in kilowatt hours, so it reads as the average cost of an hour's error. [MASE](#scale-errors-with-mase) divides each error by the same scale, so on one series it is only a constant multiple of MAE. Its use is across series. [Chapter 6](#score-thirty-clients-on-the-same-cutoffs) needs it to compare clients of very different sizes, and the total sits beside them on the same footing.

On the standard cutoffs the direct total beats seasonal naive on the total, but by a smaller margin than the bottom-up total does, as the MASE column of the table shows.

A method wins on the decision windows when its error is lower there, and the standard cutoffs then either confirm that or contradict it. For the total, the standard cutoffs confirm the choice, since bottom-up is lower on both window sets. That agreement is why the chapter recommends bottom-up for the total, with some confidence. Agreement counts only when the two sets are separate, and they are. The four decision windows all fall before Dec 25, 2014, the first day of the held-out week, and the standard cutoffs are the last three days of that week. No decision reads a standard cutoff.

The identifier is where the two window sets disagree. On the decision windows, the bottom-up total without the identifier has an MAE of 1383.29 kWh, against 1267.47 kWh with it, so the identifier lowers the total's error there, as the per-client MASE in [Chapter 6](#identify-each-client) does on the same windows. On the standard cutoffs the plain total has an MAE of 2837.66 kWh, and the total with the identifier has 2985.88 kWh. The standard cutoffs therefore favour the plain total. The book reports that and does not act on it, because Chapter 6 kept the identifier on per-client MASE, and the decision windows are the ones that choose. A supplier that doubts four decision windows should add decision windows before Dec 25, 2014, and decide again on those, not on the standard cutoffs.

**Working rule:** Choose a method on the decision windows, by the measure you will report. Report the same measure on the standard cutoffs beside seasonal naive, with the scored hours and the scale. When two window sets disagree, report both, say how far apart they are, and do not pick the one that reads better.

## Split a total by share {#split-a-total-by-share}

The top-down split starts from the [direct total](#forecast-the-total-directly) and gives each client a share of it. A share, in forecasting a group of series, is the part of the total that one series accounts for, such as one shop's portion of all sales. Multiplying a forecast of the total by each share gives a forecast for each series. Here a client's share is its readings summed over its own history, the 1,344 hours before the cutoff, divided by the total's readings summed over the same hours. Each client's top-down forecast for an hour is the direct total's forecast for that hour, times its share. A client that supplied a tenth of the total over the past 8 weeks is expected to take a tenth of the total the next day.

The eight weeks are a choice, not a tuned value. They are the history every other model in this chapter reads, so the split uses the same memory as the clients. A shorter window would follow a change in a client's share sooner, and it would be noisier. This chapter does not measure that trade-off. A supplier that wants it should test it on the decision windows.

The split's weak point is the shape of the day. It gives every client the total's daily profile, so a client that peaks at a different hour gets the wrong profile in every hour, however good the total forecast is. On these clients the split loses even with the true total in hand. In this book, the oracle check is a test of a forecast that splits a predicted total among clients: it splits the true total instead, to show how much of the error comes from the split alone. Its mean per-client MAE is 171.80 kWh. That is a reference, not a method, because no forecast can know the actual total: it is the error the split would have with a perfect one. The bottom-up forecast, which has to forecast each client, has a mean per-client MAE of 122.81 kWh.

Figure 7.1 draws the average day of the total, the largest client and a typical client, each divided by its own daily mean, over the eight weeks before the first standard cutoff. 20 of the thirty peak at another hour from the total's, and the typical client is the middle one of those by gap. The largest client, 0.56 of the total, differs from the total's day by 0.121 on average, against a median of 0.14 across the thirty.

*Figure 7.1. The average day of the total, the largest client and a typical client, each over its own daily mean.*

![The total's average day dips well below its mean at night, while the largest client and a typical client stay near theirs](https://rollingedition.ai/books/time-series-forecasting/2027.01.1/figures/client-daily-profiles.svg)

Example `figure-client-daily-profiles` (Python 3.13.16 · holidays 0.111 · lightgbm 4.7.0 · matplotlib 3.11.2 · mlforecast 1.1.0 · numpy 2.6.0 · pandas 2.3.3 · statsforecast 2.1.1 · utilsforecast 0.2.17), passing in Edition 2027.01.1:

```python
"""Draw the average day of the total of the thirty clients, of the largest client and of a typical client, each divided by its
own daily mean, on the history before the first standard cutoff. The typical client is the one in the middle, by gap, of the
clients whose average day peaks at another hour from the total's; the lines print how it was chosen and the values the prose quotes."""
import pandas as pd

from lib.electricity import load
from lib.figures import ACCENT, INK, MUTED, new_figure, save
from lib.panel import ALL30, panel_history
from lib.quirks import mask_clock_changes
from lib.settings import EVAL_CUTOFFS, show
from lib.totals import shares, total_history

raw = load(ALL30)
cut = pd.Timestamp(EVAL_CUTOFFS[0])                               # the first standard cutoff: shares and profiles read before it


def normalised(hist):
    """Mean load at each hour of the day, divided by the mean of those 24 means: the shape, on one scale."""
    by_hour = hist.groupby(hist["ds"].dt.hour)["y"].mean()
    return by_hour / by_hour.mean()


total_day = normalised(total_history(raw, cut))                   # the total's history has no missing hour
clients = panel_history(mask_clock_changes(raw)[["unique_id", "ds", "y"]], cut, start_rule=True)
days = pd.DataFrame({uid: normalised(g) for uid, g in clients.groupby("unique_id")}).T   # one row per client, 24 hours
largest = shares(raw, cut).idxmax()                               # the largest client by share of the total
gap = (days - total_day).abs().mean(axis=1)                       # mean absolute difference from the total's day
peak = days.idxmax(axis=1)                                        # each client's peak hour
elsewhere = gap[peak != total_day.idxmax()].sort_values()         # the clients peaking at another hour, by gap
typical = elsewhere.index[len(elsewhere) // 2]                    # the one in the middle of them
assert peak[typical] != total_day.idxmax()                        # the prose says the typical client peaks at another hour

show("clients whose average day peaks at a different hour from the total's", len(elsewhere))
show("typical client, the median gap among those", typical)
show("median gap across the thirty clients", gap.median())
show("mean absolute difference from the total's day, largest client", gap[largest], digits=3)
show("peak hour of the total's average day", f"{total_day.idxmax():02d}:00")
show("peak hour of the typical client's average day", f"{peak[typical]:02d}:00")
for name, day in (("the total's", total_day), ("the largest client's", days.loc[largest]), ("the typical client's", days.loc[typical])):
    show(f"night mean of {name} average day, hours 0 to 5, over its mean", day.loc[:5].mean())   # midnight to 05:00

fig, ax = new_figure(height=2.8)
ax.plot(total_day.index, total_day.values, color=INK, label="total of the thirty clients")
ax.plot(days.columns, days.loc[largest].values, color=MUTED, linestyle="--", label=f"largest client, {largest}")
ax.plot(days.columns, days.loc[typical].values, color=ACCENT, linewidth=2.0, label=f"typical client, {typical}")
ax.set(xlabel="hour of the day", ylabel="load over its daily mean")
ax.set_xticks(range(0, 24, 3))
ax.set_ylim(bottom=0)
fig.legend(loc="outside upper left", ncols=1, frameon=False, labelcolor=INK)
save(fig, "client-daily-profiles")
```

Output:

```text
clients whose average day peaks at a different hour from the total's: 20
typical client, the median gap among those: MT_090
median gap across the thirty clients: 0.14
mean absolute difference from the total's day, largest client: 0.121
peak hour of the total's average day: 18:00
peak hour of the typical client's average day: 09:00
night mean of the total's average day, hours 0 to 5, over its mean: 0.80
night mean of the largest client's average day, hours 0 to 5, over its mean: 0.97
night mean of the typical client's average day, hours 0 to 5, over its mean: 0.99
figure: figures/client-daily-profiles.svg
```

At night the shapes part. Averaged over midnight to 05:00, the total's day is 0.80 of its mean, while the largest client's is 0.97 of its own and the typical client's 0.99. A split by share hands both clients the total's night dip, which neither of them has.

The shares are also uneven. On the first cutoff, Dec 29, 2014, the largest client's share of the total is 0.56.

The working paper that defines MinT reports, citing Hyndman et al. (2011), that a top-down split biases the reconciled forecasts at each level, even when the base forecasts are unbiased ([Wickramasuriya, Athanasopoulos and Hyndman, 2017](https://robjhyndman.com/papers/mint.pdf)). This chapter does not re-derive that result. It measures the split on these clients, and the oracle check gives a reference for the split's own error.

Scoring the split client by client, against bottom-up on the same windows, shows whether it wins for any single client, which a mean cannot show. The second example does that, and runs the leak check on the shares. It makes the choice on the decision windows first, then reports the standard cutoffs.

Example `total-split-by-share` (Python 3.13.16 · holidays 0.111 · lightgbm 4.7.0 · mlforecast 1.1.0 · numpy 2.6.0 · pandas 2.3.3 · statsforecast 2.1.1 · utilsforecast 0.2.17), passing in Edition 2027.01.1:

```python
"""Splits the direct total forecast into client forecasts, each client taking its share of the history before each cutoff
(top-down), and compares them with bottom-up on the same windows. The point rests on the mean per-client MASE and MAE lines;
the last line is a leak check that no share reads a reading after its cutoff."""
import pandas as pd

from lib.electricity import load
from lib.panel import ALL30, DECISION_CUTOFFS, check_decision_hours
from lib.settings import EVAL_CUTOFFS, show
from lib.totals import SPLIT_METHODS, client_mae, oracle_split_mae, shares, split_checks, split_scored

raw = load(ALL30)
dec, cut = pd.to_datetime(DECISION_CUTOFFS), pd.to_datetime(EVAL_CUTOFFS)

# the third value, the hours the top-down clients don't add up to the direct total (none, by construction), is unused
dec_scored, dec_per, _ = split_scored(raw, dec)
show("decision holiday hours", check_decision_hours(dec_scored))
show("mean per-client MASE bottom-up, decision windows", dec_per["bottom-up"].mean())
show("mean per-client MASE top-down, decision windows", dec_per["top-down"].mean())
show("chosen client method", dec_per.mean().idxmin())

# the third value is discarded, as above
scored, per_client, _ = split_scored(raw, cut)
show("scored hours", len(scored))
mae = pd.DataFrame({m: client_mae(scored, m) for m in SPLIT_METHODS})
for model in SPLIT_METHODS:
    show(f"mean per-client MAE {model}", mae[model].mean())
for model in SPLIT_METHODS:
    show(f"mean per-client MASE {model}", per_client[model].mean())
show("clients where top-down has the lower MAE", int((mae["top-down"] < mae["bottom-up"]).sum()))
# the split applied to the actual total: a reference, since no forecast can know the total in advance
show("mean per-client MAE with the true total split by share", oracle_split_mae(raw, cut))
# the first standard cutoff, Dec 29, 2014; its shares read only the history before it
# shares read the 1,344 hours (8 weeks) before the cutoff
show("largest client share of the total, first cutoff", shares(raw, cut[0]).max())
# each cutoff's readings from the cutoff on replaced by zero, then by a very large value
for label, value in split_checks(raw, cut).items():
    show(label, value)
```

Output:

```text
decision holiday hours: 0
mean per-client MASE bottom-up, decision windows: 0.75
mean per-client MASE top-down, decision windows: 2.37
chosen client method: bottom-up
scored hours: 2160
mean per-client MAE bottom-up: 122.81
mean per-client MAE top-down: 218.95
mean per-client MASE bottom-up: 0.91
mean per-client MASE top-down: 2.59
clients where top-down has the lower MAE: 0
mean per-client MAE with the true total split by share: 171.80
largest client share of the total, first cutoff: 0.56
shares changed after poisoning readings from their cutoff: 0
```

On the decision windows bottom-up wins for the clients, with a mean per-client MASE of 0.75 against 2.37 for top-down, so bottom-up is chosen.

On the standard cutoffs the split is worse on error in kilowatt hours as well. Over 2160 client hours, its mean per-client MAE is 218.95 kWh, against 122.81 kWh for bottom-up, and top-down has the lower MAE for 0 of the thirty clients.

The mean per-client MASE is 2.59 for top-down, against 0.91 for bottom-up. Chapter 6's pooled MAE for the same forecasts is 122.81 kWh, the same as the bottom-up mean of 122.81 kWh. That is no accident, because every client has the same 72 scored hours, so the mean of the client errors equals the pooled error.

No share moves. A share must read only the history before its cutoff, so the leak check changes every reading from each cutoff on, once to zero and once to a very large value, and recomputes the shares. Across the six comparisons (three cutoffs by two values), 0 of them change a share. If any share had read a reading after its cutoff, the large value would have entered it. The shares add to 1, and the top-down clients add up to the direct total in every hour, by construction. An identity like that cannot fail, so the chapter counts only the leak check, the one test here that can.

**Working rule:** Split a total by share only as a baseline, or when the clients' daily profiles are alike. Compute each share from the history before its cutoff, check that no share moves when readings after its cutoff change, and score each client against bottom-up on the same scale. Keep the split for a client only when it wins on the decision windows.

## What goes wrong in production {#what-goes-wrong-ch7}

Most failures in this chapter are silent.

The first is a quietly short total. If one client drops out of the sum, the total is smaller than the demand, and its scores still look reasonable. The bottom-up total in this book raises an error when an hour has fewer than thirty client forecasts. The start rule refuses a client with too little history instead of skipping it, as [Chapter 6](#apply-the-start-rule-to-every-client) explains. In production, a run that builds fewer forecasts than clients should stop and name the missing client.

The second is the raw sum. The October repeat hour holds the energy of two ([Chapter 3](#the-october-hour-that-holds-two)), so a total built from raw readings can count that hour at roughly twice its neighbours. The result is a demand spike that is not there. The book's total masks the hour instead, and the check in [the first example](https://github.com/rollingedition/book-time-series-forecasting/blob/2680e1ee6bab9ea8350fd602592bef6b6329b173/examples/total-bottom-up-and-direct.py) excludes the clock-change hours for the same reason.

The third is a split that reads the future. A split whose shares use the window's own readings scores better in a backtest than it will in production. The [poisoning check](#what-goes-wrong-ch10) is the test. A share must not move when readings after its cutoff change. A production run should keep both checks, the share check in [the second example](https://github.com/rollingedition/book-time-series-forecasting/blob/2680e1ee6bab9ea8350fd602592bef6b6329b173/examples/total-split-by-share.py) and the scale check in [the first](https://github.com/rollingedition/book-time-series-forecasting/blob/2680e1ee6bab9ea8350fd602592bef6b6329b173/examples/total-bottom-up-and-direct.py), as tests that fail loudly.

The fourth is a decision and a report that disagree. The identifier lowers the total's error on the decision windows and raises it on the standard cutoffs. A monitor that watches only one set of windows will miss the other's failure. On every refit, log the total's error with and without the identifier on the same windows, beside the per-client MASE that [Chapter 6](#identify-each-client) uses to decide.

The fifth is a share that goes stale. A share is a fact about the past 8 weeks, so when a client's habits change, its share lags the change for as long as the window is long. A top-down forecast of that client is then wrong in a steady direction, not at random, and the error does not show in the total at all, because the shares still add to one. A monitor should therefore watch each client's share over time, not only the total's error. The per-client MASE in [the second example](https://github.com/rollingedition/book-time-series-forecasting/blob/2680e1ee6bab9ea8350fd602592bef6b6329b173/examples/total-split-by-share.py) is the measure that sees it.

The sixth is a scale that moves with the window. The total's MASE scale is read once, from the history before the first scored cutoff. A scale refreshed for each window reads that window's own readings, and every score on the total then changes for reasons that have nothing to do with the forecast. [The first example](https://github.com/rollingedition/book-time-series-forecasting/blob/2680e1ee6bab9ea8350fd602592bef6b6329b173/examples/total-bottom-up-and-direct.py) checks, for each scored cutoff, that the scale for that window does not move when readings from the cutoff on are replaced. No scale moves: 0 of the six comparisons (three cutoffs by two values) changes it.

**Working rule:** In production, check the total against the sum of its readings on every refit, stop when a client is missing from a total, and run the poisoning check on each share and on the scale for each window. Log the total's error with and without the identifier on the same windows. When the windows disagree, report both and do not choose the one that flatters the model.

## Decisions this chapter made {#decisions-ch7}

- **The total is the hourly sum of `ALL30`.** Each client is cut by the start rule before the sum, and an hour is missing when any client's reading in it is masked as a clock-change hour. The sum does not change with the start rule, and the check in the first example shows it.
- **Every forecast hour has a value, and scoring refuses a masked hour.** The output grid is complete through the clock-change hours, and a missing reading is never scored as zero.
- **Both totals are built by hand, in pandas.** The hierarchy has one level, so each route is one sum or one split. `hierarchicalforecast` and MinT are named, and neither is used.
- **The total is forecast bottom-up.** It has the lower MAE on the four decision windows and on the standard cutoffs. The direct total is reported beside it.
- **The direct total's target is unscaled.** On the decision windows it has the lower MAE, so the direct model does not scale its target, unlike the clients' model. The first example prints both settings.
- **The identifier stays in the bottom-up total, as [Chapter 6](#identify-each-client) decided for the clients.** Its cost to the total on the standard cutoffs is reported above, not reversed.
- **The split is not the client method.** Bottom-up has the lower per-client MASE on the decision windows, and on these clients the split loses even with the true total.
- **Shares come from the 1,344 hours before each cutoff, the same history as the clients.** The poisoning check shows that no share reads a later reading.
- **The total's MASE scale is the rule from Chapter 2, applied to the total:** the seasonal naive error over every reading before the first scored cutoff, with clock-change hours masked and the start rule applied to each client first.
- **The windows are Chapter 6's.** The decision windows and the standard cutoffs are the same days, so the two chapters' numbers can be compared line by line.
- **Chapter 8 receives point forecasts:** the bottom-up forecast for each client and for the total, with the direct total as the alternative. A range for the total cannot be built from the clients' ranges.
