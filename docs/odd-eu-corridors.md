# EU Corridor ODD Reference (C+E)

Operational Design Domain (ODD) boundaries for heavy articulated combinations (`C+E`) evaluated by `src/hd_sim/odd_monitor.py`.

## Operating States

- **NOMINAL:** Dry or damp surface (`friction_coeff` at or above `0.55`), clear sight distance (`visibility_m` at or above `150.0`), moderate grade (`abs(grade_pct)` at or below `6.0`), and low telemetry latency (`comms_latency_ms` at or below `200.0`).
- **DEGRADED:** Reduced grip (`0.30` to `0.55`), restricted visibility (`60.0` to `150.0`), sustained climb or descent (`abs(grade_pct)` above `6.0`), or elevated link delay (`200.0` to `500.0`). Speed caps and wider following margins apply.
- **EXIT_ODD:** Low-friction hazards such as ice or aquaplaning (`friction_coeff` below `0.30`), dense fog or whiteout (`visibility_m` below `60.0`), or link loss (`comms_latency_ms` above `500.0`). Triggers a Minimal Risk Condition (MRC) handoff toward a safe parking area.

## Corridor Notes

- Treat alpine descents and long tunnel approaches as coupled with `vehicle_model.py` stopping margins before actuator limits saturate.
- Cross-check environmental exits against `tachograph_guard.py` so rest-window constraints remain auditable in telemetry logs.
