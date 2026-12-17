"""Base wastewater flow from a constant value or population and industry."""

import numpy as np
import pandas as pd

# Hourly household pattern, starting at 00:00. Values are not normalized.
HOUSEHOLD_HOURLY = np.array(
    [
        0.48,
        0.32,
        0.32,
        0.16,
        0.16,
        0.16,
        1.44,
        2.08,
        2.88,
        1.44,
        0.96,
        0.80,
        0.80,
        0.80,
        0.80,
        0.96,
        1.28,
        1.76,
        1.92,
        1.44,
        1.12,
        0.80,
        0.64,
        0.48,
    ]
)
# Weekly factors are ordered Monday through Sunday.
# Industry uses Friday 1.2, Saturday 0.40, and Sunday 0.20.
HOUSEHOLD_WEEKLY = np.array([1.0, 1.0, 1.0, 1.0, 1.0, 0.92, 0.88])
INDUSTRIAL_WEEKLY = np.array([1.0, 1.0, 1.0, 1.0, 1.2, 0.40, 0.20])


def _mean_pattern(dates, dt_s, hourly_week):
    """Average a repeating weekly pattern across each simulation interval."""
    start = np.asarray(
        dates.dayofweek * 86400
        + dates.hour * 3600
        + dates.minute * 60
        + dates.second
        + dates.microsecond / 1e6
        + dates.nanosecond / 1e9
    )
    
    cumulative = np.r_[0.0, np.cumsum(hourly_week) * 3600.0]
    hours = np.arange(169) * 3600.0

    def integral(seconds):
        weeks, remainder = np.divmod(seconds, 7 * 86400.0)
        return weeks * cumulative[-1] + np.interp(remainder, hours, cumulative)

    return (integral(start + dt_s) - integral(start)) / dt_s


def bwf(
    dates,
    dt_s,
    mode="constant",
    BWF=0.0,
    population=0,
    per_capita_m3_day=0.0,
    industrial_m3_day=0.0,
):
    """Return BWF in m3/s [L^3/T].

    Constant mode uses only BWF [m3/s]. Population mode uses population,
    per_capita_m3_day [m3/person/day], and industrial_m3_day [m3/day].
    Only population mode applies temporal factors.
    """
    dates = pd.DatetimeIndex(dates)
    dt_s = np.broadcast_to(np.asarray(dt_s, dtype=float), len(dates))
    if mode not in ("constant", "population"):
        raise ValueError("BWF mode must be constant or population.")
    if np.any(~np.isfinite(dt_s)) or np.any(dt_s <= 0):
        raise ValueError("dt_s must be finite and positive.")
    active = [BWF] if mode == "constant" else [population, per_capita_m3_day, industrial_m3_day]
    if any(not np.isfinite(value) or value < 0 for value in active):
        raise ValueError("Active BWF parameters must be finite and nonnegative.")
    if mode == "constant":
        return np.full(len(dates), BWF, dtype=float)

    household_week = (HOUSEHOLD_WEEKLY[:, None] * HOUSEHOLD_HOURLY).ravel()
    industrial_week = np.repeat(INDUSTRIAL_WEEKLY, 24)
    household = population * per_capita_m3_day / 86400.0
    industry = industrial_m3_day / 86400.0
    return household * _mean_pattern(
        dates, dt_s, household_week
    ) + industry * _mean_pattern(dates, dt_s, industrial_week)
