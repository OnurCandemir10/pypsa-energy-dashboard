# Electricity Grid and Market Simulation Dashboard

An interactive energy system modelling project developed using
Python, PyPSA, Streamlit and Plotly to investigate the impact of
transmission constraints on electricity system operation.

The project combines mathematical optimization, electrical network
modelling and interactive data visualization.

## Project Overview

Renewable electricity generation and electricity demand are often
geographically distributed unevenly. Limited transmission capacity
can prevent low-cost generation from reaching demand centres,
resulting in renewable curtailment and higher generation costs.

This project investigates these effects using a simplified
two-bus electricity network inspired by the geographical distribution
of renewable generation and electricity demand in Germany.

## Features

- Linear Optimal Power Flow (LOPF) using PyPSA
- Economic dispatch optimization using HiGHS
- Interactive transmission network visualization
- Configurable transmission capacity
- Adjustable wind availability and electricity demand
- Nodal marginal electricity price analysis
- Renewable energy curtailment analysis
- Transmission capacity sensitivity analysis
- Reference and constrained scenario comparison
- Interactive Plotly charts
- CSV export of simulation results

## Network Model

The electrical network consists of two buses connected by a single
380 kV transmission line.

```text
              Wind Farm
              1,200 MW
              0 EUR/MWh
                  |
                  |
             [ North ]
                  |
                  |
         Transmission Line
        Variable Capacity
                  |
                  |
             [ South ]
              /     \
             /       \
       Gas Plant    Demand
       1,600 MW     Variable
       90 EUR/MWh
```

### Model Parameters

| Parameter | Default Value |
|---|---:|
| Number of buses | 2 |
| Nominal voltage | 380 kV |
| Installed wind capacity | 1,200 MW |
| Installed gas capacity | 1,600 MW |
| Wind marginal cost | 0 EUR/MWh |
| Gas marginal cost | 90 EUR/MWh |
| Reference transmission capacity | 1,500 MW |
| Constrained transmission capacity | 500 MW |
| Simulation horizon | 24 hours |
| Temporal resolution | 1 hour |

## Mathematical Formulation

The objective is to minimize total electricity generation costs
over the simulation horizon.

### Objective Function

$$
\min \sum_{t \in T} \sum_{g \in G} c_g P_{g,t} \Delta t
$$

Where:

- $c_g$ represents the marginal generation cost
- $P_{g,t}$ represents the generation output
- $\Delta t$ represents the duration of each snapshot

### Nodal Power Balance

North bus:

$$
P_{wind,t} - F_t = 0
$$

South bus:

$$
P_{gas,t} + F_t = D_t
$$

### Transmission Capacity Constraint

$$
-F_{max} \leq F_t \leq F_{max}
$$

### Wind Generation Constraint

$$
0 \leq P_{wind,t} \leq P_{wind}^{nom} a_t
$$

### Gas Generation Constraint

$$
0 \leq P_{gas,t} \leq P_{gas}^{nom}
$$

PyPSA formulates the linear optimization problem, including the
linearized power flow equations. HiGHS solves the resulting
linear program.

## Dashboard Components

### 1. Dispatch Overview

Interactive visualization of:

- Hourly generation dispatch
- Electricity demand
- Transmission line loading
- Nodal marginal prices
- Available and utilized wind generation

### 2. Network Visualization

An interactive electrical network diagram displaying hourly:

- Wind and gas generation
- Transmission power flow
- Transmission line utilization
- Electricity demand
- Nodal marginal prices

The transmission line changes colour according to its utilization.

### 3. Sensitivity Analysis

Transmission capacity is varied from 100 MW to 1,500 MW
in increments of 100 MW.

Each scenario is optimized to evaluate the relationship
between transmission capacity and:

- Total generation costs
- Renewable energy curtailment
- Hours at the transmission capacity limit

### 4. Data and Results

Detailed hourly simulation results, scenario comparisons
and downloadable CSV files.

## Simulation Results

The following results were obtained using the default model
parameters and synthetic hourly input data.

| Metric | Reference | Constrained | Difference |
|---|---:|---:|---:|
| Transmission capacity (MW) | 1,500 | 500 | -1,000 |
| Wind generation (MWh) | 15,014 | 11,552 | -3,462 |
| Gas generation (MWh) | 3,666 | 7,128 | +3,462 |
| Electricity demand (MWh) | 18,680 | 18,680 | 0 |
| Wind curtailment (MWh) | 2,962 | 6,424 | +3,462 |
| Generation cost (EUR) | 329,940 | 641,520 | +311,580 |
| Hours at line limit | 0 | 19 | +19 |

## Key Findings

Reducing transmission capacity from 1,500 MW to 500 MW
increases daily generation costs by approximately 94.4%.

The transmission constraint prevents 3,462 MWh of available
wind generation from replacing conventional gas generation.

The resulting additional generation cost is:

$$
3462 \times 90 = 311580 \text{ EUR}
$$

During periods of transmission congestion, nodal marginal
prices diverge because additional low-cost wind generation
cannot be transferred to the southern demand centre.

Under the default assumptions, the sensitivity analysis
identifies 900 MW as the lowest tested transmission capacity
that achieves the reference generation cost.

Transmission investment costs are excluded from this analysis.

## Technologies

| Technology | Application |
|---|---|
| Python | Programming and simulation |
| PyPSA | Power system modelling |
| HiGHS | Linear optimization |
| pandas | Time-series processing |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |

## Installation

The project was developed using Python 3.12.

Clone the repository:

```bash
git clone https://github.com/OnurCandemir10/pypsa-energy-dashboard.git

cd pypsa-energy-dashboard
```

Create a virtual environment:

```bash
python3.12 -m venv .venv
```

Activate the virtual environment.

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Run the standalone optimization model:

```bash
python model.py
```

Launch the interactive dashboard:

```bash
python -m streamlit run app.py
```

Open the dashboard in your browser:

http://localhost:8501

## Project Structure

```text
pypsa-energy-dashboard/
├── app.py
├── model.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Model Assumptions and Limitations

- Simplified two-bus transmission network
- Synthetic hourly wind and demand profiles
- Lossless linear power flow approximation
- Perfect foresight over the simulation horizon
- No energy storage
- No unit commitment or ramping constraints
- No transmission investment costs
- No N-1 security assessment
- No actual German transmission network data

The calculated nodal marginal prices represent the marginal
cost of supplying an additional unit of electricity at each
bus within the model.

They do not represent actual German zonal electricity
market prices.

## Potential Extensions

- Multi-bus transmission network
- Solar photovoltaic generation
- Battery energy storage
- CO2 emission constraints
- Real-world electricity demand and renewable generation data
- Transmission expansion optimization
- Comparison of alternative market configurations

## Author

**Onur Candemir**

Electrical Engineering Student  
RWTH Aachen University

This personal learning project was developed to gain practical
experience in energy system modelling, optimization and
interactive visualization using PyPSA.