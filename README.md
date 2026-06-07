# Statistical Arbitrage: Automated Pairs Trading Signal Generator

A quantitative trading pipeline that identifies mean-reversion opportunities between highly correlated assets using Statistical Arbitrage (Pairs Trading).

![Pairs Trading Signals](pairs_trading_signals.png)

## Overview
In highly efficient markets (like the 2026 digital payments sector), finding two fundamentally linked companies (e.g., Visa and Mastercard) allows us to trade the *spread* between their prices rather than the directional movement of the market. 

This script automatically calculates the historical hedge ratio, monitors the price spread, and generates actionable Buy/Sell signals when the spread deviates significantly from its historical mean.

## The Strategy (How it Works)
1. **Cointegration:** We select two assets that move together over time.
2. **Hedge Ratio:** We use linear regression to determine how many shares of Stock B are needed to hedge one share of Stock A.
3. **The Spread:** We calculate the difference between Stock A and the hedged Stock B.
4. **Z-Score:** We calculate a 30-day rolling Z-Score of the spread.
5. **Signals:** 
   - If the Z-Score > +2, the spread is unusually high. **Signal: Short Stock A, Long Stock B.**
   - If the Z-Score < -2, the spread is unusually low. **Signal: Long Stock A, Short Stock B.**
   - When the Z-Score reverts to 0, we close the position for a profit.

## Why This Matters in 2026
As broad market beta becomes harder to capture, "market-neutral" strategies like pairs trading are essential for modern portfolios. This strategy is theoretically immune to broad market crashes because we are simultaneously long and short the same sector.

## How to Run Locally
1. Clone this repository: `git clone <repo_url>`
2. Install dependencies: `pip install -r requirements.txt`
3. Run the script: `python pairs_trading_signals.py`
4. View the generated `pairs_trading_signals.png` chart.

## Automation
This pipeline runs automatically every Friday at 6:00 PM UTC via GitHub Actions, ensuring the trading signals are always based on the most recent market close data.

*Disclaimer: This is an educational quantitative finance project and does not constitute financial advice.*