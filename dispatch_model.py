from dataclasses import dataclass
from typing import Dict, Any
from pathlib import Path

import pulp
import pandas as pd


@dataclass
class ScenarioInputs:
    scenario: str
    demand_mwh: float
    emissions_cap: float
    lowcarbon_capacity: float
    start_cost: float = 500.0
    thermal_capacity: float = 150.0
    fuel_cost: float = 40.0


def load_scenarios_from_excel(path: str) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name="Scenarios")
    required = ["Scenario", "Demand_MWh", "Emissions_Cap", "LowCarbon_Capacity"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in Excel: {missing}")
    return df


def row_to_inputs(row: pd.Series) -> ScenarioInputs:
    def get_optional(col: str, default: float) -> float:
        if col in row and pd.notna(row[col]):
            return float(row[col])
        return float(default)

    return ScenarioInputs(
        scenario=str(row["Scenario"]),
        demand_mwh=float(row["Demand_MWh"]),
        emissions_cap=float(row["Emissions_Cap"]),
        lowcarbon_capacity=float(row["LowCarbon_Capacity"]),
        start_cost=get_optional("StartCost", 500.0),
        thermal_capacity=get_optional("ThermalCapacity", 150.0),
        fuel_cost=get_optional("FuelCost", 40.0),
    )


def solve_dispatch(inputs: ScenarioInputs) -> Dict[str, Any]:
    # Fixed (v1) parameters
    LOWCARBON_COST = 85.0
    THERMAL_EMISS = 0.7
    LOWCARBON_EMISS = 0.05

    # Model
    m = pulp.LpProblem(f"Dispatch_{inputs.scenario}", pulp.LpMinimize)

    # Decision variables
    p_th = pulp.LpVariable("P_thermal", lowBound=0)
    p_lc = pulp.LpVariable("P_lowcarbon", lowBound=0)
    commit = pulp.LpVariable("Commit", lowBound=0, upBound=1, cat="Binary")

    # Objective
    m += (
        inputs.fuel_cost * p_th
        + LOWCARBON_COST * p_lc
        + inputs.start_cost * commit
    ), "Total_Cost"

    # Constraints
    m += (p_th + p_lc == inputs.demand_mwh), "Meet_Demand"
    m += (p_lc <= inputs.lowcarbon_capacity), "LowCarbon_Capacity"
    m += (p_th <= inputs.thermal_capacity * commit), "Thermal_Capacity_If_Committed"
    m += (
        THERMAL_EMISS * p_th + LOWCARBON_EMISS * p_lc <= inputs.emissions_cap
    ), "Emissions_Cap"

    # Solve
    _ = m.solve(pulp.PULP_CBC_CMD(msg=False))
    status_str = pulp.LpStatus.get(m.status, "Unknown")

    # Base result payload (includes inputs for traceability)
    result: Dict[str, Any] = {
        "Scenario": inputs.scenario,
        "Status": status_str,
        "Demand_MWh": inputs.demand_mwh,
        "Emissions_Cap": inputs.emissions_cap,
        "LowCarbon_Capacity": inputs.lowcarbon_capacity,
        "StartCost": inputs.start_cost,
        "ThermalCapacity": inputs.thermal_capacity,
        "FuelCost": inputs.fuel_cost,
    }

    # Infeasible or not optimal: return blanks for decision outputs
    if status_str != "Optimal":
        result.update({
            "P_thermal": None,
            "P_lowcarbon": None,
            "Commit": None,
            "Total_Cost": None,
            "Total_Emissions": None,
            "Emissions_Utilization": None,
            "Thermal_Var_Cost": None,
            "LowCarbon_Var_Cost": None,
            "Start_Cost_Paid": None,
        })
        return result

    # Optimal solution values
    p_th_val = float(p_th.value())
    p_lc_val = float(p_lc.value())
    commit_val = int(round(float(commit.value())))

    total_cost = float(pulp.value(m.objective))
    total_emiss = THERMAL_EMISS * p_th_val + LOWCARBON_EMISS * p_lc_val
    emiss_util = (total_emiss / inputs.emissions_cap) if inputs.emissions_cap > 0 else None

    thermal_var_cost = inputs.fuel_cost * p_th_val
    lowcarbon_var_cost = LOWCARBON_COST * p_lc_val
    start_cost_paid = inputs.start_cost * commit_val

    result.update({
        "P_thermal": p_th_val,
        "P_lowcarbon": p_lc_val,
        "Commit": commit_val,
        "Total_Cost": total_cost,
        "Total_Emissions": total_emiss,
        "Emissions_Utilization": emiss_util,
        "Thermal_Var_Cost": thermal_var_cost,
        "LowCarbon_Var_Cost": lowcarbon_var_cost,
        "Start_Cost_Paid": start_cost_paid,
    })
    return result


if __name__ == "__main__":
    # Quick test: solve the first scenario in the Excel file (robust path)
    excel_path = Path(__file__).with_name("utility_dispatch_scenarios.xlsx")
    df = load_scenarios_from_excel(str(excel_path))

    first = row_to_inputs(df.iloc[0])
    out = solve_dispatch(first)

    print("=== Single-scenario test ===")
    for k, v in out.items():
        print(f"{k}: {v}")
git rev-parse --is-inside-work-tree
