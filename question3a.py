# pip install pandas
# pip install yfinance

# Import libraries
import pandas as pd
import yfinance as yf

# Get stock ticker data
stock = ["4707.kl", "5211.kl", "6012.kl", "1066.kl", "5347.kl"]
stock_name = {
    "4707.kl": "Nestle",
    "5211.kl": "Sunway",
    "6012.kl": "Maxis",
    "1066.kl": "RHB",
    "5347.kl": "Tenaga",
}

# Collect one-month historical data for each stock (May 2026)
initial_date = "2026-05-01"
final_date = "2026-06-01"

data_dict = {}
for s in stock:
    data = yf.download(s,start=initial_date,end=final_date,progress=False)

    if not data.empty:
        if "Close" in data.columns:
            data_dict[stock_name[s]] = data["Close"].squeeze()

# Create a DataFrame from the collected data 
df_hist = pd.DataFrame(data_dict)

# Create a User-defined function to calculate parameters
investment_amount = 1000

def analyse_stock(series, investment):
    clean_series = series.dropna()

    yesterday_closeprice = clean_series.iloc[-2]
    today_closeprice = clean_series.iloc[-1]
    daily_return = today_closeprice - yesterday_closeprice
    numbershares_purchased = investment // yesterday_closeprice
    estimated_total_return = numbershares_purchased * daily_return
    return_percentage = (estimated_total_return / investment) * 100

    return {
        "Yesterday Close (RM)": round(yesterday_closeprice, 2),
        "Today Close (RM)": round(today_closeprice, 2),
        "Daily Return (RM)": round(daily_return, 2),
        "Shares Purchased": int(numbershares_purchased),
        "Estimated Total Return (RM)": round(estimated_total_return, 2),
        "Return Percentage (%)": round(return_percentage, 2),
    }


# Build a portfolio results list to store the analysis results for each stock
portfolio_results = []
for name, series in df_hist.items():
    metrics = analyse_stock(series, investment_amount)
    metrics["Ticker"] = name  # Inject stock name to avoid blank rows
    portfolio_results.append(metrics)

# Create Master DataFrame and organize columns
df_portfolio = pd.DataFrame(portfolio_results)
df_portfolio = df_portfolio[
    [
        "Ticker",
        "Yesterday Close (RM)",
        "Today Close (RM)",
        "Daily Return (RM)",
        "Shares Purchased",
        "Estimated Total Return (RM)",
        "Return Percentage (%)",
    ]
]

# Add Pandas slicing to show only key summary columns
df_portsummary = df_portfolio[["Ticker", "Yesterday Close (RM)", "Today Close (RM)", 
                           "Estimated Total Return (RM)", "Return Percentage (%)"]]

# Create performance categories based on return percentage
def classify_performance(return_pct):
    if return_pct < 0:
        return "Negative Return"
    elif return_pct <= 2:
        return "Moderate Return"
    else:
        return "High Return"

# Create a new column for performance category
df_portfolio["Performance Category"] = df_portfolio[
    "Return Percentage (%)"
].apply(classify_performance)

# Use groupby() to calculate the average Estimated Total Return for each category
groupby_analysis = df_portfolio.groupby("Performance Category")[["Estimated Total Return (RM)"]].mean().reset_index()

# Rename columns for clean presentation
groupby_analysis.columns = ["Performance Category", "Avg Estimated Total Return (RM)"]

# Create closing price trend line chart for all stocks
import matplotlib.pyplot as plt

plt.figure(figsize=(10, 6))

for stock in df_hist.columns:
    plt.plot(df_hist.index,
             df_hist[stock],
             marker='o',
             label=stock)

plt.title("Closing Price Trend of Selected Bursa Malaysia Stocks")
plt.xlabel("Date")
plt.ylabel("Closing Price (RM)")
plt.legend(title="Stocks")
plt.grid(True)
plt.show()