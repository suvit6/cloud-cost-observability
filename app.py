import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Cloud Cost Observability", layout="wide")
st.title("Cloud Cost Observability")
st.markdown("Monitoring daily cloud spend and detecting anomalies against a 7-day rolling baseline.")

con = sqlite3.connect("cost.db")
df = pd.read_sql("SELECT * FROM costs_scored", con)
con.close()
df["is_anomaly"] = df["is_anomaly"].astype(bool)
# Ensure date is a datetime object for charting
df["date"] = pd.to_datetime(df["date"])

# Top-line metrics
total_spend = df["cost"].sum()
anomalies = df[df["is_anomaly"]]
anomaly_count = len(anomalies)

col1, col2 = st.columns(2)
col1.metric("Total Spend (60 days)", f"${total_spend:,.2f}")
col2.metric("Anomalies Detected", anomaly_count)

st.divider()

# Charts per service
for svc in sorted(df["service"].unique()):
    s = df[df["service"] == svc].sort_values("date").set_index("date")
    st.subheader(f"{svc} Spend")
    
    # Line chart showing actual vs expected
    st.line_chart(s[["cost", "expected"]], color=["#e45756", "#4c78a8"])
    
    # Show a table of anomalies for this service
    an = s[s["is_anomaly"]].reset_index()
    if not an.empty:
        st.caption("Anomalous days:")
        st.dataframe(
            an[["date", "cost", "expected", "overspend"]], 
            hide_index=True,
            use_container_width=True
        )
    else:
        st.caption("No anomalies detected for this service.")