# SPC Dashboard — Semiconductor Process Monitoring

Interactive Statistical Process Control dashboard with X-bar/R control charts, automated Western Electric Rule violation detection, and Cp/Cpk process capability reporting. Modeled on semiconductor fab process monitoring workflows.

![X-bar Control Chart](docs/xbar_chart.png)

## What This Does

This dashboard implements the same statistical process control analysis used daily by process engineers in semiconductor fabs:

- **X-bar and R control charts** with proper control limits calculated using standard SPC constants (A2, D3, D4) from the Western Electric Statistical Quality Control Handbook
- **All four Western Electric Rules** for detecting non-random patterns:
  - Rule 1: Point beyond 3σ
  - Rule 2: 9 consecutive points same side of center line
  - Rule 3: 6 consecutive points trending in one direction
  - Rule 4: 2 of 3 consecutive points beyond 2σ
- **Process capability indices** (Cp, Cpk, Cpu, Cpl) with industry-standard interpretation thresholds (Cpk ≥ 1.33 = capable, ≥ 1.67 = Six Sigma)
- **Interactive specification limits** — adjust USL/LSL and watch capability metrics recalculate live

## Manufacturing Context

SPC is the foundation of semiconductor quality control. Every fab tracks process measurements like oxide thickness, gate length, and etch depth using exactly these techniques. When a control chart violation fires, an engineer investigates — possibly halting the line. When Cpk drops below 1.33, the process is flagged for improvement. This dashboard simulates that workflow end-to-end using a synthetic oxide thickness process (target 500 Å, ±10 Å spec) with intentionally injected out-of-control events to demonstrate violation detection.

## Tech Stack

- **Python 3.10+**
- **pandas / numpy / scipy** — data handling and statistical calculations
- **plotly / dash** — interactive charts and web dashboard
- **matplotlib** — static chart export

## Project Structure
spc-dashboard/
├── app.py                    # Dash dashboard entry point
├── data/
│   └── process_data.csv      # Simulated oxide thickness data
├── src/
│   ├── generate_data.py      # Synthetic data generation
│   ├── spc_engine.py         # Subgroup stats and control limits
│   ├── western_electric.py   # All 4 Western Electric Rules
│   ├── capability.py         # Cp/Cpk capability indices
│   └── export_chart.py       # Static chart export utility
├── docs/
│   └── xbar_chart.png        # README visual
├── requirements.txt
└── README.md

## How to Run

1. Clone the repo and create a virtual environment:
```bash
   git clone https://github.com/edwardtorres/spc-dashboard.git
   cd spc-dashboard
   python -m venv venv
```
2. Activate the venv (Windows): `.\venv\Scripts\Activate.ps1`
   Or (Mac/Linux): `source venv/bin/activate`
3. Install dependencies:
```bash
   pip install -r requirements.txt
```
4. Generate the synthetic data (only needed once):
```bash
   python src/generate_data.py
```
5. Launch the dashboard:
```bash
   python app.py
```
6. Open your browser to `http://127.0.0.1:8050`

## Sample Output

Running on the included synthetic dataset (50 subgroups of 5 wafer measurements each, with 2 injected out-of-control events):
Process target:        500.0 Å
Process mean:          500.2739 Å
Estimated sigma:       2.5168 Å
USL / LSL:             510.0 / 490.0 Å
Cp  (spread only):     1.324
Cpk (worse of 2):      1.288
Assessment: Marginally capable — improvement recommended

The dashboard correctly flags both injected anomalies (subgroups 20 and 35) as Rule 1 violations.

## Key Industry Terms

| Term | Definition |
|------|------------|
| SPC | Statistical Process Control — real-time monitoring using statistics |
| X-bar chart | Tracks the mean of each subgroup over time |
| R chart | Tracks within-subgroup variability over time |
| UCL / LCL | Upper/Lower Control Limits (±3σ from center) |
| USL / LSL | Upper/Lower Specification Limits (engineering requirements) |
| Cp | Process capability (spread vs. spec width) |
| Cpk | Process capability accounting for centering |
| Out-of-control signal | Pattern indicating process has shifted |

## Author

Edward Torres — Built as a portfolio project demonstrating semiconductor manufacturing QC workflows. Phoenix, AZ.
