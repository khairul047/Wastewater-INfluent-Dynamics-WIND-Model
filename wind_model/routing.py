"""Route the summed component flow through a linear sewer reservoir."""
import numpy as np


def routing(inflow_m3_s, dt_s, residence_time_s=0.0):
    """Return discharge in m3/s, starting at the first input flow.

    Each row advances the state by dt_s seconds. Missing input rows do not
    create extra routing updates. A zero residence time returns the input.
    """
    inflow = np.asarray(inflow_m3_s, dtype=float)
    dt = np.broadcast_to(np.asarray(dt_s, dtype=float), inflow.shape)
    if inflow.ndim != 1 or inflow.size == 0:
        raise ValueError("Inflow must be a nonempty one-dimensional array.")
    if np.any(~np.isfinite(inflow)) or np.any(inflow < 0):
        raise ValueError("Inflow must be finite and nonnegative.")
    if np.any(~np.isfinite(dt)) or np.any(dt <= 0):
        raise ValueError("dt_s must be finite and positive.")
    if not np.isfinite(residence_time_s) or residence_time_s < 0:
        raise ValueError("Residence time must be finite and nonnegative.")
    out = np.empty_like(inflow)
    previous = inflow[0]
    for i, (value, step) in enumerate(zip(inflow, dt)):
        previous = (residence_time_s * previous + step * value) / (residence_time_s + step)
        out[i] = previous
    return out
