# scripts/visualize_data.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

sns.set(style="whitegrid")

# Input files
MASTER_FILE = Path("./master_all_symbols.csv")
SUMMARY_FILE = Path("./summary_metrics_by_symbol.csv")

# --- 1. Trend of a specific stock ---
def plot_stock_trend(ticker="TCS"):
    df = pd.read_csv(MASTER_FILE)
    df = df[df["Ticker"] == ticker]
    df["Date"] = pd.to_datetime(df["Date"])
    plt.figure(figsize=(10, 5))
    plt.plot(df["Date"], df["Close"], label=f"{ticker} Closing Price")
    plt.title(f"{ticker} Stock Price Trend")
    plt.xlabel("Date")
    plt.ylabel("Price (INR)")
    plt.legend()
    plt.tight_layout()
    plt.show()

# --- 2. Top 10 gainers bar chart ---
def plot_top10_gainers():
    df = pd.read_csv(SUMMARY_FILE).dropna(subset=["Yearly_Return"])
    top10 = df.sort_values("Yearly_Return", ascending=False).head(10)
    plt.figure(figsize=(10, 5))
    sns.barplot(x="Ticker", y="Yearly_Return", data=top10, palette="Greens_r")
    plt.title("Top 10 Gainers (Yearly Return)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

# --- 3. Volatility comparison ---
def plot_volatility():
    df = pd.read_csv(SUMMARY_FILE).dropna(subset=["Volatility"])
    top10_vol = df.sort_values("Volatility", ascending=False).head(10)
    plt.figure(figsize=(10, 5))
    sns.barplot(x="Ticker", y="Volatility", data=top10_vol, palette="Reds")
    plt.title("Top 10 Most Volatile Stocks")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    print("1️⃣ Plotting stock trend...")
    plot_stock_trend("TCS")        # you can change to SBIN, INFY, etc.

    print("2️⃣ Plotting Top 10 Gainers...")
    plot_top10_gainers()

    print("3️⃣ Plotting Volatility...")
    plot_volatility()
