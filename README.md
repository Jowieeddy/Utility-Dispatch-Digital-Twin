## Generalizable Planning Framework

While demonstrated using a utility dispatch case, the underlying architecture is broadly applicable to:

- Infrastructure capacity planning
- Industrial production scheduling
- Policy-constrained capital allocation
- Portfolio optimization under regulatory limits
- Energy transition scenario analysis

The core design pattern is:

Excel inputs → MILP decision engine → Scenario runner → Decision-support outputs

This structure separates:
- Planning assumptions
- Optimization logic
- Scenario evaluation
- Executive interpretation
  
# Utility Dispatch Digital Twin — Planning Decision Support System (MILP)

This repository implements a constraint-based utility dispatch digital twin for planning decision support under carbon policy constraints.  
It recommends a least-cost generation mix while enforcing an **emissions cap**, and it runs **scenario analysis** from an Excel input file.

The decision engine is a **Mixed-Integer Linear Program (MILP)** using **Python + PuLP** with a binary thermal commitment decision:

> “Should the thermal unit run at all?”

---

## What It Answers

Utilities operate under competing pressures:
- Reliability requirements
- Carbon policy constraints
- Capacity limitations
- Cost containment

This digital twin demonstrates how emissions caps reshape dispatch economics and can create infeasibility under demand growth or aggressive climate targets.

The system shows when:
- Policy is the binding constraint
- Capacity expansion is required
- Demand growth breaks feasibility
- Thermal commitment is structurally necessary


## Model Scope and Simplifications

This model represents a simplified single-node dispatch problem and does not include:
- Multi-period unit commitment
- Transmission constraints
- Startup ramping dynamics
- Stochastic uncertainty

The focus is planning sensitivity analysis, not operational simulation.

---

## System Architecture (4 Layers)

1. **Excel Scenario Inputs** (`utility_dispatch_scenarios.xlsx`)
2. **MILP Dispatch Engine** (`dispatch_model.py`)
3. **Scenario Runner** (`run_scenarios.py`)
4. **Decision-Support Outputs** (console summary + timestamped Excel results)

---

## Inputs (Excel)

Edit `utility_dispatch_scenarios.xlsx` → sheet: `Scenarios`

### Required Columns
- `Scenario`
- `Demand_MWh`
- `Emissions_Cap`
- `LowCarbon_Capacity`

### Optional Overrides
- `StartCost`
- `ThermalCapacity`
- `FuelCost`

---

## How to Run

### 1) Install Dependencies

```bash
python3 -m pip install pulp pandas openpyxl
```

### 2) Run All Scenarios

```bash
python3 run_scenarios.py
```

### Outputs

- Console: executive scenario summaries + comparison table
- Excel: `dispatch_results_YYYYMMDD_HHMMSS.xlsx` (new file created each run)

---

## Default Scenarios Included

- Base case
- High demand stress (infeasibility check)
- Relaxed emissions cap (policy sensitivity)
- Renewable capacity expansion (capacity sensitivity)
- Tightened emissions cap (infeasibility check)

---

## Portfolio Value

This repository demonstrates:

- Constraint-based planning using MILP optimization
- Binary commitment modeling (thermal on/off decision)
- Excel-driven scenario analysis
- Feasibility diagnostics and constraint-binding identification
- Cost–emissions tradeoff visibility for planning decisions

