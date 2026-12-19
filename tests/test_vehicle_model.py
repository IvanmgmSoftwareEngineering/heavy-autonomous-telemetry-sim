import math
import pytest

from hd_sim.vehicle_model import (
    HeavyVehicleState,
    effective_decel_mps2,
    stopping_distance_m,
)


@pytest.mark.parametrize("bad_speed", [float("nan"), float("inf"), float("-inf")])
def test_stopping_distance_rejects_non_finite(bad_speed: float) -> None:
    state = HeavyVehicleState(mass_kg=40000.0, speed_mps=bad_speed, grade_pct=0.0, decel_mps2=3.5)
    with pytest.raises(ValueError, match="speed_mps"):
        stopping_distance_m(state)


def test_downhill_reduces_effective_decel_and_increases_stopping_distance() -> None:
    flat = HeavyVehicleState(mass_kg=40000.0, speed_mps=22.0, grade_pct=0.0, decel_mps2=3.6)
    steep = HeavyVehicleState(mass_kg=40000.0, speed_mps=22.0, grade_pct=-10.0, decel_mps2=3.6)

    assert effective_decel_mps2(steep) < effective_decel_mps2(flat)
    assert stopping_distance_m(steep) > stopping_distance_m(flat)
    assert math.isfinite(stopping_distance_m(steep))
