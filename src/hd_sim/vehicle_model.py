from dataclasses import dataclass

GRAVITY = 9.81


@dataclass(frozen=True)
class HeavyVehicleState:
    mass_kg: float
    speed_mps: float
    grade_pct: float
    decel_mps2: float


def stopping_distance_m(state: HeavyVehicleState) -> float:
    """Compute approximate longitudinal stopping distance accounting for road grade."""
    if state.speed_mps <= 0:
        return 0.0
    grade_factor = state.grade_pct / 100.0
    # Downhill grades reduce net deceleration and penalize stopping margin before any AI policy.
    effective_decel = max(0.5, state.decel_mps2 + GRAVITY * grade_factor)
    return (state.speed_mps ** 2) / (2.0 * effective_decel)
