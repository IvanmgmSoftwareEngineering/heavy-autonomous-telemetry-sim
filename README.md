# 🚛⚡ Heavy Autonomous Telemetry Sim (`hd_sim`)

> **Deterministic safety & telemetry simulation engine for heavy articulated `C+E` combinations across European corridors**  
> 📐 Math · ⚙️ Longitudinal Physics · 💻 Systems Software · 📡 Comms & Telemetry · 🌍 Real-World `C+E` Domain Intuition

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](#)
[![Architecture](https://img.shields.io/badge/Design-Fail--Safe%20%7C%20Deterministic-0A7E8C)](#)
[![Domain](https://img.shields.io/badge/ODD-EU%20Corridors%20(C%2BE)-FF6B00)](#)
[![Audit](https://img.shields.io/badge/Logs-Append--Only%20JSONL-2E7D32)](#)

---

## 🎯 Why This Repo Exists (Recruiter Snapshot)

Autonomous freight fails where **lab assumptions meet 40-ton physics**. Most demos model light vehicles on flat roads with ideal links; heavy `C+E` autonomy lives or dies on:

* 📐 **Bounded decision logic & edge-case invariants** (strict thresholds, fail-safe evaluation, zero silent `NaN` propagation).
* ⚙️ **Coupled longitudinal mechanics** (mass, grade-dependent deceleration, stopping margins, actuator saturation).
* 💻 **Production-minded Python engineering** (frozen dataclasses, explicit contracts, deterministic replay, `pytest`).
* 📡 **Link-aware telemetry discipline** (latency bounds, root-cause reason codes, crash-safe JSONL auditing).
* 🌍 **Field-tested `C+E` corridor instincts** (alpine descents, tunnels, low-grip hazards, safe-parking reachability, EU 561/2006-style duty constraints).

---

## 🧠 Core Modules at a Glance

| Module | What It Solves | Engineering Signal |
| :--- | :--- | :--- |
| 🛰️ `src/hd_sim/odd_monitor.py` | Evaluates `NOMINAL` / `DEGRADED` / `EXIT_ODD` from friction, visibility, grade & comms latency | Precedence rules, fail-closed guards & auditable exit triggers |
| ⏱️ `src/hd_sim/tachograph_guard.py` | Treats duty windows & safe-parking reachability as hard dispatch constraints | Mission-critical MRC gating beyond UI warnings |
| 📉 `src/hd_sim/vehicle_model.py` | Computes stopping distance under grade-modified deceleration | Sign-consistent mechanics & floor/saturation awareness |
| 🧾 `src/hd_sim/telemetry_logger.py` | Appends deterministic, diff-friendly JSONL records for offline replay | Schema discipline, canonical ordering & crash-safe I/O |
| 📖 `docs/odd-eu-corridors.md` | Documents EU corridor ODD envelopes and cross-module coupling notes | Spec-to-code traceability |

---

## Run a profile

```bash
PYTHONPATH=src python scripts/run_profile.py profiles/alpine_descent.json -o runs/alpine_descent.jsonl
```

---
## Run tests

```bash
PYTHONPATH=src:. pytest -v
```

---

## Continuous Integration

GitHub Actions (`.github/workflows/ci.yml`) runs `pytest -v` on `ubuntu-latest` with Python 3.12 and `PYTHONPATH: src:.` on every `push` and `pull_request` targeting `main`.


---

## 🔬 First-Principles Highlights

### 1. 📐 Decision Boundaries & Fail-Safe Semantics
* Explicit state ordering so `EXIT_ODD` preempts `DEGRADED` and `NOMINAL` without ambiguous overlaps.
* Designed to prevent non-finite telemetry (`NaN` / `±inf`) from masquerading as healthy operation.

### 2. ⚙️ Heavy-Vehicle Longitudinal Physics
* Models grade effects on net deceleration so downhill corridors visibly penalize stopping margins before policy layers act.
* Built to surface actuator/floor limits rather than hiding them behind optimistic curves.

### 3. 📡 Telecom & Telemetry Realism
* Treats link latency (`comms_latency_ms`) as a first-class ODD variable alongside surface $\mu$ and sight distance.
* Preserves deterministic event streams (`JSONL`) for post-mortem reconstruction, regression diffs, and HIL/SIL triage.

### 4. 🛣️ European `C+E` Operational Realism
* Encodes practical realities from long-haul European freight:
  * Alpine grades & tunnel approaches coupled to braking margins.
  * Dynamic **Minimal Risk Condition (MRC)** handoffs toward reachable safe parking.
  * Duty-horizon guardrails aligned with commercial transport operations.

---


## 🚀 Target Roles & Relevance

* ​Autonomous Trucking / ADAS Systems Engineer (ODD monitoring, MRC policies, safety guards)

* ​Simulation, SIL/HIL & Telemetry Engineer (deterministic replay, fault injection, edge-case validation)


* ​Field / Validation Engineer (Heavy Vehicles) (translating real C+E corridor failure modes into testable specs)

## 📌 Roadmap (Next Engineering Iterations)

* [ ] Propagate structured reasons tuples across ODD, duty guard, and JSONL logs.

* [ ] Enforce finite-value & domain guards across all public entry points.

* [ ] Add hysteresis / dwell-time filtering for noisy comms & sensor spikes.

* [ ] Expand pytest coverage with parametrized boundary, grade-saturation, and replay round-trip tests.

---

## 🗂️ Repository Layout

```text
heavy-autonomous-telemetry-sim/
├── .github/
│   └── workflows/
│       └── ci.yml
├── .gitignore
├── profiles/
│   └── alpine_descent.json
├── runs/                        # Ignorado por Git (*.jsonl)
├── scripts/
│   └── run_profile.py
├── src/
│   └── hd_sim/
│       ├── __init__.py
│       ├── mission_runner.py
│       ├── odd_monitor.py
│       ├── profile_loader.py
│       ├── replay_summary.py
│       ├── tachograph_guard.py
│       └── vehicle_model.py
└── tests/
    ├── test_mission_runner.py
    ├── test_profile_and_replay.py
    ├── test_run_profile_smoke.py
    └── test_tachograph_guard.py


```



---
## 📚 Appendix — Acronyms & Key Terms

| Term / Acronym | Expanded Meaning | Context in This Repo |
| :--- | :--- | :--- |
| **`ADAS`** | Advanced Driver Assistance Systems | Target engineering domain for heavy-vehicle safety & perception-to-control stacks |
| **`C+E`** | European Heavy Articulated Vehicle Category (`C` truck + `E` trailer/semitrailer) | Defines the ~40-ton tractor-semitrailer operational envelope modeled by `hd_sim` |
| **`EU`** | European Union | Regulatory and road-corridor reference frame for the simulator |
| **`EU 561/2006`** | Regulation (EC) No 561/2006 (Driving Times, Breaks & Rest Periods) | Basis for treating duty windows and parking reachability as hard constraints in `tachograph_guard.py` |
| **`hd_sim`** | Heavy-Duty Simulator | Python package name (`src/hd_sim/`) housing the simulation modules |
| **`HIL`** | Hardware-in-the-Loop | Validation setup coupling simulation logs/models with real ECU or sensor hardware |
| **`JSONL`** | JavaScript Object Notation Lines (Newline-Delimited JSON) | Append-only, line-by-line format used by `telemetry_logger.py` for deterministic offline replay |
| **`MRC`** | Minimal Risk Condition | Safe degraded/stopped state (e.g., reaching a safe parking area) triggered on `EXIT_ODD` or exhausted duty limits |
| **`NaN`** | Not a Number | Non-finite IEEE 754 floating-point value that must be caught explicitly so it never passes as `NOMINAL` or `ALLOW` |
| **`ODD`** | Operational Design Domain | Operating conditions (friction, visibility, grade, comms latency) under which the system is designed to function safely |
| **`SIL`** | Software-in-the-Loop | Automated simulation environment for validating control and safety logic before hardware or road tests |
| **`UI`** | User Interface | Highlights that regulatory/safety limits are enforced as hard dispatch guards, not just visual alerts |


