# Utility Dispatch Digital Twin — Constraint-Based Planning Framework (MILP)

## Overview

This repository implements a constraint-based digital twin for planning decision support under policy, capacity, and cost constraints.

While demonstrated using a utility dispatch case, the underlying architecture is broadly applicable to:

- Infrastructure capacity planning  
- Industrial production scheduling  
- Policy-constrained capital allocation  
- Portfolio optimization under regulatory limits  
- Energy transition scenario analysis  

The core design pattern is:

**Excel inputs → MILP decision engine → Scenario runner → Decision-support outputs**

This structure cleanly separates:
- Planning assumptions  
- Optimization logic  
- Scenario evaluation  
- Executive interpretation  

---

## Utility Dispatch Case Study

The framework is demonstrated through a utility generation planning problem.

The system determines a least-cost generation mix while enforcing an **emissions cap constraint**, using a **Mixed-Integer Linear Program (MILP)** with a binary thermal commitment decision:

> Should the thermal unit run at all?

This explicit binary logic models real-world planning tradeoffs where activating a resource incurs a fixed cost and influences feasibility.

---

## What It Demonstrates

Across sectors, decision-makers must balance:

- Cost minimization  
- Regulatory or policy constraints  
- Capacity limits  
- Demand growth pressures  

This digital twin reveals:

- When policy becomes the binding constraint  
- When capacity expansion is required  
- When demand growth breaks feasibility  
- How relaxing constraints shifts optimal allocation  
- When binary commitment decisions are structurally necessary  

The utility example serves as a concrete illustration of a generalizable constraint-based planning framework.

---

## Model Scope and Simplifications

This implementation represents a simplified single-node dispatch problem and does not include:

- Multi-period unit commitment  
- Transmission constraints  
- Startup ramping dynamics  
- Stochastic uncertainty  

The focus is structured planning sensitivity analysis, not operational simulation.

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

## Portfolio Value

This repository demonstrates:

- Mixed-Integer Linear Programming (MILP) implementation  
- Binary commitment modeling with start-cost logic  
- Constraint binding identification  
- Feasibility diagnostics  
- Scenario-based tradeoff analysis  
- Structured digital twin architecture for planning  

