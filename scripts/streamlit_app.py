# scripts/streamlit_app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

st.set_page_config(page_title="Data-Driven Stock Analysis", layout="wide")

sns.set(style="whitegrid")

MASTER_FILE = Path("./master_all_symbols.csv")
SUMMARY_FILE = Path("./summary_metrics_by_symbol.csv")

@st.cache_data
def load_data():
    master = pd.read_csv(MASTER_FILE)
    summary = pd.read_csv(SUMMARY_FILE)
    master["Date"] = pd.to_datetime(master["Date"])
    return master, summary

master_df, summary_df = load_data()

st.title("📈 Data-Driven Stock Analysis Dashboard")
st.markdown("Explore stock performance, volatility, and trends interactively!")

# Sidebar filters
st.sidebar.header("Filters")
tickers = sorted(master_df["Ticker"].unique())
selected_ticker = st.sidebar.selectbox("Select Stock", tickers)

# --- 1️⃣ Stock Price Trend ---
st.subheader(f"{selected_ticker} - Price Trend")
ticker_df = master_df[master_df["Ticker"] == selected_ticker]

fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(ticker_df["Date"], ticker_df["Close"], label=f"{selected_ticker} Close Price", color="blue")
ax.set_xlabel("Date")
ax.set_ylabel("Price (INR)")
ax.legend()
st.pyplot(fig)

# --- 2️⃣ Top 10 Gainers ---
st.subheader("🏆 Top 10 Gainers")
top10 = summary_df.sort_values("Yearly_Return", ascending=False).head(10)
fig, ax = plt.subplots(figsize=(8, 4))
sns.barplot(x="Ticker", y="Yearly_Return", data=top10, palette="Greens_r", ax=ax)
ax.set_title("Top 10 Stocks by Yearly Return")
ax.set_xticklabels(ax.get_xticklabels(), rotation=45)
st.pyplot(fig)

# --- 3️⃣ Top 10 Most Volatile Stocks ---
st.subheader("⚡ Top 10 Most Volatile Stocks")
top10_vol = summary_df.sort_values("Volatility", ascending=False).head(10)
fig, ax = plt.subplots(figsize=(8, 4))
sns.barplot(x="Ticker", y="Volatility", data=top10_vol, palette="Reds", ax=ax)
ax.set_title("Top 10 Volatile Stocks")
ax.set_xticklabels(ax.get_xticklabels(), rotation=45)
st.pyplot(fig)

st.markdown("---")
st.caption("📊 Built with Streamlit | Data-Driven Stock Analysis Project")
