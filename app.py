import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from model import run_simulation


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Grid & Market Analytics",
    page_icon="⚡",
    layout="wide"
)

st.markdown("""
<style>
.block-container {
    padding-top: 3rem;
    padding-bottom: 2rem;
}

[data-testid="stMetricValue"] {
    font-size: 32px;
}

[data-testid="stMetric"] {
    border-radius: 12px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 25px;
}

.stTabs [data-baseweb="tab"] {
    font-size: 16px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# COLORS
# ==========================================

WIND = "#00B894"
GAS = "#F39C12"
BLUE = "#3498DB"
RED = "#E74C3C"
GRAY = "#94A3B8"


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("⚡ Grid Analytics")

st.sidebar.caption("SIMULATION PARAMETERS")

st.sidebar.divider()

st.sidebar.subheader("Transmission")

capacity = st.sidebar.slider(
    "Transmission Capacity (MW)",
    100, 1500, 500, 50
)

st.sidebar.subheader("Generation")

wind = st.sidebar.slider(
    "Wind Availability (%)",
    0, 150, 100, 5
)

gas_cost = st.sidebar.number_input(
    "Gas Marginal Cost (€/MWh)",
    1, 300, 90, 5
)

st.sidebar.subheader("Demand")

demand = st.sidebar.slider(
    "Electricity Demand (%)",
    60, 140, 100, 5
)

st.sidebar.divider()

st.sidebar.info(
    "Reference scenario: 1,500 MW transmission "
    "capacity with identical generation and demand assumptions."
)

st.sidebar.caption(
    "PyPSA · HiGHS · Streamlit · Plotly"
)


# ==========================================
# OPTIMIZATION
# ==========================================

@st.cache_data(show_spinner=False)
def solve_network(capacity, wind, gas_cost, demand):

    return run_simulation(
        transmission_capacity=capacity,
        wind_availability=wind,
        gas_cost=gas_cost,
        demand_factor=demand
    )


with st.spinner("Optimizing network..."):

    reference = solve_network(
        1500, wind, gas_cost, demand
    )

    results = solve_network(
        capacity, wind, gas_cost, demand
    )


# ==========================================
# KPI CALCULATIONS
# ==========================================

total_cost = results["Generation Cost"].sum()
reference_cost = reference["Generation Cost"].sum()

additional_cost = total_cost - reference_cost

curtailment = results["Curtailment"].sum()

reference_curtailment = reference["Curtailment"].sum()

gas_generation = results["Gas"].sum()
wind_generation = results["Wind"].sum()

renewable_share = (
    wind_generation / results["Demand"].sum() * 100
)

congestion_hours = (
    results["Line Loading"] >= 99.999
).sum()


# ==========================================
# HEADER
# ==========================================

st.title("Electricity Grid & Market Analytics")

st.caption(
    "ENERGY SYSTEM MODELLING  •  "
    "LINEAR OPTIMAL POWER FLOW  •  "
    "24-HOUR SIMULATION"
)

st.markdown(
    "Analysis of transmission constraints, renewable "
    "integration and electricity generation costs."
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Generation Cost",
    f"€{total_cost:,.0f}",
    delta=f"€{additional_cost:+,.0f}",
    delta_color="inverse",
    border=True
)

col2.metric(
    "Wind Curtailment",
    f"{curtailment:,.0f} MWh",
    delta=f"{curtailment-reference_curtailment:+,.0f} MWh",
    delta_color="inverse",
    border=True
)

col3.metric(
    "Renewable Share",
    f"{renewable_share:.1f}%",
    border=True
)

col4.metric(
    "Hours at Line Limit",
    f"{congestion_hours} / 24",
    border=True
)

st.caption("KPI differences are relative to the reference scenario.")


# ==========================================
# CHART FORMATTING
# ==========================================

def format_chart(fig, title, y_title):

    fig.update_layout(
        title=title,
        height=360,
        hovermode="x unified",
        yaxis_title=y_title,
        margin=dict(l=65, r=25, t=55, b=55),
        legend=dict(
            orientation="h",
            y=-0.20
        )
    )

    fig.update_xaxes(
        tickformat="%H:%M",
        dtick=10800000
    )

    return fig


# ==========================================
# DASHBOARD TABS
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Dispatch Overview",
    "⚡ Network Visualization",
    "📈 Sensitivity Analysis",
    "📋 Data & Results"
])


# ==========================================
# TAB 1 - DISPATCH OVERVIEW
# ==========================================

with tab1:

    left, right = st.columns(2)

    with left:

        fig = go.Figure()

        fig.add_scatter(
            x=results.index,
            y=results["Wind"],
            name="Wind",
            mode="lines",
            stackgroup="generation",
            line=dict(color=WIND)
        )

        fig.add_scatter(
            x=results.index,
            y=results["Gas"],
            name="Gas",
            mode="lines",
            stackgroup="generation",
            line=dict(color=GAS)
        )

        fig.add_scatter(
            x=results.index,
            y=results["Demand"],
            name="Demand",
            mode="lines",
            line=dict(
                color=GRAY,
                width=3,
                dash="dash"
            )
        )

        format_chart(
            fig,
            "Generation Dispatch & Demand",
            "Power (MW)"
        )

        st.plotly_chart(fig, width="stretch")

    with right:

        fig = go.Figure()

        fig.add_scatter(
            x=results.index,
            y=results["Line Loading"],
            name="Selected Scenario",
            mode="lines",
            line=dict(color=BLUE, width=3)
        )

        fig.add_scatter(
            x=reference.index,
            y=reference["Line Loading"],
            name="Reference",
            mode="lines",
            line=dict(
                color=GRAY,
                dash="dash"
            )
        )

        fig.add_hline(
            y=100,
            line_color=RED,
            line_dash="dot"
        )

        format_chart(
            fig,
            "Transmission Line Loading",
            "Loading (%)"
        )

        fig.update_yaxes(range=[0, 115])

        st.plotly_chart(fig, width="stretch")

    left, right = st.columns(2)

    with left:

        fig = go.Figure()

        fig.add_scatter(
            x=results.index,
            y=results["North Price"],
            name="North",
            mode="lines+markers",
            line=dict(color=BLUE, width=3)
        )

        fig.add_scatter(
            x=results.index,
            y=results["South Price"],
            name="South",
            mode="lines",
            line=dict(
                color=RED,
                width=3,
                dash="dash"
            )
        )

        format_chart(
            fig,
            "Nodal Marginal Prices",
            "Price (€/MWh)"
        )

        st.plotly_chart(fig, width="stretch")

    with right:

        fig = go.Figure()

        fig.add_scatter(
            x=results.index,
            y=results["Available Wind"],
            name="Available Wind",
            mode="lines",
            line=dict(
                color=GRAY,
                dash="dash"
            )
        )

        fig.add_scatter(
            x=results.index,
            y=results["Wind"],
            name="Utilized Wind",
            mode="lines",
            fill="tonexty",
            fillcolor="rgba(231,76,60,0.20)",
            line=dict(color=WIND, width=3)
        )

        format_chart(
            fig,
            "Wind Availability & Curtailment",
            "Power (MW)"
        )

        st.plotly_chart(fig, width="stretch")


# ==========================================
# TAB 2 - NETWORK VISUALIZATION
# ==========================================

with tab2:

    st.subheader("Interactive Transmission Network")

    hour = st.slider(
        "Select Simulation Hour",
        0, 23, 0,
        format="%02d:00"
    )

    row = results.iloc[hour]

    loading = row["Line Loading"]

    if loading >= 99.999:
        line_color = RED
        status = "At Capacity Limit"

    elif loading >= 80:
        line_color = GAS
        status = "High Loading"

    else:
        line_color = WIND
        status = "Normal Operation"

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Transmission Flow",
        f"{row['Line Flow']:.1f} MW"
    )

    col2.metric(
        "Line Loading",
        f"{loading:.1f}%"
    )

    col3.metric(
        "Nodal Price Difference",
        f"€{row['South Price']-row['North Price']:.1f}/MWh"
    )

    fig = go.Figure()

    # Electrical connections
    connections = [
        ([1, 3], [3, 3], WIND),
        ([3, 7], [3, 3], line_color),
        ([7, 9], [3, 3], BLUE),
        ([7, 7], [5, 3], GAS)
    ]

    for x, y, color in connections:

        fig.add_trace(
            go.Scatter(
                x=x,
                y=y,
                mode="lines",
                line=dict(
                    color=color,
                    width=6
                ),
                hoverinfo="skip",
                showlegend=False
            )
        )

    # Electrical components
    components = [
        (1, 3, WIND, "Wind Farm"),
        (3, 3, BLUE, "North Bus"),
        (7, 3, BLUE, "South Bus"),
        (9, 3, RED, "Demand"),
        (7, 5, GAS, "Gas Plant")
    ]

    for x, y, color, name in components:

        fig.add_trace(
            go.Scatter(
                x=[x],
                y=[y],
                mode="markers",
                marker=dict(
                    size=32,
                    color=color
                ),
                name=name,
                hovertemplate=name + "<extra></extra>",
                showlegend=False
            )
        )

    # Dynamic labels
    labels = [
        (
            1, 2.15,
            f"<b>Wind Farm</b><br>"
            f"{row['Wind']:.0f} MW"
        ),
        (
            3, 2.15,
            f"<b>North</b><br>"
            f"380 kV<br>"
            f"{row['North Price']:.0f} €/MWh"
        ),
        (
            7, 2.15,
            f"<b>South</b><br>"
            f"380 kV<br>"
            f"{row['South Price']:.0f} €/MWh"
        ),
        (
            9, 2.15,
            f"<b>Demand</b><br>"
            f"{row['Demand']:.0f} MW"
        ),
        (
            7, 5.65,
            f"<b>Gas Plant</b><br>"
            f"{row['Gas']:.0f} MW"
        ),
        (
            5, 3.85,
            f"<b>{row['Line Flow']:.0f} / "
            f"{capacity} MW</b><br>"
            f"{loading:.1f}% Loading"
        )
    ]

    for x, y, text in labels:

        fig.add_annotation(
            x=x,
            y=y,
            text=text,
            showarrow=False,
            font=dict(size=15)
        )

    # Power flow direction
    if row["Line Flow"] > 0.001:

        fig.add_annotation(
            x=5.4,
            y=3,
            ax=-55,
            ay=0,
            text="",
            showarrow=True,
            arrowhead=2,
            arrowsize=1.5,
            arrowwidth=5,
            arrowcolor=line_color
        )

    fig.update_layout(
        height=400,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(
            visible=False,
            range=[0, 10],
            fixedrange=True
        ),
        yaxis=dict(
            visible=False,
            range=[0.8, 6.4],
            fixedrange=True
        )
    )

    st.plotly_chart(fig, width="stretch")

    if loading >= 99.999:

        st.error(
            f"Transmission line at capacity limit — "
            f"{hour:02d}:00"
        )

    elif loading >= 80:

        st.warning(
            f"High transmission loading — {hour:02d}:00"
        )

    else:

        st.success(
            f"Normal transmission operation — "
            f"{hour:02d}:00"
        )

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Available Wind",
        f"{row['Available Wind']:.0f} MW"
    )

    col2.metric(
        "Curtailed Wind",
        f"{row['Curtailment']:.0f} MWh"
    )

    col3.metric(
        "Hourly Generation Cost",
        f"€{row['Generation Cost']:,.0f}"
    )

    st.caption(
        "Green: below 80% | Orange: 80–100% | "
        "Red: capacity limit reached"
    )


# ==========================================
# TAB 3 - SENSITIVITY ANALYSIS
# ==========================================

with tab3:

    st.subheader("Transmission Capacity Sensitivity")

    st.write(
        "Evaluate the impact of transmission capacity "
        "on generation costs, wind curtailment and "
        "transmission utilization."
    )

    st.info(
        "15 optimization scenarios from 100 MW to "
        "1,500 MW in steps of 100 MW."
    )

    current_settings = (
        wind,
        gas_cost,
        demand
    )

    if st.button(
        "Run Sensitivity Analysis",
        type="primary"
    ):

        sensitivity_data = []

        progress = st.progress(0)

        for i, cap in enumerate(range(100, 1501, 100)):

            simulation = solve_network(
                cap,
                wind,
                gas_cost,
                demand
            )

            sensitivity_data.append({

                "Capacity": cap,

                "Generation Cost":
                    simulation["Generation Cost"].sum(),

                "Curtailment":
                    simulation["Curtailment"].sum(),

                "Hours at Limit":
                    (simulation["Line Loading"]
                     >= 99.999).sum(),

                "Wind Generation":
                    simulation["Wind"].sum(),

                "Gas Generation":
                    simulation["Gas"].sum()

            })

            progress.progress((i + 1) / 15)

        st.session_state["sensitivity"] = (
            pd.DataFrame(sensitivity_data)
        )

        st.session_state["settings"] = current_settings

        progress.empty()

    if (
        "sensitivity" in st.session_state
        and st.session_state.get("settings")
        == current_settings
    ):

        sensitivity = st.session_state["sensitivity"]

        threshold = sensitivity.loc[
            sensitivity["Generation Cost"]
            <= reference_cost + 0.0001,
            "Capacity"
        ].min()

        st.success(
            f"The lowest tested transmission capacity "
            f"matching the reference generation cost "
            f"is {threshold:.0f} MW."
        )

        charts = [
            (
                "Generation Cost",
                "Generation Cost (€)",
                BLUE
            ),
            (
                "Curtailment",
                "Wind Curtailment (MWh)",
                WIND
            ),
            (
                "Hours at Limit",
                "Hours at Capacity Limit",
                GAS
            )
        ]

        for column, title, color in charts:

            fig = go.Figure()

            fig.add_scatter(
                x=sensitivity["Capacity"],
                y=sensitivity[column],
                mode="lines+markers",
                line=dict(
                    color=color,
                    width=3
                ),
                marker=dict(size=8),
                name=column
            )

            fig.add_vline(
                x=threshold,
                line_dash="dash",
                line_color=GRAY
            )

            fig.update_layout(
                title=title,
                xaxis_title="Transmission Capacity (MW)",
                yaxis_title=title,
                height=350,
                hovermode="x unified"
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

        st.dataframe(
            sensitivity.round(2),
            width="stretch",
            hide_index=True
        )

        st.download_button(
            "Download Sensitivity Results",
            data=sensitivity.to_csv(index=False),
            file_name="sensitivity_analysis.csv",
            mime="text/csv"
        )

        st.caption(
            "Transmission investment costs are excluded. "
            "The identified threshold does not represent "
            "an economically optimal investment decision."
        )


# ==========================================
# TAB 4 - DATA AND RESULTS
# ==========================================

with tab4:

    st.subheader("Scenario Comparison")

    comparison = pd.DataFrame({

        "Metric": [
            "Transmission Capacity (MW)",
            "Wind Generation (MWh)",
            "Gas Generation (MWh)",
            "Demand (MWh)",
            "Curtailment (MWh)",
            "Generation Cost (€)",
            "Hours at Line Limit"
        ],

        "Reference": [
            1500,
            reference["Wind"].sum(),
            reference["Gas"].sum(),
            reference["Demand"].sum(),
            reference_curtailment,
            reference_cost,
            (reference["Line Loading"] >= 99.999).sum()
        ],

        "Selected Scenario": [
            capacity,
            wind_generation,
            gas_generation,
            results["Demand"].sum(),
            curtailment,
            total_cost,
            congestion_hours
        ]
    })

    comparison["Difference"] = (
        comparison["Selected Scenario"]
        - comparison["Reference"]
    )

    st.dataframe(
        comparison.round(2),
        width="stretch",
        hide_index=True
    )

    st.subheader("Hourly Simulation Results")

    st.caption(
        "Power: MW | Loading: % | Prices: €/MWh | "
        "Hourly cost: €"
    )

    st.dataframe(
        results.round(2),
        width="stretch"
    )

    st.download_button(
        "Download Hourly Results",
        data=results.to_csv(index_label="Timestamp"),
        file_name="simulation_results.csv",
        mime="text/csv"
    )

    with st.expander("Model Assumptions"):

        st.markdown("""
        - Two-bus transmission network
        - 380 kV nominal voltage
        - 1,200 MW installed wind capacity
        - 1,600 MW installed gas capacity
        - 24 hourly snapshots
        - Synthetic generation and demand profiles
        - Lossless linear power flow
        - No storage or unit commitment
        - HiGHS optimization solver
        """)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Educational energy system model using synthetic data. "
    "The network does not represent the actual German "
    "transmission grid. Nodal prices are model outputs "
    "and do not represent German zonal market prices."
)