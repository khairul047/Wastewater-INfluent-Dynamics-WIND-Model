"""WIND reservoir and exponential-delay infiltration; rainfall stays in mm."""

import numpy as np


def infiltration(
    rainfall_mm,
    dt_s,
    method="reservoir",
    Kinf=44500.0,
    a_inf=0.07,
    a_loss=0.03,
    threshold_mm=2.0,
    kd=4 / 3600,
    initial_storage_mm=0.0,
    use_seasonal=False,
    seasonal=1.0,
    alpha=0.3,
):
    """Calculate infiltration discharge in m3/s.

    Rainfall, storage, and initial memory are in mm; dt_s is in seconds.
    Kinf is a rainfall-to-flow gain in m3/mm, and kd is an exponential
    decay rate in 1/s. 

    The reservoir adds interval rainfall to stored water, releases a_inf of
    storage above threshold_mm, and removes a_loss of total available storage.
    Both fractions are dimensionless and apply once per input interval;
    their sum must not exceed 1. Released depth is multiplied by Kinf and
    divided by the interval duration to obtain discharge.

    The exponential method updates rainfall memory as
    h[i] = h[i-1] * exp(-kd * dt[i]) + rain[i], then returns Kinf * h[i] / dt[i].


    When enabled, seasonal correction multiplies discharge by seasonal**alpha.
    Seasonal factors are dimensionless; alpha controls their strength.
    """
    rain = np.asarray(rainfall_mm, dtype=float)
    dt = np.broadcast_to(np.asarray(dt_s, dtype=float), rain.shape)
    gain = np.broadcast_to(np.asarray(Kinf, dtype=float), rain.shape)
    if method not in ("reservoir", "exponential"):
        raise ValueError("method must be reservoir or exponential.")
    if rain.ndim != 1 or rain.size == 0:
        raise ValueError("Rainfall must be a nonempty one-dimensional array.")
    if np.any(~np.isfinite(gain)) or np.any(gain < 0):
        raise ValueError("Kinf must be finite and nonnegative.")
    if not np.isfinite(initial_storage_mm) or initial_storage_mm < 0:
        raise ValueError("Initial storage must be finite and nonnegative.")
    if method == "exponential" and (not np.isfinite(kd) or kd < 0):
        raise ValueError("kd must be finite and nonnegative in 1/s.")
    if use_seasonal:
        factors = np.broadcast_to(np.asarray(seasonal, dtype=float), rain.shape)
        if np.any(~np.isfinite(factors)) or np.any(factors < 0):
            raise ValueError("Seasonal factors must be finite and nonnegative.")
        if not np.isfinite(alpha) or alpha < 0:
            raise ValueError("alpha must be finite and nonnegative.")
    Q = np.zeros(len(rain))
    h = float(initial_storage_mm)

    if np.any(~np.isfinite(dt)) or np.any(dt <= 0):
        raise ValueError("dt_s must contain finite, positive interval durations.")
    if np.any(~np.isfinite(rain)) or np.any(rain < 0):
        raise ValueError("Rainfall depths must be finite and nonnegative.")

    if method == "reservoir":
        if (
            not np.isfinite(a_inf)
            or not np.isfinite(a_loss)
            or a_inf < 0
            or a_loss < 0
            or a_inf + a_loss > 1
        ):
            raise ValueError(
                "a_inf and a_loss must be nonnegative dimensionless fractions with sum <= 1."
            )
        if (
            not np.isfinite(h)
            or h < 0
            or not np.isfinite(threshold_mm)
            or threshold_mm < 0
        ):
            raise ValueError(
                "Initial storage and the infiltration threshold must be finite and nonnegative."
            )
        for i, (P, step) in enumerate(zip(rain, dt)):
            # Both releases use storage after adding this interval's rainfall.
            available_mm = h + P
            infiltration_mm = a_inf * max(available_mm - threshold_mm, 0.0)
            loss_mm = a_loss * available_mm
            h = max(available_mm - infiltration_mm - loss_mm, 0.0)
            # mm * (m3/mm) / s = m3/s; only the resulting volume is time-scaled.
            Q[i] = gain[i] * infiltration_mm / step
    else:  # Exponential rainfall-memory response.
        for i, (P, step) in enumerate(zip(rain, dt)):
            # Decay previous memory over this interval, then add its rainfall.
            h = h * np.exp(-kd * step) + P
            delayed_rain_mm_s = (
                h / step
            )  # Memory depth divided by the interval duration.
            Q[i] = gain[i] * delayed_rain_mm_s

    if use_seasonal:
        # Apply the seasonal power multiplier after the memory calculation.
        Q *= np.asarray(seasonal, dtype=float) ** alpha
    return Q
