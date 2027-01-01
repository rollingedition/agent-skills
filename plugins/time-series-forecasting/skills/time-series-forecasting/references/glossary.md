---
title: "Glossary"
book: "Time Series Forecasting"
edition: "2027.01.1"
canonical: "https://rollingedition.com/time-series-forecasting/glossary"
---

# Glossary of *Time Series Forecasting*

The 97 terms this book defines, as Edition 2027.01.1 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/time-series-forecasting/glossary

## AICc

AICc, the Akaike information criterion corrected for small samples, is a score for choosing between models fitted to the same data, where lower is better. It rewards a close fit and penalises extra parameters, more heavily when there is little data.

- Also: Akaike information criterion corrected for small samples
- Comes before: AutoETS
- Defined in: [Forecast the next day with one model](forecast-tomorrows-demand.md#forecast-with-a-statistical-model)
- Address: https://rollingedition.com/concepts/data-science/aicc

## alpha

Alpha is the smoothing constant in exponential smoothing, a forecasting method built on a running average. It lies between 0 and 1: near 1, the average follows the newest readings closely; near 0, it changes slowly.

- Part of: exponential smoothing
- Defined in: [Fit exponential smoothing](fit-statistical-models-per-client.md#fit-exponential-smoothing)
- Address: https://rollingedition.com/concepts/time-series-forecasting/alpha

## ARIMA

ARIMA, short for autoregressive integrated moving average, is a family of forecasting models that predict a series' next value as a weighted sum of its past values and past errors. If needed, the model works on the changes between values instead of the values themselves.

- Formula: `ARIMA(p,d,q)(P,D,Q)[m]`
- Comes before: AutoARIMA
- Defined in: [Fit a fixed seasonal ARIMA](fit-statistical-models-per-client.md#fit-a-fixed-seasonal-arima)
- Address: https://rollingedition.com/concepts/time-series-forecasting/arima

## AutoARIMA

AutoARIMA is a procedure that chooses the form of an ARIMA model, which forecasts a series from its past values and past errors. The procedure sets how many of each to use, and how many rounds of differencing (taking step-to-step changes), mostly by a score that weighs fit against complexity.

- True for: statsforecast 2.1.1
- Implemented by: statsforecast 2.1.1
- Defined in: [Why the book avoids automatic ARIMA at season 24](fit-statistical-models-per-client.md#why-the-book-avoids-autoarima)
- Address: https://rollingedition.com/concepts/time-series-forecasting/autoarima

## AutoETS

AutoETS is a forecasting method that fits several exponential smoothing models, which differ in how they treat error, trend and seasonality (ETS). It keeps the best by an information criterion, a score that rewards a close fit and penalises complexity.

- True for: statsforecast 2.1.1
- Implemented by: statsforecast 2.1.1
- Defined in: [Forecast the next day with one model](forecast-tomorrows-demand.md#forecast-with-a-statistical-model)
- Address: https://rollingedition.com/concepts/time-series-forecasting/autoets

## average of weeks

In this book, average of weeks is a simple forecast: the prediction for an hour is the mean of the readings at the same hour and weekday over the past four weeks.

- Formula: `forecast(T + k) = (y(T + k - 168) + y(T + k - 336) + y(T + k - 504) + y(T + k - 672)) / 4`
- A kind of: baseline
- Defined in: [Three baselines to beat](beat-the-naive-baselines.md#three-baselines-to-beat)
- Address: https://rollingedition.com/concepts/time-series-forecasting/average-of-weeks

## backtest

A backtest is a test of a forecasting method on past data: it makes forecasts from many past dates, each using only what was known then, and scores them against what happened.

- Comes before: leakage
- Defined in: [Why a baseline comes first](beat-the-naive-baselines.md#why-a-baseline-comes-first)
- Address: https://rollingedition.com/concepts/model-evaluation/backtest

## baseline

A baseline is a simple method, or the system already in use, scored on the same data with the same measure as anything new. The comparison shows whether the new one is worth its cost.

- Defined in: [Why a baseline comes first](beat-the-naive-baselines.md#why-a-baseline-comes-first)
- Address: https://rollingedition.com/concepts/time-series-forecasting/baseline

## bottom-up

Bottom-up forecasting is a way to forecast a hierarchy, such as stores within regions: forecast every series at the lowest level, then add the forecasts up for each higher level. The totals then always agree with their parts.

- Also: bottom-up total
- Contrasts with: top-down
- Computed from: global model
- Defined in: [Why the total needs a check](make-the-total-add-up.md#why-the-total-needs-a-check)
- Address: https://rollingedition.com/concepts/time-series-forecasting/bottom-up

## calendar feature

A calendar feature is a model input taken from the date or time being forecast, such as the hour, the day of the week or whether it's a holiday. Unlike a lag, which is an earlier reading, it's always known in advance.

- Also: calendar features
- A kind of: feature
- Contrasts with: lag
- Defined in: [Add calendar and holiday features](add-calendar-and-lag-features.md#add-calendar-and-holidays)
- Address: https://rollingedition.com/concepts/feature-engineering/calendar-feature

## calibration window

A calibration window is a stretch of past data that a model forecasts without having been fitted on it, so that its errors can be measured. Those errors then set how wide the ranges around later forecasts should be.

- Also: calibration windows
- A kind of: window
- Defined in: [Build intervals from residuals](quantify-forecast-uncertainty.md#build-intervals-from-residuals)
- Address: https://rollingedition.com/concepts/time-series-forecasting/calibration-window

## Chronos-2

Chronos-2 is a pretrained forecasting model from Amazon. Given a stretch of past values from a time series, it predicts a range of likely next values, as quantiles, with no fitting to that series first.

- A kind of: foundation model
- Implemented by: chronos-forecasting
- Defined in: [Load a recorded foundation model's forecasts](compare-prophet-and-a-foundation-model.md#load-a-recorded-foundation-model)
- Address: https://rollingedition.com/concepts/time-series-forecasting/chronos-2

## client identifier

A client identifier, in a forecasting model trained on many clients' series, is a column that says which client each row belongs to. It lets one shared model learn what is particular to each client.

- A kind of: feature
- Defined in: [Identify each client](forecast-many-clients-at-once.md#identify-each-client)
- Address: https://rollingedition.com/concepts/feature-engineering/client-identifier

## coherent

Coherent forecasts add up across the levels of a hierarchy: the forecasts for the parts, such as each store, sum to the forecast for the whole. Forecasts made separately for each level usually don't.

- Also: coherence
- Comes before: bottom-up
- Comes before: top-down
- Comes before: MinT
- Defined in: [Why the total needs a check](make-the-total-add-up.md#why-the-total-needs-a-check)
- Address: https://rollingedition.com/concepts/time-series-forecasting/coherent

## conformal prediction

Conformal prediction is a method that puts a range around any model's prediction, sized from its errors on data it wasn't trained on. If there are enough of those errors, and new data behaves like the data they came from, the range holds the true value about as often as promised, such as 90%.

- Computed from: residual
- Computed from: calibration window
- Implemented by: mlforecast 1.1.0
- Implemented by: statsforecast 2.1.1
- Defined in: [Build intervals from residuals](quantify-forecast-uncertainty.md#build-intervals-from-residuals)
- Address: https://rollingedition.com/concepts/data-science/conformal-prediction

## coverage

Coverage, for prediction intervals, is the share of actual values that fall inside their intervals. Over many forecasts, 90% intervals should cover about 90% of them; less means that the intervals claim too much certainty.

- Measured from: prediction interval
- Defined in: [Why one number is not enough](quantify-forecast-uncertainty.md#why-one-number-is-not-enough)
- Address: https://rollingedition.com/concepts/model-evaluation/coverage

## coverage gap

A coverage gap is the shortfall between how often prediction intervals promise to contain the true value and how often they do. In conformal prediction it can appear when new data no longer behaves like the data that the intervals were set on.

- Measured from: coverage
- Defined in: [Measure coverage on held-out days](quantify-forecast-uncertainty.md#measure-coverage-on-held-out-days)
- Address: https://rollingedition.com/concepts/model-evaluation/coverage-gap

## critical fractile

The critical fractile is the share of demand outcomes that the best stock level should cover: the cost of one unit too few, divided by that cost plus the cost of one unit too many. It comes from the newsvendor model of ordering.

- Formula: `tau = cu / (cu + co)`
- Defined in: [Choose the level from the cost of error](quantify-forecast-uncertainty.md#choose-the-level-from-the-cost-of-error)
- Address: https://rollingedition.com/concepts/data-science/critical-fractile

## cross-learning

Cross-learning, in a pretrained model such as Chronos-2, is forecasting several time series together, so that patterns in one can inform the forecasts of the others. The alternative is to forecast each series from its own history alone.

- Part of: Chronos-2
- Defined in: [Load a recorded foundation model's forecasts](compare-prophet-and-a-foundation-model.md#load-a-recorded-foundation-model)
- Address: https://rollingedition.com/concepts/time-series-forecasting/cross-learning

## cutoff

A cutoff, in forecasting, is the moment a forecast is made from: the model may use data from before that moment and nothing later. Testing on past data means choosing cutoffs and hiding everything that came after them.

- Part of: window
- Comes before: history
- Close to: https://rollingedition.com/concepts/feature-engineering/prediction-time
- Defined in: [The case and its data](forecast-tomorrows-demand.md#the-case-and-its-data)
- Address: https://rollingedition.com/concepts/time-series-forecasting/cutoff

## daily MASE

Daily MASE is the mean absolute scaled error of one day's forecasts: for each series, the day's average absolute error divided by the average absolute error that a simple baseline made on past data, then averaged over the series. The division makes series of different sizes comparable, and lower is better.

- Formula: `daily MASE = mean over clients of (MAE over the day's 24 hours / scale)`
- Computed from: mean absolute scaled error
- Computed from: forecast log
- Defined in: [Score the log as actuals arrive](keep-the-forecast-running.md#score-the-log-as-actuals-arrive)
- Address: https://rollingedition.com/concepts/model-evaluation/daily-mase

## decision window

In this book, decision windows are the stretches of past data used to choose a model's inputs and settings, kept apart from the windows used to report its final accuracy.

- Also: decision windows
- A kind of: window
- Close to: https://rollingedition.com/concepts/artificial-intelligence/validation-split
- Defined in: [Choose on decision windows](add-calendar-and-lag-features.md#choose-on-decision-windows)
- Address: https://rollingedition.com/concepts/model-evaluation/decision-window

## differencing

Differencing, in time series, replaces each value with its change from an earlier one: the value one step before, which takes out a trend, or the one a season earlier, such as the same hour yesterday, which takes out a repeating pattern. What's left is steadier, and easier for a model to fit.

- Part of: ARIMA
- Defined in: [Fit a fixed seasonal ARIMA](fit-statistical-models-per-client.md#fit-a-fixed-seasonal-arima)
- Address: https://rollingedition.com/concepts/time-series-forecasting/differencing

## direct total

In this book, the direct total is a forecast of a group's total made by one model fitted to the total's own history, instead of by adding up forecasts for each member.

- Contrasts with: bottom-up
- Defined in: [Forecast the total directly](make-the-total-add-up.md#forecast-the-total-directly)
- Address: https://rollingedition.com/concepts/time-series-forecasting/direct-total

## error

A forecast's error is the actual value minus the forecast for the same period. A positive error means the forecast was too low, and a negative one that it was too high.

- Comes before: score
- Defined in: [Score both on a held-out week](forecast-tomorrows-demand.md#score-on-a-held-out-week)
- Address: https://rollingedition.com/concepts/time-series-forecasting/error

## ETS

ETS (error, trend, seasonality) is a family of forecasting models that update a level, and where needed a trend and a seasonal pattern, with each new reading, giving recent readings more weight. It extends simple exponential smoothing, which tracks the level alone.

- Comes before: AutoETS
- Defined in: [Fit exponential smoothing](fit-statistical-models-per-client.md#fit-exponential-smoothing)
- Address: https://rollingedition.com/concepts/time-series-forecasting/ets

## exponential smoothing

Exponential smoothing is a family of forecasting methods that average past values with weights that shrink the older a value is. Each new reading moves the estimate part of the way toward it, and extended versions also track trend and season.

- Formula: `level_t = alpha * y_t + (1 - alpha) * level_(t-1)`
- Comes before: ETS
- Defined in: [Fit exponential smoothing](fit-statistical-models-per-client.md#fit-exponential-smoothing)
- Address: https://rollingedition.com/concepts/time-series-forecasting/exponential-smoothing

## feature

A feature is an input value a model reads to make a prediction, such as a customer's age, the hour of the day or a product's price. In a table, each feature is usually one column.

- Also: features
- Part of: feature table
- Close to: https://rollingedition.com/concepts/search-and-recommendation/feature
- Defined in: [Turn history into features](add-calendar-and-lag-features.md#turn-history-into-features)
- Address: https://rollingedition.com/concepts/feature-engineering/feature

## feature table

A feature table is a table prepared for a model, with one row for each case to learn from or predict and one column for each input. In forecasting, a row is usually one series at one time.

- Defined in: [Turn history into features](add-calendar-and-lag-features.md#turn-history-into-features)
- Address: https://rollingedition.com/concepts/feature-engineering/feature-table

## fill

A fill is the value put in place of a missing reading so that a model can use the series, such as the average of the readings on either side. In forecasting, it may use only readings from before the forecast starts.

- Computed from: history
- Defined in: [Mark clock-change hours as missing](backtest-without-looking-ahead.md#mark-clock-change-hours-as-missing)
- Address: https://rollingedition.com/concepts/time-series-forecasting/fill

## finite-sample levels

Finite-sample levels are the slightly more extreme quantile levels used to build a prediction interval from a limited number of past errors. The small shift outward allows for the next error, which isn't among them. It is meant to keep the interval's average coverage at the promised level, and it assumes that new errors behave like the past ones.

- Also: finite-sample correction
- Defined in: [Calibrate on earlier windows](quantify-forecast-uncertainty.md#calibrate-on-earlier-windows)
- Address: https://rollingedition.com/concepts/data-science/finite-sample-levels

## flag

A flag, in model monitoring, marks a period in which the model's error passed a set limit, such as twice its usual level, so that someone looks into it.

- Computed from: daily MASE
- Computed from: calibration window
- Defined in: [Flag drift against the backtest](keep-the-forecast-running.md#flag-drift-against-the-backtest)
- Address: https://rollingedition.com/concepts/model-evaluation/flag

## forecast

A forecast is a prediction of a future value, made using only what was known when the prediction was made. It may be a single number, such as expected demand, or a range with a stated probability.

- Part of: window
- Part of: forecast log
- Computed from: history
- Contrasts with: https://rollingedition.com/concepts/causal-inference/counterfactual
- Defined in: [The case and its data](forecast-tomorrows-demand.md#the-case-and-its-data)
- Address: https://rollingedition.com/concepts/time-series-forecasting/forecast

## forecast log

A forecast log is a table that stores every forecast as it was made: the time, the model behind it and the predicted value. Once the real values arrive, they are compared with it to track accuracy.

- Defined in: [Log every forecast before its actuals arrive](keep-the-forecast-running.md#log-every-forecast-before-actuals)
- Address: https://rollingedition.com/concepts/time-series-forecasting/forecast-log

## forecast row

A forecast row is a row for a future time that a model is asked to predict. It holds the inputs known when the forecast is made, such as the hour of the day or the reading a day earlier, but no answer yet.

- Also: forecast rows
- Part of: feature table
- Defined in: [Turn history into features](add-calendar-and-lag-features.md#turn-history-into-features)
- Address: https://rollingedition.com/concepts/feature-engineering/forecast-row

## forward fill

Forward fill is a way to handle missing values in a time series: each gap takes the last value seen before it. It uses only the past, so it leaks nothing from the future, but it stays flat through a long gap.

- Computed from: history
- Defined in: [Score the log as actuals arrive](keep-the-forecast-running.md#score-the-log-as-actuals-arrive)
- Address: https://rollingedition.com/concepts/data-science/forward-fill

## foundation model

A foundation model is a large model trained once on broad data, then used for many tasks or datasets without training from scratch. In forecasting, it's trained on many time series and predicts new ones from their recent history.

- Contrasts with: https://rollingedition.com/concepts/supervised-learning/tabular-foundation-model
- Defined in: [Load a recorded foundation model's forecasts](compare-prophet-and-a-foundation-model.md#load-a-recorded-foundation-model)
- Address: https://rollingedition.com/concepts/time-series-forecasting/foundation-model

## gap hour

A gap hour is the local clock hour that doesn't exist on the day clocks go forward, such as 01:00 to 02:00 in mainland Portugal in March. A series kept in local time has no full hour of data there: the value is usually missing, zero or close to it.

- Also: clock_change_gap
- Defined in: [Load one client's hourly demand](forecast-tomorrows-demand.md#load-one-clients-demand)
- Address: https://rollingedition.com/concepts/time-series-forecasting/gap-hour

## global model

A global model is a forecasting model trained on many time series at once, with one shared set of parameters. It can learn patterns that the series have in common, unlike a local model, which is fitted to each series alone.

- Also: global models, global method, global methods
- Contrasts with: local method
- Contrasts with: per-client model
- Defined in: [One model for many clients](forecast-many-clients-at-once.md#one-model-for-many-clients)
- Address: https://rollingedition.com/concepts/time-series-forecasting/global-model

## history

The history, in forecasting, is every reading from before the moment a forecast is made. The forecast may use these, and what is known in advance, such as the calendar. Letting in any later reading, even by accident, can make a test look better than real use would.

- Defined in: [Why a baseline comes first](beat-the-naive-baselines.md#why-a-baseline-comes-first)
- Address: https://rollingedition.com/concepts/time-series-forecasting/history

## history half

The history half is the part of this book's shift test, a check for leaks from the future, that compares each feature's values over the weeks before a forecast is made. Each value is computed twice, once from the data known at that moment and once from the whole series, and the two should match.

- Part of: shift test
- Contrasts with: target half
- Defined in: [Check a backtest for leakage](backtest-without-looking-ahead.md#check-a-backtest-for-leakage)
- Address: https://rollingedition.com/concepts/model-evaluation/history-half

## holiday table

A holiday table is a list of named holidays with their dates, past and future, given to a forecasting model such as Prophet. The model estimates how far each named holiday moves the series from its usual pattern and applies that to future dates.

- True for: prophet 1.6.0
- Part of: Prophet
- Defined in: [Where Prophet fits](compare-prophet-and-a-foundation-model.md#where-prophet-fits)
- Address: https://rollingedition.com/concepts/time-series-forecasting/holiday-table

## horizon

The horizon is how far ahead a forecast reaches, counted in time steps, such as the next 24 hours or the next 12 months. Errors usually grow with it, so forecasts should be compared at the same horizon.

- Part of: window
- Comes before: recursive prediction
- Defined in: [The case and its data](forecast-tomorrows-demand.md#the-case-and-its-data)
- Address: https://rollingedition.com/concepts/time-series-forecasting/horizon

## interval score

The interval score measures how good a prediction interval is: its width, plus a penalty when the actual value falls outside it, larger the further out the value is and the surer the interval claims to be. Lower is better, which rewards narrow intervals that hold the actual values as often as they claim.

- Measured from: prediction interval
- A kind of: score
- Computed from: level
- Defined in: [Calibrate on earlier windows](quantify-forecast-uncertainty.md#calibrate-on-earlier-windows)
- Address: https://rollingedition.com/concepts/model-evaluation/interval-score

## lag

A lag is the value of a time series a fixed number of steps earlier, such as the reading 24 hours before. Used as input columns, lags let a model predict the next value from past ones.

- Also: lags, lag feature
- A kind of: feature
- Defined in: [Add lags the forecast can see](add-calendar-and-lag-features.md#add-lags-the-forecast-can-see)
- Address: https://rollingedition.com/concepts/feature-engineering/lag

## late starter

In this book, a late starter is a client whose first meter reading comes after the dataset begins. The hours before it are recorded as zeros, which a model would take for real demand of zero.

- Comes before: start rule
- Defined in: [Meet the late starters](fit-statistical-models-per-client.md#meet-the-late-starters)
- Address: https://rollingedition.com/concepts/time-series-forecasting/late-starter

## leakage

Leakage is the use, in training or testing a model, of information that would not be available at the moment of prediction, such as readings from after a forecast was made. It can make a test score look better than the model will do in use.

- Also: leak
- Comes before: poisoning check
- Comes before: shift test
- Defined in: [Keep the future out of the history](backtest-without-looking-ahead.md#keep-the-future-out-of-history)
- Address: https://rollingedition.com/concepts/model-evaluation/leakage

## level

The level of a time series is the value it sits around at a given time, underneath its seasonal swings and random noise. Forecasting methods such as exponential smoothing update it as new readings arrive.

- Part of: time series
- Part of: exponential smoothing
- Comes before: trend
- Defined in: [Why a statistical model comes next](fit-statistical-models-per-client.md#why-a-statistical-model-comes-next)
- Address: https://rollingedition.com/concepts/time-series-forecasting/level

## level

A prediction interval's level is the percentage of future values that it's meant to contain, such as 80% or 95%. A higher level gives a wider interval.

- Part of: prediction interval
- Defined in: [Why one number is not enough](quantify-forecast-uncertainty.md#why-one-number-is-not-enough)
- Address: https://rollingedition.com/concepts/model-evaluation/level

## local method

A local method, in forecasting many time series, fits each series on its own, with its own parameters. It learns nothing from the other series, unlike a global model, which is fitted to all of them together.

- Also: local methods
- Defined in: [One model for many clients](forecast-many-clients-at-once.md#one-model-for-many-clients)
- Address: https://rollingedition.com/concepts/time-series-forecasting/local-method

## LocalStandardScaler

LocalStandardScaler is a transform in the mlforecast library that rescales each time series by its own mean and standard deviation before a shared model is trained, then reverses it on the forecasts. It lets large and small series be learned together.

- True for: mlforecast 1.1.0
- Implemented by: mlforecast 1.1.0
- Computed from: history
- Defined in: [Measure what each feature adds](add-calendar-and-lag-features.md#measure-what-each-feature-adds)
- Address: https://rollingedition.com/concepts/feature-engineering/local-standard-scaler

## long format

Long format is a table layout with one row per observation, and columns for the series it belongs to, its time and its value. In wide format, by contrast, each series has a column of its own.

- Defined in: [One model for many clients](forecast-many-clients-at-once.md#one-model-for-many-clients)
- Address: https://rollingedition.com/concepts/data-science/long-format

## masked reading

A masked reading is a value in a time series that's been deliberately marked as missing, usually because it's known to be wrong. It's then left out of averages and scores, so a false zero or a doubled value can't distort them.

- Comes before: fill
- Defined in: [Take the MASE scale from history](beat-the-naive-baselines.md#take-the-mase-scale-from-history)
- Address: https://rollingedition.com/concepts/data-science/masked-reading

## maximum a posteriori estimate

A maximum a posteriori estimate is the single most probable set of a model's parameter values, given the data and prior beliefs about them. It's found by optimisation, so it gives one answer, not the spread of plausible ones that sampling would.

- True for: prophet 1.6.0
- Defined in: [Where Prophet fits](compare-prophet-and-a-foundation-model.md#where-prophet-fits)
- Address: https://rollingedition.com/concepts/data-science/maximum-a-posteriori-estimate

## mean absolute error

Mean absolute error (MAE) is the average distance between predictions and actual values, ignoring whether each was too high or too low. It is in the same unit as the data, and large misses count for less than in squared-error measures.

- Also: MAE
- Formula: `MAE = mean(abs(actual - forecast))`
- A kind of: score
- Computed from: error
- Implemented by: utilsforecast 0.2.17
- Defined in: [Score both on a held-out week](forecast-tomorrows-demand.md#score-on-a-held-out-week)
- Address: https://rollingedition.com/concepts/model-evaluation/mae

## mean absolute scaled error

MASE, the mean absolute scaled error, is a forecast's average absolute error divided by the average absolute error of a simple method, such as repeating last season's values, on the series' own history. It has no units, so different series can be compared.

- Also: MASE
- Formula: `MASE = mean of |actual(t) - forecast(t)| / scale`
- Computed from: scaled error
- Implemented by: utilsforecast 0.2.17
- A kind of: score
- Contrasts with: mean absolute error
- Defined in: [Scale errors with MASE](beat-the-naive-baselines.md#scale-errors-with-mase)
- Address: https://rollingedition.com/concepts/model-evaluation/mase

## mean per-client MASE

The mean per-client MASE is a forecast's mean absolute scaled error, its average absolute error divided by that of a simple forecast on past data, worked out for each client and then averaged. Every client counts equally, however large its values.

- Computed from: mean absolute scaled error
- Defined in: [Measure what each feature adds](add-calendar-and-lag-features.md#measure-what-each-feature-adds)
- Address: https://rollingedition.com/concepts/model-evaluation/mean-per-client-mase

## MinT

MinT, short for minimum trace, is a method for making forecasts at different levels of a hierarchy add up. It adjusts them all together, using how their errors vary together, so that the sum of their expected squared errors is as small as possible, assuming that the forecasts are unbiased.

- Defined in: [Why the total needs a check](make-the-total-add-up.md#why-the-total-needs-a-check)
- Address: https://rollingedition.com/concepts/time-series-forecasting/mint

## model string

A model string is the short code that sets the form of an ETS (exponential smoothing) forecasting model, with one letter each for error, trend and season. AAN, for example, means additive error, additive trend and no season, and a Z in any place leaves that part to be chosen from the data.

- True for: statsforecast 2.1.1
- Part of: AutoETS
- Defined in: [Forecast the next day with one model](forecast-tomorrows-demand.md#forecast-with-a-statistical-model)
- Address: https://rollingedition.com/concepts/time-series-forecasting/model-string

## monitoring system

A monitoring system is the set of checks, alerts and dashboards that watch software or data in use, together with the people who respond to them. It's there to catch failures and slow declines before users do.

- Contrasts with: forecast log
- Contrasts with: flag
- Contrasts with: coverage
- Defined in: [Know when to retire a model](keep-the-forecast-running.md#know-when-to-retire-a-model)
- Address: https://rollingedition.com/concepts/data-science/monitoring-system

## naive

The naive forecast is a baseline that predicts every future value to be the same as the last one observed. A more complex forecasting model is worth its cost only if it beats this one.

- Formula: `forecast(T + k) = y(T - 1)`
- A kind of: baseline
- Implemented by: statsforecast 2.1.1
- Defined in: [Three baselines to beat](beat-the-naive-baselines.md#three-baselines-to-beat)
- Address: https://rollingedition.com/concepts/time-series-forecasting/naive

## NHITS

NHITS is a neural network for forecasting time series, designed for long horizons. It looks at the past at several time scales, from slow trends to fast swings, makes a partial forecast at each, and adds them up.

- Contrasts with: Chronos-2
- Implemented by: neuralforecast
- Defined in: [Why the neural model is recorded](compare-prophet-and-a-foundation-model.md#why-this-edition-has-no-neural-model)
- Address: https://rollingedition.com/concepts/time-series-forecasting/nhits

## one-step naive error

The one-step naive error is the average absolute difference between each value in a series and the one before it: the error of forecasting that nothing changes. Dividing a model's error by it gives a score that can be compared across series.

- Also: one-step scale
- Defined in: [Scale errors with MASE](beat-the-naive-baselines.md#scale-errors-with-mase)
- Address: https://rollingedition.com/concepts/model-evaluation/one-step-naive-error

## oracle check

In this book, the oracle check is a test of a forecast that splits a predicted total among clients: it splits the true total instead, to show how much of the error comes from the split alone.

- Computed from: share
- Defined in: [Split a total by share](make-the-total-add-up.md#split-a-total-by-share)
- Address: https://rollingedition.com/concepts/model-evaluation/oracle-check

## per-client model

In this book, a per-client model is a forecasting model fitted to one client's readings alone, so that each client has its own. It learns nothing from the other clients, and the number of fits grows with the number of clients.

- A kind of: local method
- Defined in: [Why a statistical model comes next](fit-statistical-models-per-client.md#why-a-statistical-model-comes-next)
- Address: https://rollingedition.com/concepts/time-series-forecasting/per-client-model

## poisoning check

In this book, the poisoning check is a test for leakage from the future: it replaces every value from a cutoff on with a wrong one, then confirms that whatever should depend only on earlier data stays the same.

- Defined in: [What goes wrong in production](keep-the-forecast-running.md#what-goes-wrong-ch10)
- Address: https://rollingedition.com/concepts/model-evaluation/poisoning-check

## pooled MAE

The pooled MAE is the mean absolute error taken over every forecast of every series together, giving one number for them all. Series with large values dominate it, which an average of each series' scaled error avoids.

- Contrasts with: mean per-client MASE
- A kind of: mean absolute error
- Defined in: [Measure what each feature adds](add-calendar-and-lag-features.md#measure-what-each-feature-adds)
- Address: https://rollingedition.com/concepts/model-evaluation/pooled-mae

## prediction interval

A prediction interval is a range that should contain a future value with a stated probability, such as 90%. It shows how uncertain a forecast is, which a single number can't.

- Also: band
- Comes before: conformal prediction
- Defined in: [Why one number is not enough](quantify-forecast-uncertainty.md#why-one-number-is-not-enough)
- Address: https://rollingedition.com/concepts/data-science/prediction-interval

## Prophet

Prophet is an open-source forecasting library from Meta that models a series as a trend plus seasonal patterns, holiday effects and error. It's made for business data with strong seasons, and for analysts who want to adjust a forecast by hand.

- True for: prophet 1.6.0
- Implemented by: prophet 1.6.0
- A kind of: per-client model
- Contrasts with: foundation model
- Defined in: [Where Prophet fits](compare-prophet-and-a-foundation-model.md#where-prophet-fits)
- Address: https://rollingedition.com/concepts/time-series-forecasting/prophet

## quantile loss

Quantile loss, also called pinball loss, is a score for a forecast of a quantile, such as the level that demand stays under 90% of the time. It charges each unit of a miss at the quantile's level when the actual value is above the forecast (0.9 in that case) and at one minus the level when it is below (0.1), then averages over the forecasts. Lower is better.

- Also: pinball loss
- A kind of: score
- Defined in: [Choose the level from the cost of error](quantify-forecast-uncertainty.md#choose-the-level-from-the-cost-of-error)
- Address: https://rollingedition.com/concepts/model-evaluation/quantile-loss

## rebuilt log

In this book, a rebuilt log is a record of past forecasts that was made afterwards, by running a model over old dates, instead of being saved at the time. It can contain information nobody had then, and so make the forecasts look better than they were.

- A kind of: leakage
- Contrasts with: forecast log
- Defined in: [Log every forecast before its actuals arrive](keep-the-forecast-running.md#log-every-forecast-before-actuals)
- Address: https://rollingedition.com/concepts/time-series-forecasting/rebuilt-log

## recursive prediction

Recursive prediction is a way to forecast several steps ahead with a model that predicts only one: each forecast is fed back as if it were a real reading, then used to predict the next. Errors can build up along the way.

- True for: mlforecast 1.1.0
- Implemented by: mlforecast 1.1.0
- Defined in: [Catch a lag that leaks the future](add-calendar-and-lag-features.md#catch-a-lag-that-leaks)
- Address: https://rollingedition.com/concepts/time-series-forecasting/recursive-prediction

## refit

A refit is fitting a forecasting model again on data that includes newer readings, so that its parameters keep up with change. It's often done on a schedule, such as once a week, and between refits the parameters stay as they are.

- Computed from: history
- Defined in: [Refit on a schedule](keep-the-forecast-running.md#refit-on-a-schedule)
- Address: https://rollingedition.com/concepts/time-series-forecasting/refit

## repeat hour

A repeat hour is the local clock hour that happens twice on the day clocks go back, such as 01:00 to 02:00 in mainland Portugal in October. A series kept in local time has two readings with the same time there, or one that holds both hours, unless it also keeps the offset from UTC.

- Also: clock_change_repeat
- Contrasts with: gap hour
- Defined in: [Load one client's hourly demand](forecast-tomorrows-demand.md#load-one-clients-demand)
- Address: https://rollingedition.com/concepts/time-series-forecasting/repeat-hour

## residual

A residual is the gap between an observed value and what a model gave for it: observed minus predicted. It's often measured on the data the model was fitted to, where patterns left in the residuals show what the model missed.

- Formula: `e = y - f`
- Comes before: conformal prediction
- A kind of: error
- Defined in: [Build intervals from residuals](quantify-forecast-uncertainty.md#build-intervals-from-residuals)
- Address: https://rollingedition.com/concepts/data-science/residual

## retiring a model

Retiring a model is taking it out of use for good, usually after another has taken over its work. A common reason is that its errors stay high even after it's fitted again on newer data.

- Also: retire a model
- Contrasts with: refit
- Defined in: [Know when to retire a model](keep-the-forecast-running.md#know-when-to-retire-a-model)
- Address: https://rollingedition.com/concepts/time-series-forecasting/retiring-a-model

## root mean squared error

The root mean squared error (RMSE) is a measure of forecast error: the square root of the average squared difference between forecast and actual. It's in the data's own units, and squaring makes large misses count for more than in the mean absolute error.

- Also: RMSE
- Formula: `RMSE = sqrt(mean((actual - forecast)^2))`
- A kind of: score
- A kind of: https://rollingedition.com/concepts/artificial-intelligence/root-mean-square
- Computed from: error
- Contrasts with: mean absolute error
- Implemented by: utilsforecast 0.2.17
- Defined in: [Score both on a held-out week](forecast-tomorrows-demand.md#score-on-a-held-out-week)
- Address: https://rollingedition.com/concepts/model-evaluation/rmse

## scaled error

A scaled error is a forecast error divided by the typical error of a simple method on the same series' own history. It has no units, so errors on large and small series can be compared or averaged.

- Computed from: error
- Comes before: mean absolute scaled error
- Defined in: [Scale errors with MASE](beat-the-naive-baselines.md#scale-errors-with-mase)
- Address: https://rollingedition.com/concepts/model-evaluation/scaled-error

## score

A score, in forecasting, is one number that sums up how good a set of forecasts was against what happened, such as the average size of the misses. Two methods' scores compare fairly only on the same series and periods, forecast equally far ahead.

- Comes before: backtest
- Defined in: [Score both on a held-out week](forecast-tomorrows-demand.md#score-on-a-held-out-week)
- Address: https://rollingedition.com/concepts/model-evaluation/score

## season

In a time series, the season is the pattern that repeats at a fixed interval, such as every day, week or year, and also one full cycle of it. Many forecasting methods model it separately from the trend, the slow rise or fall.

- Part of: ETS
- Part of: Prophet
- Defined in: [Why a statistical model comes next](fit-statistical-models-per-client.md#why-a-statistical-model-comes-next)
- Address: https://rollingedition.com/concepts/time-series-forecasting/season

## seasonal naive

Seasonal naive is a simple forecast that predicts each future value to be the last one observed at the same point in the season, such as the same hour yesterday. It's used as a baseline that other forecasts have to beat.

- Also: SeasonalNaive
- Formula: `y(t - 24)`
- A kind of: baseline
- Implemented by: statsforecast 2.1.1
- Defined in: [Forecast the next day with seasonal naive](forecast-tomorrows-demand.md#forecast-with-seasonal-naive)
- Address: https://rollingedition.com/concepts/time-series-forecasting/seasonal-naive

## seasonal scale

The seasonal scale is the divisor in a scaled forecast error: the average absolute error, on past data, of repeating the value from one season earlier, such as the same hour yesterday. A miss smaller than that average gives a scaled error below 1.

- Formula: `scale = mean of |y(t) - y(t - 24)|`
- Computed from: seasonal naive
- Measured from: history
- Contrasts with: one-step naive error
- Part of: mean absolute scaled error
- Defined in: [Scale errors with MASE](beat-the-naive-baselines.md#scale-errors-with-mase)
- Address: https://rollingedition.com/concepts/model-evaluation/seasonal-scale

## share

A share, in forecasting a group of series, is the part of the total that one series accounts for, such as one shop's portion of all sales. Multiplying a forecast of the total by each share gives a forecast for each series.

- Computed from: history
- Defined in: [Split a total by share](make-the-total-add-up.md#split-a-total-by-share)
- Address: https://rollingedition.com/concepts/time-series-forecasting/share

## shift test

In this book, the shift test is a check for leaks from the future: it computes a feature from past data only and again from the whole series, and any difference means the feature used later values.

- Computed from: feature
- Defined in: [Check a backtest for leakage](backtest-without-looking-ahead.md#check-a-backtest-for-leakage)
- Address: https://rollingedition.com/concepts/model-evaluation/shift-test

## start rule

In this book, the start rule says that each time series begins at its first non-zero reading, and the zeros before it are dropped, because they mean that the meter hadn't started, not that demand was zero.

- Defined in: [Start each series at its first reading](fit-statistical-models-per-client.md#start-each-series-at-its-first-reading)
- Address: https://rollingedition.com/concepts/time-series-forecasting/start-rule

## statistical model

A statistical model, in forecasting, describes in equations how each value in a series comes from what went before it, with random error added. The numbers in the equations are estimated from past data, and the model then carries the pattern forward as its forecast.

- Kinds: ETS
- Kinds: ARIMA
- Contrasts with: seasonal naive
- Defined in: [Why a statistical model comes next](fit-statistical-models-per-client.md#why-a-statistical-model-comes-next)
- Address: https://rollingedition.com/concepts/time-series-forecasting/statistical-model

## step back operator

The step back operator, usually called the backshift or lag operator and written B, replaces a value in a time series with the one before it: applied to today's value, it gives yesterday's. It is used to write forecasting models compactly.

- Defined in: [Fit a fixed seasonal ARIMA](fit-statistical-models-per-client.md#fit-a-fixed-seasonal-arima)
- Address: https://rollingedition.com/concepts/time-series-forecasting/step-back-operator

## sustained drift

In this book, sustained drift is a rise in a model's error that lasts for several periods in a row, with no passing cause such as a holiday. It is a sign that the data has changed, and that the model needs retraining or replacing.

- Measured from: flag
- Defined in: [Know when to retire a model](keep-the-forecast-running.md#know-when-to-retire-a-model)
- Address: https://rollingedition.com/concepts/time-series-forecasting/sustained-drift

## target

A target, or label, is the value that a supervised model learns to predict, known for each row of its training data. The other columns, the features, are what it predicts from.

- Part of: feature table
- Close to: https://rollingedition.com/concepts/natural-language-processing/target
- Defined in: [Turn history into features](add-calendar-and-lag-features.md#turn-history-into-features)
- Address: https://rollingedition.com/concepts/feature-engineering/target

## target half

The target half is the part of this book's leak check, the shift test, that covers the hours being forecast. It computes each feature for those hours from the readings known before the forecast, and again from the whole series, and a difference means the feature needs a reading that the forecast can't have.

- Part of: shift test
- Defined in: [Check a backtest for leakage](backtest-without-looking-ahead.md#check-a-backtest-for-leakage)
- Address: https://rollingedition.com/concepts/model-evaluation/target-half

## time series

A time series is a sequence of readings of one quantity in time order, such as a shop's sales each day or a home's electricity use each hour. The order matters, because what comes next often depends on what came before.

- Defined in: [Load one client's hourly demand](forecast-tomorrows-demand.md#load-one-clients-demand)
- Address: https://rollingedition.com/concepts/time-series-forecasting/time-series

## top-down

Top-down forecasting is a way to forecast a hierarchy, such as stores within regions: forecast the total at the top, then divide it among the parts by proportions, often taken from past data. The parts then always add up to the total.

- Also: top-down split
- Computed from: direct total
- Computed from: share
- Defined in: [Why the total needs a check](make-the-total-add-up.md#why-the-total-needs-a-check)
- Address: https://rollingedition.com/concepts/time-series-forecasting/top-down

## trailing mean

A trailing mean is a moving average over a fixed number of the most recent values, such as the last 24 hours. Unlike a centred average, it uses nothing later than the moment it describes.

- A kind of: feature
- Defined in: [Check a backtest for leakage](backtest-without-looking-ahead.md#check-a-backtest-for-leakage)
- Address: https://rollingedition.com/concepts/feature-engineering/trailing-mean

## training row

A training row is one example a model learns from: the input features for one case, together with its known answer, called the target.

- Also: training rows
- Part of: feature table
- Part of: https://rollingedition.com/concepts/model-evaluation/training-set
- Contrasts with: forecast row
- Computed from: history
- Defined in: [Turn history into features](add-calendar-and-lag-features.md#turn-history-into-features)
- Address: https://rollingedition.com/concepts/feature-engineering/training-row

## trend

The trend is the long-run direction of a time series, such as sales rising year after year, once seasonal swings and random noise are set aside.

- Part of: ETS
- Part of: Prophet
- Defined in: [Why a statistical model comes next](fit-statistical-models-per-client.md#why-a-statistical-model-comes-next)
- Address: https://rollingedition.com/concepts/time-series-forecasting/trend

## uncovered band

In this book, an uncovered band is a forecast range that contains far fewer of the real values than it promises, for several days, which is a sign that the model needs refitting or replacing.

- Measured from: coverage
- Defined in: [Know when to retire a model](keep-the-forecast-running.md#know-when-to-retire-a-model)
- Address: https://rollingedition.com/concepts/time-series-forecasting/uncovered-band

## window

A window, in testing forecasts on past data, is one round of the test: the moment to forecast from (the cutoff), the stretch after it to be forecast, and the forecast made from data before the cutoff. Several windows show whether results hold over time.

- Part of: backtest
- Defined in: [The case and its data](forecast-tomorrows-demand.md#the-case-and-its-data)
- Address: https://rollingedition.com/concepts/time-series-forecasting/window
