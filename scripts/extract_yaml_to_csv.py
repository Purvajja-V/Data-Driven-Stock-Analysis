# scripts/extract_yaml_to_csv.py
import sys
from pathlib import Path
import yaml
import pandas as pd
from collections import defaultdict

RAW_DIR = Path("./data_raw")
OUT_DIR = Path("./csv_by_symbol")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Keys that might appear (Ticker instead of symbol)
EXPECTED_KEYS = {"ticker", "date", "open", "high", "low", "close", "volume"}

data_by_ticker = defaultdict(list)

# Find all YAML files
yaml_files = list(RAW_DIR.rglob("*.yaml")) + list(RAW_DIR.rglob("*.yml"))
if not yaml_files:
    print("No YAML files found under", RAW_DIR)
    sys.exit(1)

for yf in yaml_files:
    try:
        with open(yf, 'r', encoding='utf-8') as f:
            docs = list(yaml.safe_load_all(f))
            for doc in docs:
                if not doc:
                    continue
                # Each doc is a list of records
                if isinstance(doc, list):
                    for rec in doc:
                        if isinstance(rec, dict):
                            rec = {k.lower(): v for k, v in rec.items()}
                            if 'ticker' in rec:
                                data_by_ticker[rec['ticker']].append(rec)
    except Exception as e:
        print("Error reading", yf, ":", e)

# Write per-ticker CSV
for ticker, rows in data_by_ticker.items():
    df = pd.DataFrame(rows)
    # Normalize column names
    rename_map = {}
    for c in df.columns:
        lc = c.lower().strip()
        if lc in EXPECTED_KEYS:
            rename_map[c] = lc.capitalize()
    df = df.rename(columns=rename_map)

    # Ensure all required columns exist
    for req in ["Ticker", "Date", "Open", "High", "Low", "Close", "Volume"]:
        if req not in df.columns:
            df[req] = pd.NA

    # Reorder columns
    df = df[["Ticker", "Date", "Open", "High", "Low", "Close", "Volume"] + 
            [c for c in df.columns if c not in ["Ticker", "Date", "Open", "High", "Low", "Close", "Volume"]]]

    out_path = OUT_DIR / f"{ticker.upper()}.csv"
    df.to_csv(out_path, index=False)
    print("Saved", out_path)

print("✅ Done! Total tickers processed:", len(data_by_ticker))
