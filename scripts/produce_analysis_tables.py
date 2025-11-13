# scripts/produce_analysis_tables.py
import pandas as pd
from pathlib import Path

CLEAN_DIR = Path("./cleaned_csv")
MASTER_FILE = Path("master_all_symbols.csv")

# Combine all cleaned CSVs
master_list = []
for f in sorted(CLEAN_DIR.glob("*.csv")):
    try:
        df = pd.read_csv(f, parse_dates=["Date"], infer_datetime_format=True)
        master_list.append(df)
    except Exception as e:
        print("Error reading", f, ":", e)

if not master_list:
    print("No cleaned CSVs found in", CLEAN_DIR)
    raise SystemExit

master = pd.concat(master_list, ignore_index=True)
master.to_csv(MASTER_FILE, index=False)
print(f"✅ Saved combined master file: {MASTER_FILE} (rows: {len(master)})")

# --- Summary metrics per Ticker ---
summary = (
    master.groupby("Ticker", dropna=False)
    .agg({
        "Yearly_Return": "last",
        "Volatility": "last",
        "Close": "mean",
        "Volume": "mean"
    })
    .reset_index()
)

# --- Top 10 Gainers and Losers ---
top10_gainers = summary.sort_values("Yearly_Return", ascending=False).head(10)
top10_losers  = summary.sort_values("Yearly_Return", ascending=True).head(10)

# --- Market summary (green/red count) ---
green = (summary["Yearly_Return"] > 0).sum()
red   = (summary["Yearly_Return"] < 0).sum()
avg_price  = master["Close"].mean(skipna=True)
avg_volume = master["Volume"].mean(skipna=True)

market_summary = pd.DataFrame([{
    "Green_Stocks": int(green),
    "Red_Stocks": int(red),
    "Average_Price": round(avg_price, 2),
    "Average_Volume": int(avg_volume)
}])

# --- Save outputs ---
top10_gainers.to_csv("top10_gainers.csv", index=False)
top10_losers.to_csv("top10_losers.csv", index=False)
market_summary.to_csv("market_summary.csv", index=False)
summary.to_csv("summary_metrics_by_symbol.csv", index=False)

print("✅ Generated:")
print("   top10_gainers.csv")
print("   top10_losers.csv")
print("   market_summary.csv")
print("   summary_metrics_by_symbol.csv")
