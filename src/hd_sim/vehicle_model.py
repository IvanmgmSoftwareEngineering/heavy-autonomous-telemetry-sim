from __future__ import annotations

from dataclasses import dataclass
import math

GRAVITY_MPS2 = 9.80665
MIN_MASS_KG = 1_000.0
MAX_MASS_KG = 60_000.0
MIN_GRADE_PCT = -25.0
MAX_GRADE_PCT = 25.0
MIN_EFFECTIVE_DECEL_MPS2 = 0.5
MAX_DECEL_MPS2 = 12.0


@dataclass(frozen=True)
class HeavyVehicleState:
    mass_kg: float
    speed_mps: float
    grade_pct: float
    decel_mps2: float


def _require_finite_float(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(value).__name__}.")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{name} must be finite, got {value!r}.")
    return num


def clamp_vehicle_state(state: HeavyVehicleState) -> HeavyVehicleState:
    """Return a physically bounded copy of HeavyVehicleState."""
    mass_kg = _require_finite_float(state.mass_kg, "mass_kg")
    speed_mps = _require_finite_float(state.speed_mps, "speed_mps")
    grade_pct = _require_finite_float(state.grade_pct, "grade_pct")
    decel_mps2 = _require_finite_float(state.decel_mps2, "decel_mps2")

    if mass_kg <= 0.0:
        raise ValueError(f"mass_kg must be positive, got {mass_kg}.")
    if decel_mps2 <= 0.0:
        raise ValueError(f"decel_mps2 must be positive, got {decel_mps2}.")

    clamped_mass = min(max(mass_kg, MIN_MASS_KG), MAX_MASS_KG)
    clamped_speed = max(0.0, speed_mps)
    clamped_grade = min(max(grade_pct, MIN_GRADE_PCT), MAX_GRADE_PCT)
    clamped_decel = min(max(decel_mps2, MIN_EFFECTIVE_DECEL_MPS2), MAX_DECEL_MPS2)

    return HeavyVehicleState(
        mass_kg=clamped_mass,
        speed_mps=clamped_speed,
        grade_pct=clamped_grade,
        decel_mps2=clamped_decel,
    )


def effective_decel_mps2(state: HeavyVehicleState) -> float:
    """Compute gravity-adjusted deceleration (m/s^2) with explicit actuator clamping.

    Negative grade_pct represents a downhill slope (reduces net braking decel).
    """
    bounded = clamp_vehicle_state(state)
    slope_accel_mps2 = GRAVITY_MPS2 * (bounded.grade_pct / 100.0)
    # In a descent (grade_pct < 0), gravity adds forward acceleration (+|slope_accel|).
    net_decel = bounded.decel_mps2 + slope_accel_mps2
    return max(MIN_EFFECTIVE_DECEL_MPS2, net_decel)


def stopping_distance_m(state: HeavyVehicleState) -> float:
    """Deterministic braking distance estimate (m) under clamped kinematics."""
    bounded = clamp_vehicle_state(state)
    if bounded.speed_mps == 0.0:
        return 0.0
    a_eff = effective_decel_mps2(bounded)
    return (bounded.speed_mps ** 2) / (2.0 * a_eff)
