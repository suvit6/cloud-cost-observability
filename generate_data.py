import pandas as pd
import numpy as np
from datetime import date, timedelta

np.random.seed(42)

DAYS = 60
START = date(2026, 9, 1)
SERVICES = {"EC2": 100.0, "S3": 50.0, "RDS": 20.0}
SPIKE_DAY_INDEX = 45   # inject a spike on day 45 for EC2

rows = []
for i in range(DAYS):
    d = START + timedelta(days=i)
    weekend_factor = 0.7 if d.weekday() >= 5 else 1.0
    for svc, base in SERVICES.items():
        noise = np.random.normal(0, base * 0.08)
        cost = max(0.0, base * weekend_factor + noise)
        if svc == "EC2" and i == SPIKE_DAY_INDEX:
            cost = 360.0
        rows.append({"date": d.isoformat(), "service": svc, "cost": round(cost, 2)})

df = pd.DataFrame(rows).sort_values(["date", "service"])
df.to_csv("data/billing.csv", index=False)
print(f"wrote {len(df)} rows to data/billing.csv")
print(df.head())