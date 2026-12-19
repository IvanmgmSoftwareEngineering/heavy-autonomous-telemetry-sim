from dataclasses import dataclass
from enum import Enum


class DispatchDecision(str, Enum):
    ALLOW = "allow"
    WARN_LOW_MARGIN = "warn_low_margin"
    MRC_REQUIRED = "mrc_required"


@dataclass(frozen=True)
class DutyWindowState:
    remaining_driving_min: float
    minutes_to_next_safe_parking: float
    required_segment_min: float
    buffer_min: float = 15.0


def evaluate_duty_guard(state: DutyWindowState) -> DispatchDecision:
    """Evaluate EU 561/2006-style duty limits and safe parking reachability as a dispatch guard."""
    # Treat regulatory and parking reachability as hard mission constraints, not UI warnings.
    if state.remaining_driving_min <= 0.0 or state.minutes_to_next_safe_parking > state.remaining_driving_min:
        return DispatchDecision.MRC_REQUIRED
    if state.remaining_driving_min < (state.required_segment_min + state.buffer_min):
        return DispatchDecision.WARN_LOW_MARGIN
    return DispatchDecision.ALLOW
