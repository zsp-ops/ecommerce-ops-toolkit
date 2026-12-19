"""Month-end forecasting and pace-to-target.

Two deliberately simple, auditable methods are blended 50/50:

* **Rhythm method** - this month's MTD divided by the share of the month
  that had elapsed by the same date last year. Captures seasonality and
  campaign timing.
* **Trend method** - MTD plus the remaining days at a trimmed recent daily
  average (highest day dropped, so one campaign spike cannot inflate the
  whole tail), scaled by last year's late-month decay factor.

Neither method is trusted alone; the blend is reported with both components
so an operator can see the disagreement instead of a false-precision point.
"""
from __future__ import annotations

from dataclasses import dataclass
from statistics import mean


@dataclass(frozen=True)
class Forecast:
    rhythm: float
    trend: float
    blended: float
    mtd: float
    remaining_days: int
    recent_daily_used: float

    @property
    def spread(self) -> float:
        """Relative disagreement between the two methods."""
        return abs(self.rhythm - self.trend) / self.blended if self.blended else 0.0


def rhythm_forecast(mtd: float, prior_elapsed_share: float) -> float:
    if not 0 < prior_elapsed_share <= 1:
        raise ValueError("prior_elapsed_share must be in (0, 1]")
    return mtd / prior_elapsed_share


def trimmed_daily_average(daily: list[float], window: int = 7) -> float:
    """Mean of the last ``window`` days with the single highest day removed."""
    if not daily:
        raise ValueError("daily series is empty")
    recent = daily[-window:]
    if len(recent) >= 3:
        recent = sorted(recent)[:-1]
    return mean(recent)


def trend_forecast(mtd: float, daily: list[float], remaining_days: int,
                   decay: float = 1.0, window: int = 7) -> tuple[float, float]:
    if remaining_days < 0:
        raise ValueError("remaining_days must be >= 0")
    if decay <= 0:
        raise ValueError("decay must be > 0")
    avg = trimmed_daily_average(daily, window)
    return mtd + remaining_days * avg * decay, avg


def blended_forecast(mtd: float, daily: list[float], remaining_days: int,
                     prior_elapsed_share: float, decay: float = 1.0,
                     weight_trend: float = 0.5) -> Forecast:
    if not 0 <= weight_trend <= 1:
        raise ValueError("weight_trend must be in [0, 1]")
    rhythm = rhythm_forecast(mtd, prior_elapsed_share)
    trend, avg = trend_forecast(mtd, daily, remaining_days, decay)
    blended = rhythm * (1 - weight_trend) + trend * weight_trend
    return Forecast(rhythm=rhythm, trend=trend, blended=blended, mtd=mtd,
                    remaining_days=remaining_days, recent_daily_used=avg)


@dataclass(frozen=True)
class Pace:
    target: float
    achieved: float
    completion: float
    remaining_amount: float
    remaining_days: int
    required_daily: float
    on_track: bool


def pace_to_target(target: float, achieved: float, remaining_days: int,
                   recent_daily: float | None = None) -> Pace:
    """What must each remaining day deliver to hit ``target``?"""
    if target <= 0:
        raise ValueError("target must be > 0")
    if remaining_days < 0:
        raise ValueError("remaining_days must be >= 0")
    remaining = max(target - achieved, 0.0)
    required = remaining / remaining_days if remaining_days else remaining
    on_track = remaining == 0 or (
        recent_daily is not None and recent_daily >= required)
    return Pace(target=target, achieved=achieved,
                completion=achieved / target, remaining_amount=remaining,
                remaining_days=remaining_days, required_daily=required,
                on_track=on_track)


def forecast_error(forecast: float, actual: float) -> float | None:
    """Signed relative error, for month-end forecast bookkeeping."""
    if actual == 0:
        return None
    return (forecast - actual) / actual
