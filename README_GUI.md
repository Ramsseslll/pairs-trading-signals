# Local GUI — pairs-trading-signals

The GUI launches from your terminal and runs the same Python calculation engine as the CLI. The browser is a **local view**, not a hosted service; the code retains its command-line entrypoint and does not need a Github login.

## Quick start (Python 3.11+ recommended)

From the repository root in **Windows PowerShell**:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-gui.txt
.\.venv\Scripts\python.exe gui_app.py
```

On **macOS/Linux**, from the repository root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -r requirements-gui.txt
.venv/bin/python gui_app.py
```

In the browser, open `http://127.0.0.1:7860` if it does not open automatically. Click **Run analysis**, inspect engine status, view available charts/tables, and use **Downloads**. The GUI displays the engine's actual stdout/stderr and reports non-zero exit codes. Stop the local server with **Ctrl+C** in the terminal.

> Some systems may require `python` instead of `py -3` in PowerShell. If `.venv` is already set up, activate it or use its Python interpreter directly. `start_gui.bat` and `start_gui.sh` are convenience launchers and do not install dependencies.

## Terminal mode (no GUI)

```bash
python pairs_trading_signals.py --ticker1 V --ticker2 MA
```

## Verification

```bash
python -m unittest discover -s gui_tests -v
python -m unittest discover -s tests -v
```

## Scope and dependencies

Signals are research indicators only: no formal cointegration test, no trades, no profit or performance backtest. Internet access required for data.

Displayed data only reflect what the engine actually generated; downloadables may include original reference files.

The interface binds to `127.0.0.1`, never starts with a public share URL, and uses fixed reviewed Python entrypoints (not an arbitrary shell). External price services and large model weights may be required for some engines. Files and modules are provided for research, education and transparent audit, not live investment instructions.
