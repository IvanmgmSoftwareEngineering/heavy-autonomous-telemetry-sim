from hd_sim.tachograph_guard import DispatchDecision, DutyWindowState, evaluate_duty_guard


def test_allow_when_margin_is_sufficient() -> None:
    state = DutyWindowState(
        remaining_driving_min=240.0,
        minutes_to_next_safe_parking=20.0,
        required_segment_min=90.0,
    )
    assert evaluate_duty_guard(state) == DispatchDecision.ALLOW


def test_warn_when_segment_plus_buffer_exceeds_remaining() -> None:
    state = DutyWindowState(
        remaining_driving_min=95.0,
        minutes_to_next_safe_parking=15.0,
        required_segment_min=90.0,
    )
    assert evaluate_duty_guard(state) == DispatchDecision.WARN_LOW_MARGIN


def test_mrc_required_when_safe_parking_is_unreachable() -> None:
    # Unreachable parking or zero remaining drive time must force an MRC transition.
    state = DutyWindowState(
        remaining_driving_min=10.0,
        minutes_to_next_safe_parking=18.0,
        required_segment_min=45.0,
    )
    assert evaluate_duty_guard(state) == DispatchDecision.MRC_REQUIRED
