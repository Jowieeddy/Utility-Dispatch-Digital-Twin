from pathlib import Path
from datetime import datetime
import pandas as pd

from dispatch_model import load_scenarios_from_excel, row_to_inputs, solve_dispatch


THERMAL_EMISS = 0.7
LOWCARBON_EMISS = 0.05
EPS = 1e-6


def infeasibility_diagnosis(demand, ecap, lc_cap, th_cap):
    # 1) Pure capacity feasibility
    if demand > (lc_cap + th_cap) + EPS:
        return "Infeasible: total capacity < demand"

    # 2) Emissions feasibility (min possible emissions to meet demand)
    # Use as much low-carbon as possible (lowest emissions), then thermal
    lc_used = min(lc_cap, demand)
    th_needed = max(0.0, demand - lc_used)
    min_emiss = LOWCARBON_EMISS * lc_used + THERMAL_EMISS * th_needed

    if min_emiss > ecap + 1e-6:
        return "Infeasible: emissions cap too tight for demand/capacities"

    # If it passes both checks, solver infeasibility would be unexpected
    return "Infeasible: check inputs (unexpected)"


def binding_flags(row):
    # For optimal solutions, infer binding constraints via slack ~ 0
    # Slack definitions:
    # - Emissions slack: cap - actual
    # - Low-carbon slack: cap - dispatch
    # - Thermal slack (if committed): cap - dispatch; if not committed, slack is N/A
    if row["Status"] != "Optimal":
        return {
            "Emissions_Slack": None,
            "LowCarbon_Slack": None,
            "Thermal_Slack": None,
            "Binding_Emissions": None,
            "Binding_LowCarbonCap": None,
            "Binding_ThermalCap": None,
        }

    emissions_slack = row["Emissions_Cap"] - row["Total_Emissions"]
    lc_slack = row["LowCarbon_Capacity"] - row["P_lowcarbon"]

    if row["Commit"] == 1:
        th_slack = row["ThermalCapacity"] - row["P_thermal"]
        binding_th = abs(th_slack) <= 1e-5
    else:
        th_slack = None
        binding_th = False

    return {
        "Emissions_Slack": emissions_slack,
        "LowCarbon_Slack": lc_slack,
        "Thermal_Slack": th_slack,
        "Binding_Emissions": abs(emissions_slack) <= 1e-5,
        "Binding_LowCarbonCap": abs(lc_slack) <= 1e-5,
        "Binding_ThermalCap": binding_th,
    }


def console_summary(df):
    print("\n=== Executive scenario summary ===")
    for _, r in df.iterrows():
        name = r["Scenario"]
        status = r["Status"]

        if status != "Optimal":
            print(f"- {name}: {status} | {r['Infeasibility_Reason']}")
            continue

        # Identify main “driver” (binding constraint)
        drivers = []
        if r["Binding_Emissions"]:
            drivers.append("Emissions cap binding")
        if r["Binding_LowCarbonCap"]:
            drivers.append("Low-carbon capacity binding")
        if r["Binding_ThermalCap"]:
            drivers.append("Thermal capacity binding")

        driver_text = "; ".join(drivers) if drivers else "No binding inequality constraints"

        print(
            f"- {name}: Optimal | Commit={int(r['Commit'])} | "
            f"Thermal={r['P_thermal']:.2f} | LowCarbon={r['P_lowcarbon']:.2f} | "
            f"Cost=${r['Total_Cost']:.2f} | Emissions={r['Total_Emissions']:.2f} "
            f"({100*r['Emissions_Utilization']:.1f}% of cap) | {driver_text}"
        )


def main():
    scenario_path = Path(__file__).with_name("utility_dispatch_scenarios.xlsx")
    df_in = load_scenarios_from_excel(str(scenario_path))

    results = []
    for _, row in df_in.iterrows():
        inputs = row_to_inputs(row)
        out = solve_dispatch(inputs)
        results.append(out)

    df = pd.DataFrame(results)

    # Decision-support shares (only for Optimal)
    df["Thermal_Share"] = df.apply(
        lambda r: (r["P_thermal"] / r["Demand_MWh"]) if r["Status"] == "Optimal" else None,
        axis=1,
    )
    df["LowCarbon_Share"] = df.apply(
        lambda r: (r["P_lowcarbon"] / r["Demand_MWh"]) if r["Status"] == "Optimal" else None,
        axis=1,
    )

    # Infeasibility diagnostics
    df["Infeasibility_Reason"] = df.apply(
        lambda r: (
            None if r["Status"] == "Optimal"
            else infeasibility_diagnosis(
                r["Demand_MWh"], r["Emissions_Cap"], r["LowCarbon_Capacity"], r["ThermalCapacity"]
            )
        ),
        axis=1,
    )

    # Slack + binding flags
    flags = df.apply(binding_flags, axis=1, result_type="expand")
    df = pd.concat([df, flags], axis=1)

    # Print comparison table
    print("\n=== Scenario comparison (decision-support table) ===")
    col_order = [
        "Scenario", "Status",
        "Demand_MWh", "Emissions_Cap", "LowCarbon_Capacity", "ThermalCapacity",
        "Commit", "P_thermal", "P_lowcarbon",
        "Thermal_Share", "LowCarbon_Share",
        "Total_Emissions", "Emissions_Utilization",
        "Emissions_Slack", "LowCarbon_Slack", "Thermal_Slack",
        "Binding_Emissions", "Binding_LowCarbonCap", "Binding_ThermalCap",
        "Total_Cost",
        "Thermal_Var_Cost", "LowCarbon_Var_Cost", "Start_Cost_Paid",
        "Infeasibility_Reason",
    ]
    show = df[[c for c in col_order if c in df.columns]]

    with pd.option_context("display.max_columns", None, "display.width", 160):
        print(show)

    # Executive summaries
    console_summary(df)

    # Export to timestamped Excel results file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = Path(__file__).with_name(f"dispatch_results_{timestamp}.xlsx")
    from openpyxl.styles import PatternFill, Font, Alignment
    from openpyxl.utils import get_column_letter

    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        show.to_excel(writer, sheet_name="Results", index=False)
        df_in.to_excel(writer, sheet_name="Inputs_Copy", index=False)
        wb = writer.book
    ws = wb["Results"]

    # Freeze header
    ws.freeze_panes = "A2"

    # Header style
    header_fill = PatternFill("solid", fgColor="1F4E79")  # dark blue
    header_font = Font(color="FFFFFF", bold=True)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    # Row highlights
    infeasible_fill = PatternFill("solid", fgColor="F8D7DA")  # light red
    binding_fill = PatternFill("solid", fgColor="FFF3CD")     # light yellow
    commit_on_fill = PatternFill("solid", fgColor="D1E7DD")   # light green
    commit_off_fill = PatternFill("solid", fgColor="E2E3E5")  # light gray

    # Find column indices by header name
    headers = [c.value for c in ws[1]]
    def col_idx(name):
        return headers.index(name) + 1 if name in headers else None

    status_c = col_idx("Status")
    bind_c = col_idx("Binding_Emissions")
    commit_c = col_idx("Commit")

    money_cols = {"Total_Cost", "Thermal_Var_Cost", "LowCarbon_Var_Cost", "Start_Cost_Paid"}
    pct_cols = {"Thermal_Share", "LowCarbon_Share", "Emissions_Utilization"}
    num_cols_2dp = {"P_thermal", "P_lowcarbon", "Total_Emissions", "Emissions_Slack", "LowCarbon_Slack", "Thermal_Slack"}

    money_fmt = '"$"#,##0.00'
    pct_fmt = '0.0%'
    num_fmt = '0.00'

    # Apply formats + conditional row styling
    for r in range(2, ws.max_row + 1):
        status = ws.cell(row=r, column=status_c).value if status_c else None

        # Infeasible row highlight
        if status and status != "Optimal":
            for c in range(1, ws.max_column + 1):
                ws.cell(row=r, column=c).fill = infeasible_fill

        # Binding emissions highlight (only if optimal)
        if bind_c and status == "Optimal":
            is_binding = ws.cell(row=r, column=bind_c).value
            if is_binding is True:
                for c in range(1, ws.max_column + 1):
                    # don't override infeasible red
                    if ws.cell(row=r, column=c).fill != infeasible_fill:
                        ws.cell(row=r, column=c).fill = binding_fill

        # Commit highlight
        if commit_c and status == "Optimal":
            cv = ws.cell(row=r, column=commit_c).value
            if cv == 1:
                ws.cell(row=r, column=commit_c).fill = commit_on_fill
            elif cv == 0:
                ws.cell(row=r, column=commit_c).fill = commit_off_fill

        # Number formats by column name
        for c in range(1, ws.max_column + 1):
            h = headers[c - 1]
            cell = ws.cell(row=r, column=c)
            if cell.value is None:
                continue
            if h in money_cols:
                cell.number_format = money_fmt
            elif h in pct_cols:
                cell.number_format = pct_fmt
            elif h in num_cols_2dp:
                cell.number_format = num_fmt

    # Auto column widths
    for c in range(1, ws.max_column + 1):
        letter = get_column_letter(c)
        max_len = 0
        for r in range(1, ws.max_row + 1):
            v = ws.cell(row=r, column=c).value
            if v is None:
                continue
            max_len = max(max_len, len(str(v)))
        ws.column_dimensions[letter].width = min(max_len + 2, 35)

    # Add Key Insights sheet (simple executive bullets)
    ws2 = wb.create_sheet("Key_Insights", 0)
    ws2["A1"] = "Utility Dispatch Digital Twin — Key Insights"
    ws2["A1"].font = Font(bold=True, size=14)

    bullets = [
        "BaseCase is feasible with mixed dispatch; emissions cap is binding (~100% utilized).",
        "HighDemandStress is infeasible because the emissions cap is too tight to serve 140 MWh with current capacities.",
        "RelaxedEmissionsCap shifts dispatch toward cheaper thermal, reducing cost but increasing emissions to the new cap.",
        "RenewableCapacityExpansion does not change dispatch because emissions cap (not renewable capacity) is binding.",
        "TightEmissionsCap is infeasible; meeting demand within 15 tons requires more low-carbon capacity or lower demand.",
    ]
    for i, b in enumerate(bullets, start=3):
        ws2[f"A{i}"] = f"• {b}"
        ws2[f"A{i}"].alignment = Alignment(wrap_text=True)

    ws2.column_dimensions["A"].width = 110
    ws2.freeze_panes = "A3"


    print(f"\nSaved results to: {out_path}")


if __name__ == "__main__":
    main()
