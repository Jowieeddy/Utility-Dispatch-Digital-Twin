# Scenario Design and Interpretation

## Purpose of Scenario Analysis

Scenarios test how dispatch decisions change under different planning conditions:

- Demand stress
- Emissions policy tightening or relaxation
- Low-carbon capacity expansion

Each row in the Excel input file represents a standalone planning case.

---

## Default Scenarios

### Base Case

- Moderate demand
- Binding emissions cap
- Mixed dispatch expected

Demonstrates baseline system behavior and thermal commitment.

---

### High Demand Stress

- Increased demand
- Same emissions cap

Tests feasibility under demand pressure.  
Identifies whether emissions policy restricts reliability.

---

### Relaxed Emissions Cap

- Higher allowable emissions

Tests sensitivity to policy relaxation.  
Expected result: shift toward lower-cost thermal generation.

---

### Renewable Capacity Expansion

- Increased low-carbon capacity

Tests whether capacity or emissions policy is the primary constraint.

If dispatch does not change, the emissions cap is the binding driver.

---

### Tightened Emissions Cap

- Lower allowable emissions

Tests feasibility under stricter climate policy.  
Identifies need for additional low-carbon capacity or demand reduction.

---

## Infeasibility Diagnosis

When a scenario is infeasible, the system evaluates:

1. Total capacity vs demand
2. Minimum achievable emissions vs cap

This provides immediate planning insight rather than a generic solver error.

---

## Planning Insights Enabled

- Identifies policy-constrained dispatch
- Highlights capacity bottlenecks
- Quantifies cost–emissions tradeoffs
- Evaluates feasibility of climate targets

Scenario analysis transforms the model from a static calculator into a structured planning decision-support system.

