"""Forecast tomorrow's weather from eight years of hourly data. Baselines first."""
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.linear_model import Ridge
from data import jena
from plot import *
# region feats
def make_features(s, horizon):
    """Every feature must be known at the moment we forecast: shift by the horizon."""
    f = pd.DataFrame(index=s.index)
    for lag in (0, 1, 2, 3, 6, 12, 24, 48, 168): f[f"lag{lag}"] = s.shift(horizon + lag)
    f["mean24"] = s.shift(horizon).rolling(24).mean()
    f["change24"] = s.shift(horizon) - s.shift(horizon + 24)
    day, hour = f.index.day_of_year, f.index.hour
    f["sin_year"], f["cos_year"] = np.sin(2 * np.pi * day / 365.25), np.cos(2 * np.pi * day / 365.25)
    f["sin_day"], f["cos_day"] = np.sin(2 * np.pi * hour / 24), np.cos(2 * np.pi * hour / 24)
    return f
# endregion
if __name__ == "__main__":
    s = jena().resample("1h").mean().interpolate(limit=6); R = {}
    for h in (1, 6, 24, 72):
        d = make_features(s, h).assign(y=s, naive=s.shift(h), same=s.shift(int(np.ceil(h / 24)) * 24)).dropna(); e = {k: [] for k in ("Last value", "Same hour, last day", "Ridge", "LightGBM")}
        for yr in (2014, 2015, 2016):                         # walk forward: train on all earlier years
            a, b = d[d.index.year < yr], d[d.index.year == yr]; X = [c for c in d if c not in ("y", "naive", "same")]; mae = lambda p: float(np.abs(p - b.y).mean())
            e["Last value"].append(mae(b.naive)); e["Same hour, last day"].append(mae(b.same)); e["Ridge"].append(mae(Ridge().fit(a[X], a.y).predict(b[X]))); e["LightGBM"].append(mae(lgb.LGBMRegressor(n_estimators=250, learning_rate=.05, verbose=-1, n_jobs=3).fit(a[X], a.y).predict(b[X])))
        R[h] = {k: float(np.mean(v)) for k, v in e.items()}
    fig, ax = plt.subplots(); hs = list(R)
    for k, c in (("Same hour, last day", MUTE), ("Last value", O), ("Ridge", A), ("LightGBM", B)): ax.plot(range(4), [R[h][k] for h in hs], color=c, marker="o", label=k)
    ax.set_xticks(range(4), [f"{h} h" for h in hs]); ax.set(xlabel="How far ahead", ylabel="Average error (°C)", ylim=(0, None)); ax.legend(frameon=False, loc="lower right"); save(fig, "forecast")
    w = s["2015-06-01":"2015-06-10"]; fig, ax = plt.subplots(2, 1, figsize=(6.6, 4.4)); ax[0].plot(s.resample("1D").mean(), color=B, lw=1); ax[0].set_ylabel("°C, daily"); ax[1].plot(w, color=B); ax[1].set_ylabel("°C, hourly"); ax[1].xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d Jun")); ax[1].xaxis.set_major_locator(matplotlib.dates.DayLocator(interval=3)); save(fig, "season"); record("timeseries", mae=R, rows=len(s))
