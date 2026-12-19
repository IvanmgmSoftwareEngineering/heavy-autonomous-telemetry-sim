from hd_sim.vehicle_model import HeavyVehicleState, stopping_distance_m


def test_downhill_grade_increases_stopping_distance() -> None:
    flat_state = HeavyVehicleState(
        mass_kg=40000.0,
        speed_mps=22.0,
        grade_pct=0.0,
        decel_mps2=4.5,
    )
    # Negative grade represents a descent, reducing net deceleration and lengthening stopping distance.
    downhill_state = HeavyVehicleState(
        mass_kg=40000.0,
        speed_mps=22.0,
        grade_pct=-7.0,
        decel_mps2=4.5,
    )
    assert stopping_distance_m(downhill_state) > stopping_distance_m(flat_state)


def test_uphill_grade_shortens_stopping_distance() -> None:
    flat_state = HeavyVehicleState(
        mass_kg=40000.0,
        speed_mps=22.0,
        grade_pct=0.0,
        decel_mps2=4.5,
    )
    uphill_state = HeavyVehicleState(
        mass_kg=40000.0,
        speed_mps=22.0,
        grade_pct=6.0,
        decel_mps2=4.5,
    )
    assert stopping_distance_m(uphill_state) < stopping_distance_m(flat_state)


def test_zero_speed_returns_zero_distance() -> None:
    stopped_state = HeavyVehicleState(
        mass_kg=40000.0,
        speed_mps=0.0,
        grade_pct=-5.0,
        decel_mps2=4.5,
    )
    assert stopping_distance_m(stopped_state) == 0.0
