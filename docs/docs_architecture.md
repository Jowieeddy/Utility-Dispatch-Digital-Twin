# Architecture

## Overview

The Utility Dispatch Digital Twin follows a structured four-layer architecture designed for planning decision support.

---

## Layer 1 — Excel Scenario Inputs

**File:** `utility_dispatch_scenarios.xlsx`  
**Sheet:** `Scenarios`

This layer defines planning scenarios including:

- Demand (MWh)
- Emissions cap (tons)
- Low-carbon capacity (MWh)
- Optional cost and capacity overrides

Scenarios are user-editable and drive all system behavior.

---

## Layer 2 — MILP Dispatch Engine

**File:** `dispatch_model.py`

This layer solves a Mixed-Integer Linear Program (MILP) for a single scenario.

Decision variables:
- Thermal dispatch (continuous)
- Low-carbon dispatch (continuous)
- Thermal commitment (binary)

Outputs:
- Optimal dispatch mix
- Commitment decision
- Total cost and cost breakdown
- Emissions and cap utilization
- Feasibility status

---

## Layer 3 — Scenario Engine

**File:** `run_scenarios.py`

This layer:
- Reads all scenarios from Excel
- Solves each scenario independently
- Computes generation shares
- Detects infeasibility causes
- Identifies binding constraints

---

## Layer 4 — Decision-Support Output

The system produces two output channels:

### Console Output
- Executive summaries per scenario
- Scenario comparison table

### Excel Output (timestamped per run)
- `Results` sheet (decision-support table)
- `Inputs_Copy` sheet (traceability)
- `Key_Insights` sheet (executive summary bullets)

---

## Design Philosophy

- Focused on planning, not forecasting
- Single-node simplified grid model
- Explicit emissions constraint
- Clear separation between inputs, optimization, and decision-support layers

This structure keeps the system transparent, extensible, and portfolio-ready.

