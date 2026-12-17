"""Direct rainfall runoff for combined sewer systems."""

import numpy as np


def direct_runoff(rainfall_mm, dt_s, sewer_system="CSS", Kdirect=1600.0):
    """Return direct runoff in m3/s [L^3/T].

    rainfall_mm is rainfall depth per timestep [L], retained in mm.
    Kdirect is m3/mm [L^3/L]; dt_s is seconds [T].
    Kdirect*rainfall_mm gives interval volume; dividing by dt_s gives flow.
    The direct contribution is zero for a separate sewer system (SSS).
    """
    rain = np.asarray(rainfall_mm, dtype=float)
    if sewer_system not in ("SSS", "CSS"):
        raise ValueError("sewer_system must be SSS or CSS.")
    dt = np.broadcast_to(np.asarray(dt_s, dtype=float), rain.shape)
    if rain.ndim != 1 or rain.size == 0 or np.any(~np.isfinite(rain)) or np.any(rain < 0):
        raise ValueError("Rainfall must be a nonempty array of finite nonnegative depths.")
    if np.any(~np.isfinite(dt)) or np.any(dt <= 0):
        raise ValueError("dt_s must be finite and positive.")
    if not np.isfinite(Kdirect) or Kdirect < 0:
        raise ValueError("Kdirect must be finite and nonnegative.")
    if sewer_system == "SSS":
        return np.zeros_like(rain)
    return Kdirect * rain / np.asarray(dt_s, dtype=float)
