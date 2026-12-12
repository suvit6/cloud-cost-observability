# Cloud Cost Observability Pipeline

A FinOps tool designed to apply SRE principles (monitoring, baselines, alerting) to cloud spend. It ingests daily cloud billing data, learns what "normal" spend looks like per service, and flags days where spend deviates significantly.

## The Problem
Static budget alerts (e.g., "Alert me if EC2 > $100") are noisy. They don't account for natural business growth or weekend dips. This pipeline uses a statistical baseline to detect true cost regressions.

## Architecture
1. **Ingestion (`generate_data.py`)** — Simulates raw cloud billing exports (or parses real AWS Cost Explorer CSVs).
2. **Pipeline (`pipeline.py`)**:
   - Normalizes and stores data in SQLite.
   - Computes a 7-day rolling-median baseline per service.
   - Flags anomalies where `Actual Cost > 1.5x Baseline` AND `Overspend >= $10`.
   - Outputs actionable alerts.
3. **Dashboard (`app.py`)** — A Streamlit web app visualizing actual vs. expected spend, with drill-down tables for anomalies.
4. **Runbook (`runbook.md`)** — Standard Operating Procedure (SOP) for triaging a cost anomaly incident.

## Design Decisions
- **Rolling median over rolling mean:** A single massive spike (e.g., a one-off batch job) will not distort the baseline for the following days.
- **Ratio + absolute floor:** We only alert if a service is 1.5x its baseline *and* the overspend is at least $10. This reduces false positives on very small services (e.g., going from $2 to $5 is a 2.5x spike, but not worth waking an engineer for).
- **SQLite:** Keeps the pipeline re-runnable and queryable without requiring complex infrastructure.

## How to Run Locally
```bash
# 1. Setup environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Generate data and run pipeline
python generate_data.py
python pipeline.py

# 3. Launch dashboard
streamlit run app.py