import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# 1. Define the two stocks (The "Pair")
TICKER_1 = "V"   # Visa
TICKER_2 = "MA"  # Mastercard

def download_data():
    """Download historical closing prices for both stocks"""
    print(f"Downloading data for {TICKER_1} and {TICKER_2}...")
    # Download separately to avoid yfinance multi-index column issues
    df1 = yf.download(TICKER_1, start="2023-01-01", end="2026-06-01")['Close']
    df2 = yf.download(TICKER_2, start="2023-01-01", end="2026-06-01")['Close']
    
    # Combine into one DataFrame and drop missing values
    df = pd.concat([df1, df2], axis=1).dropna()
    df.columns = [TICKER_1, TICKER_2]
    return df

def calculate_spread_and_signals(df):
    """Calculate the price spread, Z-score, and trading signals"""
    print("Calculating hedge ratio and spread...")
    
    # Use simple linear regression to find the hedge ratio
    # This tells us how many shares of MA equal one share of V
    hedge_ratio = np.polyfit(df[TICKER_2], df[TICKER_1], 1)[0]
    
    # Calculate the spread (Price of V minus Hedge Ratio * Price of MA)
    df['Spread'] = df[TICKER_1] - (hedge_ratio * df[TICKER_2])
    
    # Calculate the rolling Z-Score (using a 30-day window)
    # Z-score measures how many standard deviations the spread is from its mean
    rolling_mean = df['Spread'].rolling(window=30).mean()
    rolling_std = df['Spread'].rolling(window=30).std()
    df['Z_Score'] = (df['Spread'] - rolling_mean) / rolling_std
    
    # Generate Trading Signals based on Z-Score
    # If Z-Score > 2, Spread is too high -> Short V, Long MA
    # If Z-Score < -2, Spread is too low -> Long V, Short MA
    df['Signal'] = 0
    df.loc[df['Z_Score'] > 2, 'Signal'] = -1  # Short signal
    df.loc[df['Z_Score'] < -2, 'Signal'] = 1   # Long signal
    
    return df, hedge_ratio

def plot_results(df, hedge_ratio):
    """Generate a professional chart showing the prices, spread, and signals"""
    print("Generating trading signal chart...")
    
    fig, axs = plt.subplots(3, 1, figsize=(12, 14), sharex=True)
    
    # Plot 1: Stock Prices
    axs[0].plot(df.index, df[TICKER_1], label=TICKER_1, color='blue')
    axs[0].plot(df.index, df[TICKER_2], label=TICKER_2, color='orange')
    axs[0].set_title(f'Historical Prices: {TICKER_1} vs {TICKER_2}')
    axs[0].set_ylabel('Price (USD)')
    axs[0].legend()
    axs[0].grid(True, alpha=0.3)
    
    # Plot 2: The Spread
    axs[1].plot(df.index, df['Spread'], label='Price Spread', color='purple')
    axs[1].set_title(f'Price Spread ({TICKER_1} - {hedge_ratio:.2f} * {TICKER_2})')
    axs[1].set_ylabel('Spread Value')
    axs[1].legend()
    axs[1].grid(True, alpha=0.3)
    
    # Plot 3: Z-Score with Buy/Sell Signals
    axs[2].plot(df.index, df['Z_Score'], label='Z-Score (30-day)', color='black')
    axs[2].axhline(2, color='red', linestyle='--', label='Short Threshold (+2)')
    axs[2].axhline(-2, color='green', linestyle='--', label='Long Threshold (-2)')
    axs[2].axhline(0, color='gray', linestyle='-', alpha=0.5)
    
    # Mark the actual signals on the chart
    buy_signals = df[df['Signal'] == 1]
    sell_signals = df[df['Signal'] == -1]
    axs[2].scatter(buy_signals.index, buy_signals['Z_Score'], marker='^', color='green', s=100, label='Buy Signal', zorder=5)
    axs[2].scatter(sell_signals.index, sell_signals['Z_Score'], marker='v', color='red', s=100, label='Sell Signal', zorder=5)
    
    axs[2].set_title('Z-Score and Trading Signals')
    axs[2].set_ylabel('Z-Score')
    axs[2].set_xlabel('Date')
    axs[2].legend()
    axs[2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('pairs_trading_signals.png', dpi=300, bbox_inches='tight')
    print("Chart saved as 'pairs_trading_signals.png'")

def main():
    print("="*50)
    print("PAIRS TRADING SIGNAL GENERATOR")
    print("Statistical Arbitrage Strategy")
    print("="*50)
    
    df = download_data()
    df, hedge_ratio = calculate_spread_and_signals(df)
    plot_results(df, hedge_ratio)
    
    # Print the most recent signal
    latest_signal = df['Signal'].iloc[-1]
    latest_z = df['Z_Score'].iloc[-1]
    print(f"\nCurrent Z-Score: {latest_z:.2f}")
    if latest_signal == 1:
        print("CURRENT SIGNAL: LONG (Buy V, Sell MA)")
    elif latest_signal == -1:
        print("CURRENT SIGNAL: SHORT (Sell V, Buy MA)")
    else:
        print("CURRENT SIGNAL: NEUTRAL (Hold / Wait)")
    print("="*50)

if __name__ == "__main__":
    main()