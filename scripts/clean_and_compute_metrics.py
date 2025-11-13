# scripts/clean_and_compute_metrics.py
import pandas as pd
import numpy as np
from pathlib import Path

# Input and output folders
IN_DIR = Path("./csv_by_symbol")
OUT_DIR = Path("./cleaned_csv")
OUT_DIR.mkdir(parents=True, exist_ok=True)

all_summary = []

for csv_file in sorted(IN_DIR.glob("*.csv")):
    try:
        df = pd.read_csv(csv_file)

        # Standardize column names
        df.columns = [c.strip().capitalize() for c in df.columns]

        # Make sure essential columns exist
        required = ["Ticker", "Date", "Open", "High", "Low", "Close", "Volume"]
        for col in required:
            if col not in df.columns:
                df[col] = pd.NA

        # Convert data types
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        for col in ["Open", "High", "Low", "Close", "Volume"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        # Sort by date
        df = df.sort_values("Date").reset_index(drop=True)

        # Fill missing values
        df[["Open", "High", "Low", "Close"]] = df[["Open", "High", "Low", "Close"]].ffill().bfill()

        # ---- Add Key Metrics ----
        df['Daily_Return'] = df['Close'].pct_change()
        df['Volatility'] = df['Daily_Return'].rolling(window=30).std() * (252 ** 0.5)
        df['Yearly_Return'] = (df['Close'] / df['Close'].iloc[0]) - 1

        # Calculate summary metrics for each stock
        if len(df) > 1 and df["Close"].iloc[0] != 0:
            yearly_return = (df["Close"].iloc[-1] - df["Close"].iloc[0]) / df["Close"].iloc[0]
        else:
            yearly_return = np.nan

        volatility = df["Daily_Return"].std(skipna=True)

        # Store summary info
        all_summary.append({
            "Ticker": df["Ticker"].iloc[0],
            "First_Date": df["Date"].min(),
            "Last_Date": df["Date"].max(),
            "Yearly_Return": yearly_return,
            "Volatility": volatility
        })

        # Save cleaned CSV
        out_path = OUT_DIR / csv_file.name
        df.to_csv(out_path, index=False)
        print(f"Cleaned and saved: {csv_file.name}")

    except Exception as e:
        print(f"Error processing {csv_file.name}: {e}")

# Save summary CSV
summary_df = pd.DataFrame(all_summary)
summary_df.to_csv("summary_by_symbol.csv", index=False)
print("\n✅ Cleaning completed! Summary saved to 'summary_by_symbol.csv'")
