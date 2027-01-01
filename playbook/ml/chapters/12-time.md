# Time series
part: Beyond labels
blurb: Forecasting without fooling yourself, on eight years of hourly weather.

Time data has order, and order changes the rules: you may only use the past, and tomorrow resembles today whether or not your model is clever.

{{fig:season|Hourly temperature in Jena, Germany. Two cycles at once: a yearly one and a daily one.}}

Any series is roughly **trend + seasonality + events + noise**. Find each by eye before you model.

## Baselines that embarrass people

- **Last value**: tomorrow = today.
- **Seasonal**: same hour yesterday, same week last year.

Beat both or go home.

## Features, each one knowable at the time

{{code:timeseries.py#feats}}

The shift by `horizon` is everything. If you forecast 24 hours ahead, the most recent value you may use is 24 hours old.

## What happened

Trained on all earlier years, tested on 2014, 2015 and 2016 in turn. Average error in °C:

{{fig:forecast|Skill depends on distance. One hour ahead is easy, six hours shows real gain, a day ahead barely beats "same as yesterday".}}

| Ahead | Last value | Same hour, last day | Ridge | LightGBM |
|---|---|---|---|---|
| 1 h | 0.68 | 2.55 | **0.42** | 0.43 |
| 6 h | 3.22 | 2.55 | 1.75 | **1.58** |
| 24 h | 2.55 | 2.55 | **2.41** | 2.46 |
| 72 h | 3.73 | 3.73 | **3.18** | 3.34 |

Be honest about what this says. At 24 hours, all that work improved on "same as yesterday" by **5%**. Simple ridge beat boosting three times out of four. The model needs *new information*, such as pressure and wind elsewhere, and not more cleverness. Spotting this is a skill.

## Classical methods

| Method | In plain words |
|---|---|
| Exponential smoothing | Weighted average, recent counts more; add trend and season (Holt-Winters) |
| ARIMA | Predict changes from past values (AR) and past errors (MA), after differencing (I) |
| State space, Kalman filter | Track a hidden value through noisy readings |
| One global boosted model | One model for 10,000 products, with product features. Strong in retail |
| Foundation models | Pretrained on many series; useful with little history. Compare with the seasonal baseline |

**Stationary** means that the mean and spread do not drift. ARIMA needs it; **differencing** (modelling the change) usually provides it. **Autocorrelation** shows how a series relates to its own past; spikes at 24 mean a daily cycle.

## Practical points

- **Backtest** with several cut-off dates, and report each, not only the mean.
- **Predict a range.** Stock decisions need the 90th percentile.
- **Many steps ahead**: one model per horizon (steadier) or feed predictions back in (errors build up).
- **Hierarchy**: shop forecasts should add up to the region's.
- **Will you know it in time?** Tomorrow's temperature is not known today. Use the *forecast* that existed.

> [!say] "Forecast demand for 5,000 products."
> I'd start with "same week last year" and a seasonal average. Then one global LightGBM across all products, with lags, calendar, price and promotion features, all shifted to what's known at ordering time. I'd backtest over several periods, score with a loss that reflects overstock against stockout, and predict a quantile for ordering. New products borrow from similar ones through category features.
