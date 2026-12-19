import json
from pathlib import Path

from hd_sim.mission_runner import MissionSafetyRunner, TickInput
from hd_sim.odd_monitor import CorridorConditions
from hd_sim.tachograph_guard import DutyWindowState
from hd_sim.vehicle_model import MIN_EFFECTIVE_DECEL_MPS2, HeavyVehicleState


def test_steep_descent_triggers_decel_saturation_and_logs_effective_decel(tmp_path: Path) -> None:
    log_path = tmp_path / "descent.jsonl"
    runner = MissionSafetyRunner(exit_dwell_ticks=1, recovery_dwell_ticks=2)

    # Con decel_mps2=3.6 y grade_pct=-15.0:
    # 3.6 + 9.80665 * (-0.15) ≈ 2.129 m/s^2; si usamos decel_mps2=1.2, queda por debajo de 0.5 m/s^2.
    tick = TickInput(
        timestamp_s=12.0,
        vehicle_id="MAN-TG3-CE-01",
        vehicle=HeavyVehicleState(
            mass_kg=40000.0,
            speed_mps=20.0,
            grade_pct=-15.0,
            decel_mps2=1.2,
        ),
        corridor=CorridorConditions(
            friction_coeff=0.65,
            visibility_m=250.0,
            grade_pct=-15.0,
            comms_latency_ms=80.0,
        ),
        duty=DutyWindowState(
            remaining_driving_min=180.0,
            minutes_to_next_safe_parking=25.0,
            required_segment_min=90.0,
        ),
        extra={"profile": "alpine_descent"},
    )

    outcome = runner.step(tick, log_path=log_path)

    assert "decel_saturation" in outcome.reasons
    assert outcome.effective_decel_mps2 == MIN_EFFECTIVE_DECEL_MPS2

    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    extra = record["extra"]

    assert extra["decel_saturation"] is True
    assert "decel_saturation" in extra["reasons"]
    assert extra["effective_decel_mps2"] == MIN_EFFECTIVE_DECEL_MPS2
