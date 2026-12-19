"""Robust anomaly detection for daily series (median / MAD).

Mean-and-stddev z-scores are themselves dragged by the spike they are meant
to catch. Median absolute deviation is not, which matters for campaign days.
"""
from __future__ import annotations

from dataclasses import dataclass
from statistics import median


@dataclass(frozen=True)
class Anomaly:
    index: int
    value: float
    modified_z: float
    direction: str  # "spike" | "dip"


def modified_zscores(series: list[float]) -> list[float]:
    if not series:
        return []
    med = median(series)
    mad = median([abs(x - med) for x in series])
    if mad == 0:
        return [0.0] * len(series)
    return [0.6745 * (x - med) / mad for x in series]


def detect_anomalies(series: list[float], threshold: float = 3.5) -> list[Anomaly]:
    """Flag points whose modified z-score exceeds ``threshold``."""
    out = []
    for i, (value, z) in enumerate(zip(series, modified_zscores(series))):
        if abs(z) >= threshold:
            out.append(Anomaly(i, value, z, "spike" if z > 0 else "dip"))
    return out


def clean_series(series: list[float], threshold: float = 3.5) -> list[float]:
    """Series with anomalies replaced by the median (for forecast bases).

    Campaign spikes must not leak into an extrapolation base; replacing them
    with the median keeps the calendar length intact.
    """
    if not series:
        return []
    med = median(series)
    bad = {a.index for a in detect_anomalies(series, threshold)}
    return [med if i in bad else v for i, v in enumerate(series)]
