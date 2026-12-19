from dataclasses import dataclass
from enum import Enum


class OddStatus(str, Enum):
    NOMINAL = "nominal"
    DEGRADED = "degraded"
    EXIT_ODD = "exit_odd"


@dataclass(frozen=True)
class CorridorConditions:
    friction_coeff: float
    visibility_m: float
    grade_pct: float
    comms_latency_ms: float


def evaluate_odd(conditions: CorridorConditions) -> OddStatus:
    """Evaluate environmental, road-geometry, and telemetry-link bounds for C+E autonomy."""
    # Heavy combinations lose margin early on low mu or high link latency; exit ODD before actuator saturation.
    if (
        conditions.friction_coeff < 0.30
        or conditions.visibility_m < 60.0
        or conditions.comms_latency_ms > 500.0
    ):
        return OddStatus.EXIT_ODD
    if (
        conditions.friction_coeff < 0.55
        or conditions.visibility_m < 150.0
        or abs(conditions.grade_pct) > 6.0
        or conditions.comms_latency_ms > 200.0
    ):
        return OddStatus.DEGRADED
    return OddStatus.NOMINAL
