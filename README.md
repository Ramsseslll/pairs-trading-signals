# Pairs Trading | Lagged Rolling Spread Signals

Statistical mean-reversion research for two assets such as Visa and Mastercard, with lagged rolling hedge-ratio estimation and threshold signals.

![Rolling spread-signal visualization (reference snapshot; regenerate locally).](pairs_trading_signals.png)

*Rolling spread-signal visualization (reference snapshot; regenerate locally).*

## Quick start (GUI from terminal)

Requires **Python 3.11+** and access to any external data/model assets used by the engine.

```bash
python -m pip install -r requirements.txt -r requirements-gui.txt
python gui_app.py
```

> Run the install/GUI commands with the **virtual environment's interpreter**. On Windows PowerShell, use `.\.venv\Scripts\python.exe`; on macOS/Linux, use `.venv/bin/python`. Full instructions: [README_GUI.md](README_GUI.md).

The browser dashboard runs **locally at `http://127.0.0.1:7860`**, shows calculation logs, charts, available tables and report downloads. It does not publish an application or place trades. Stop with `Ctrl+C`.

## Engine — terminal-only

```bash
python pairs_trading_signals.py --ticker1 V --ticker2 MA
```

## Methodology

A rolling OLS hedge ratio is estimated from **prior** dates only; the rolling normalization likewise excludes the current observation. This avoids leaking later prices into earlier signals. Signals indicate spread deviations, not booked trades.

## Generated outputs

`pairs_signal_history.csv`, `pairs_signal_summary.csv`, `pairs_trading_signals.png`, `reports/pairs_summary.md`

## Quality improvements in this update

Removed full-sample beta lookahead, made signal threshold and windows configurable, added signal CSV and offline adversarial tests, and corrected the prior README cointegration and trading claims.

## Validation

```bash
python -m unittest discover -s tests -v
python -m unittest discover -s gui_tests -v
```

`tests/` includes offline unit tests (where provided). These do not replace testing against a real market-data feed, real broker, or verifying full academic causal claims. See [release-quality notes](docs/release_quality.md).

## Limitations and data provenance

Correlation alone does not establish cointegration. Formal cointegration tests, transaction costs, dividends, hedge rebalancing, out-of-sample backtest and net P&L are NOT included; no profitability claim should be inferred. No broker execution.

Project files from the original GitHub repository remain in place. Apply this update **as a merge**, not as a folder replacement. The output filenames may overwrite earlier chart snapshots after successful analysis.

## Automation

The quality CI runs deterministic offline tests. The scheduled scan, if installed, uses GitHub Actions **artifacts only** and does not commit broker state or logs back to public GitHub. Schedule times are not guaranteed market-close execution and upstream data availability can vary.

## Usage

Educational and reproducibility purposes only. This is not a recommendation to trade or a certified production system.
