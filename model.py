import pypsa
import pandas as pd

# Configure PyPSA
pypsa.options.api.legacy_string_dtype = True


def run_simulation(
    transmission_capacity=500,
    wind_availability=100,
    gas_cost=90,
    demand_factor=100
):

    # ==========================================
    # 1. Create network
    # ==========================================

    network = pypsa.Network()

    snapshots = pd.date_range(
        start="2025-01-01",
        periods=24,
        freq="h"
    )

    network.set_snapshots(snapshots)

    # ==========================================
    # 2. Add buses
    # ==========================================

    network.add("Carrier", "AC")
    network.add("Carrier", "wind")
    network.add("Carrier", "gas")

    network.add(
        "Bus",
        "North",
        v_nom=380
    )

    network.add(
        "Bus",
        "South",
        v_nom=380
    )

    # ==========================================
    # 3. Add transmission line
    # ==========================================

    network.add(
        "Line",
        "North-South",
        bus0="North",
        bus1="South",
        x=30,
        r=0,
        s_nom=transmission_capacity
    )

    # ==========================================
    # 4. Synthetic wind generation profile
    # ==========================================

    wind_profile = pd.Series(
        [
            0.74, 0.78, 0.81, 0.86,
            0.83, 0.76, 0.69, 0.58,
            0.52, 0.46, 0.39, 0.33,
            0.29, 0.32, 0.38, 0.45,
            0.53, 0.61, 0.68, 0.73,
            0.77, 0.82, 0.85, 0.80
        ],
        index=snapshots
    )

    wind_profile = (
        wind_profile * wind_availability / 100
    ).clip(lower=0, upper=1)

    # ==========================================
    # 5. Add wind generator
    # ==========================================

    network.add(
        "Generator",
        "Wind",
        bus="North",
        carrier="wind",
        p_nom=1200,
        marginal_cost=0,
        p_max_pu=wind_profile
    )

    # ==========================================
    # 6. Add gas generator
    # ==========================================

    network.add(
        "Generator",
        "Gas",
        bus="South",
        carrier="gas",
        p_nom=1600,
        marginal_cost=gas_cost
    )

    # ==========================================
    # 7. Synthetic electricity demand
    # ==========================================

    demand_profile = pd.Series(
        [
            620, 600, 580, 570,
            590, 640, 730, 810,
            860, 880, 850, 830,
            820, 800, 780, 810,
            860, 940, 990, 960,
            900, 830, 750, 680
        ],
        index=snapshots
    )

    demand_profile = demand_profile * demand_factor / 100

    network.add(
        "Load",
        "Demand",
        bus="South",
        p_set=demand_profile
    )

    # ==========================================
    # 8. Optimize network
    # ==========================================

    status, condition = network.optimize(
        solver_name="highs",
        include_objective_constant=False,
        log_to_console=False
    )

    if status != "ok" or condition != "optimal":
        raise RuntimeError(
            f"Optimization failed: {status}, {condition}"
        )

    # ==========================================
    # 9. Extract simulation results
    # ==========================================

    results = pd.DataFrame(index=snapshots)

    results["Wind"] = network.generators_t.p["Wind"]

    results["Gas"] = network.generators_t.p["Gas"]

    results["Demand"] = demand_profile

    results["Available Wind"] = wind_profile * 1200

    results["Curtailment"] = (
        results["Available Wind"] - results["Wind"]
    )

    results["Line Flow"] = (
        network.lines_t.p0["North-South"]
    )

    results["Line Loading"] = (
        results["Line Flow"].abs()
        / transmission_capacity * 100
    )

    results["North Price"] = (
        network.buses_t.marginal_price["North"]
    )

    results["South Price"] = (
        network.buses_t.marginal_price["South"]
    )

    results["Generation Cost"] = (
        results["Gas"] * gas_cost
    )

    # ==========================================
    # 10. Validate results
    # ==========================================

    tolerance = 1e-6

    power_balance = (
        results["Wind"]
        + results["Gas"]
        - results["Demand"]
    )

    if power_balance.abs().max() > tolerance:
        raise ValueError("Power balance violation")

    if results["Line Loading"].max() > 100 + tolerance:
        raise ValueError("Transmission capacity violation")

    if results["Curtailment"].min() < -tolerance:
        raise ValueError("Invalid wind curtailment")

    if results.isna().any().any():
        raise ValueError("Missing optimization results")

    if abs(results["Generation Cost"].sum()
           - network.objective) > tolerance:
        raise ValueError("Generation cost mismatch")

    return results


# ==========================================
# 11. Run standalone simulation
# ==========================================

if __name__ == "__main__":

    reference = run_simulation(
        transmission_capacity=1500
    )

    constrained = run_simulation(
        transmission_capacity=500
    )

    print("\n" + "=" * 60)
    print("ELECTRICITY GRID AND MARKET SIMULATION")
    print("=" * 60)

    print("\nHOURLY RESULTS - CONSTRAINED SCENARIO\n")

    print(constrained.round(2).to_string())

    print("\nSCENARIO COMPARISON\n")

    comparison = pd.DataFrame({

        "Reference": [
            reference["Wind"].sum(),
            reference["Gas"].sum(),
            reference["Demand"].sum(),
            reference["Curtailment"].sum(),
            reference["Generation Cost"].sum(),
            (reference["Line Loading"] >= 99.999).sum()
        ],

        "Constrained": [
            constrained["Wind"].sum(),
            constrained["Gas"].sum(),
            constrained["Demand"].sum(),
            constrained["Curtailment"].sum(),
            constrained["Generation Cost"].sum(),
            (constrained["Line Loading"] >= 99.999).sum()
        ]

    }, index=[
        "Wind Generation (MWh)",
        "Gas Generation (MWh)",
        "Total Demand (MWh)",
        "Wind Curtailment (MWh)",
        "Generation Cost (EUR)",
        "Hours at Transmission Limit"
    ])

    print(comparison.round(2))

    additional_cost = (
        constrained["Generation Cost"].sum()
        - reference["Generation Cost"].sum()
    )

    print(f"\nAdditional generation cost: {additional_cost:,.2f} EUR")

    print("\nAll validation checks passed.")