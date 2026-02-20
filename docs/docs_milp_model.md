# MILP Model — Dispatch + Commitment

## Purpose

The model determines the least-cost generation mix while satisfying demand, capacity limits, and an emissions cap.

It explicitly models the binary planning decision:

> Should the thermal unit run at all?

---

## Decision Variables

- **P_thermal ≥ 0**  
  Thermal generation dispatched (MWh)

- **P_lowcarbon ≥ 0**  
  Low-carbon generation dispatched (MWh)

- **Commit ∈ {0,1}**  
  Binary variable indicating whether the thermal unit is committed (1 = on, 0 = off)

---

## Objective Function (Minimize Total Cost)

Minimize:

Thermal variable cost  
+ Low-carbon variable cost  
+ Thermal start cost

Mathematically:

FuelCost × P_thermal  
+ LowCarbonCost × P_lowcarbon  
+ StartCost × Commit

The start cost ensures the commitment decision meaningfully affects the optimization.

---

## Constraints

### 1) Demand Balance

P_thermal + P_lowcarbon = Demand

All demand must be served.

---

### 2) Capacity Constraints

Low-carbon capacity limit:

P_lowcarbon ≤ LowCarbon_Capacity

Thermal capacity with commitment logic:

P_thermal ≤ ThermalCapacity × Commit

If Commit = 0 → thermal dispatch must be zero.
If Commit = 1 → thermal can dispatch up to its capacity.

---

### 3) Emissions Cap

(thermal_emissions × P_thermal)  
+ (lowcarbon_emissions × P_lowcarbon)  
≤ Emissions_Cap

This constraint enforces environmental policy limits and directly shapes dispatch outcomes.

---

## Model Outputs

For each scenario, the model returns:

- Thermal dispatch (MWh)
- Low-carbon dispatch (MWh)
- Commitment decision (0 or 1)
- Total cost
- Cost breakdown
- Total emissions
- Emissions cap utilization
- Feasibility status

---

## Planning Interpretation

- If emissions cap is binding → policy is the limiting driver.
- If low-carbon capacity is binding → capacity expansion may reduce emissions.
- If infeasible → system configuration cannot meet demand under constraints.

This transforms a simple dispatch calculation into a structured planning decision-support tool.

