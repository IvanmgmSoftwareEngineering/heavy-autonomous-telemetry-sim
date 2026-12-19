from __future__ import annotations

from dataclasses import dataclass
import math
from pathlib import Path
from typing import Any

from hd_sim.odd_monitor import CorridorConditions, OddStatus, evaluate_odd
from hd_sim.tachograph_guard import (
    DispatchDecision,
    DutyWindowState,
    evaluate_duty_guard,
)
from hd_sim.telemetry_logger import TelemetryEvent, append_telemetry_jsonl
from hd_sim.vehicle_model import (
    GRAVITY_MPS2,
    MIN_EFFECTIVE_DECEL_MPS2,
    HeavyVehicleState,
    effective_decel_mps2,
    stopping_distance_m,
)


@dataclass(frozen=True)
class TickInput:
    timestamp_s: float
    vehicle_id: str
    vehicle: HeavyVehicleState
    corridor: CorridorConditions
    duty: DutyWindowState
    extra: dict[str, Any]


@dataclass(frozen=True)
class TickOutcome:
    odd_status: OddStatus
    dispatch_decision: DispatchDecision
    stopping_distance_m: float
    effective_decel_mps2: float
    mrc_active: bool
    reasons: tuple[str, ...]


class MissionSafetyRunner:
    """Temporal wrapper adding hysteresis and fail-closed coupling across hd_sim modules."""

    def __init__(
        self,
        *,
        exit_dwell_ticks: int = 2,
        recovery_dwell_ticks: int = 5,
    ) -> None:
        if exit_dwell_ticks < 1 or recovery_dwell_ticks < 1:
            raise ValueError("Dwell tick counts must be >= 1.")
        self.exit_dwell_ticks = exit_dwell_ticks
        self.recovery_dwell_ticks = recovery_dwell_ticks
        self._exit_streak = 0
        self._nominal_streak = 0
        self._latched_exit = False

    @staticmethod
    def _is_downhill_decel_saturated(vehicle: HeavyVehicleState) -> bool:
        """Detect when a descent forces net braking deceleration onto the floor."""
        if vehicle.grade_pct >= 0.0:
            return False
        raw_net_decel = vehicle.decel_mps2 + GRAVITY_MPS2 * (vehicle.grade_pct / 100.0)
        return raw_net_decel <= MIN_EFFECTIVE_DECEL_MPS2

    def _collect_reasons(
        self,
        tick: TickInput,
        raw_odd: OddStatus,
        duty: DispatchDecision,
        *,
        decel_saturated: bool = False,
    ) -> tuple[str, ...]:
        reasons: list[str] = []
        c = tick.corridor
        vals = (
            c.friction_coeff,
            c.visibility_m,
            c.grade_pct,
            c.comms_latency_ms,
            tick.vehicle.speed_mps,
            tick.vehicle.mass_kg,
            tick.vehicle.decel_mps2,
            tick.duty.remaining_driving_min,
            tick.duty.minutes_to_next_safe_parking,
            tick.duty.required_segment_min,
        )
        if not all(math.isfinite(v) for v in vals):
            reasons.append("non_finite_telemetry")
        if c.friction_coeff < 0.30:
            reasons.append("low_friction")
        elif c.friction_coeff < 0.55:
            reasons.append("reduced_friction")
        if c.visibility_m < 60.0:
            reasons.append("low_visibility")
        elif c.visibility_m < 150.0:
            reasons.append("reduced_visibility")
        if abs(c.grade_pct) > 6.0:
            reasons.append("steep_grade")
        if decel_saturated:
            reasons.append("decel_saturation")
        if c.comms_latency_ms > 500.0:
            reasons.append("high_comms_latency")
        elif c.comms_latency_ms > 200.0:
            reasons.append("elevated_comms_latency")
        if duty == DispatchDecision.MRC_REQUIRED:
            reasons.append("duty_or_parking_mrc")
        elif duty == DispatchDecision.WARN_LOW_MARGIN:
            reasons.append("low_duty_margin")
        if raw_odd == OddStatus.EXIT_ODD and "non_finite_telemetry" not in reasons and not reasons:
            reasons.append("odd_exit")
        return tuple(dict.fromkeys(reasons))

    def step(self, tick: TickInput, log_path: Path | None = None) -> TickOutcome:
        base_reasons = self._collect_reasons(tick, OddStatus.NOMINAL, DispatchDecision.ALLOW)
        non_finite = "non_finite_telemetry" in base_reasons

        if non_finite:
            raw_odd = OddStatus.EXIT_ODD
            duty_decision = DispatchDecision.MRC_REQUIRED
            eff_decel = 0.0
            stop_dist = float("inf")
            decel_saturated = False
        else:
            raw_odd = evaluate_odd(tick.corridor)
            duty_decision = evaluate_duty_guard(tick.duty)
            eff_decel = effective_decel_mps2(tick.vehicle)
            stop_dist = stopping_distance_m(tick.vehicle)
            decel_saturated = self._is_downhill_decel_saturated(tick.vehicle)

        reasons = self._collect_reasons(
            tick,
            raw_odd,
            duty_decision,
            decel_saturated=decel_saturated,
        )

        # Hysteresis: immediate latch on non-finite input; dwell counter for transient EXIT_ODD.
        if non_finite:
            self._latched_exit = True
            self._exit_streak = self.exit_dwell_ticks
            self._nominal_streak = 0
        elif raw_odd == OddStatus.EXIT_ODD:
            self._exit_streak += 1
            self._nominal_streak = 0
            if self._exit_streak >= self.exit_dwell_ticks:
                self._latched_exit = True
        elif raw_odd == OddStatus.NOMINAL and duty_decision != DispatchDecision.MRC_REQUIRED:
            self._nominal_streak += 1
            self._exit_streak = 0
            if self._nominal_streak >= self.recovery_dwell_ticks:
                self._latched_exit = False
        else:
            self._exit_streak = 0
            self._nominal_streak = 0

        effective_odd = OddStatus.EXIT_ODD if self._latched_exit else raw_odd
        mrc_active = (
            effective_odd == OddStatus.EXIT_ODD
            or duty_decision == DispatchDecision.MRC_REQUIRED
        )

        outcome = TickOutcome(
            odd_status=effective_odd,
            dispatch_decision=duty_decision,
            stopping_distance_m=stop_dist,
            effective_decel_mps2=eff_decel,
            mrc_active=mrc_active,
            reasons=reasons,
        )

        if log_path is not None:
            extra_payload = dict(tick.extra)
            extra_payload["reasons"] = list(reasons)
            extra_payload["mrc_active"] = mrc_active
            extra_payload["effective_decel_mps2"] = (
                None if not math.isfinite(eff_decel) else eff_decel
            )
            extra_payload["decel_saturation"] = decel_saturated
            event = TelemetryEvent(
                timestamp_s=tick.timestamp_s,
                vehicle_id=tick.vehicle_id,
                odd_status=effective_odd.value,
                dispatch_decision=duty_decision.value,
                stopping_distance_m=stop_dist,
                extra=extra_payload,
            )
            append_telemetry_jsonl(log_path, event)

        return outcome
