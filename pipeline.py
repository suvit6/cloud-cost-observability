import sqlite3
import pandas as pd

DB = "cost.db"
CSV = "data/billing.csv"

def ingest():
    df = pd.read_csv(CSV)
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["cost"] = df["cost"].astype(float)
    df["service"] = df["service"].astype(str).str.strip()

    # Data-quality check: drop rows with nulls or negative cost
    before = len(df)
    df = df.dropna(subset=["date", "service", "cost"])
    df = df[df["cost"] >= 0]
    dropped = before - len(df)

    con = sqlite3.connect(DB)
    con.execute("DROP TABLE IF EXISTS raw_costs")
    df.to_sql("raw_costs", con, index=False)
    con.close()

    print(f"[Ingest] Loaded {len(df)} rows (dropped {dropped} bad rows)")

def baseline():
    con = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM raw_costs", con)
    df = df.sort_values(["service", "date"])

    # Baseline = median of previous 7 days (shift(1) prevents looking at today's cost)
    df["expected"] = (
        df.groupby("service")["cost"]
          .transform(lambda s: s.shift(1).rolling(window=7, min_periods=3).median())
    )

    df.to_sql("costs_with_baseline", con, index=False, if_exists="replace")
    con.close()
    print(f"[Baseline] Computed rolling medians for {df['expected'].notna().sum()} rows")

def detect(threshold=1.5, min_overspend=10.0):
    con = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM costs_with_baseline", con)
    df = df.dropna(subset=["expected"])
    df["overspend"] = df["cost"] - df["expected"]

    # Anomaly if: cost > 1.5x baseline AND overspend is at least $10
    df["is_anomaly"] = (
        (df["cost"] > threshold * df["expected"]) &
        (df["overspend"] >= min_overspend)
    )

    df.to_sql("costs_scored", con, index=False, if_exists="replace")
    anomalies = df[df["is_anomaly"]].sort_values(["date", "service"])
    con.close()
    
    print(f"[Detect] Found {len(anomalies)} anomalies")
    return anomalies

def alert(anomalies):
    if anomalies.empty:
        print("No anomalies to alert.")
        return
    print("\n=== COST ANOMALY ALERTS ===")
    for _, r in anomalies.iterrows():
        print(
            f"[{r['date']}] {r['service']}: "
            f"actual ${r['cost']:.2f}, expected ${r['expected']:.2f}, "
            f"overspend ${r['overspend']:.2f}"
        )

if __name__ == "__main__":
    print("Starting Cost Pipeline...")
    ingest()
    baseline()
    anomalies = detect()
    alert(anomalies)
    print("\nPipeline finished.")