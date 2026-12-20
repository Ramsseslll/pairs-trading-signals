"""Research-only pairs spread and rolling Z-score signal scanner.

Hedge ratios use lagged rolling data, not a look-ahead full-sample regression.
The script does not prove cointegration, backtest returns, or place orders.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
from datetime import date, timedelta
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
TICKER_1='V'
TICKER_2='MA'


def clean_pair(frame: pd.DataFrame, ticker1: str, ticker2: str, min_rows: int = 121) -> pd.DataFrame:
    if ticker1==ticker2:
        raise ValueError('Pair tickers must be different')
    if not {ticker1,ticker2}.issubset(frame):
        raise ValueError('Pair closing-price columns are missing')
    prices=frame[[ticker1,ticker2]].apply(pd.to_numeric,errors='coerce')
    prices=prices.replace([np.inf,-np.inf],np.nan).dropna().sort_index()
    if len(prices)<min_rows or (prices<=0).any().any():
        raise ValueError(f'At least {min_rows} valid overlapping sessions with positive prices are needed')
    if not prices.index.is_unique:
        raise ValueError('Duplicate session dates')
    return prices


def download_data(ticker1: str, ticker2: str, start: str, end: str) -> pd.DataFrame:
    if ticker1==ticker2 or not all(re.fullmatch(r'[A-Za-z0-9^._=-]{1,14}',t) for t in (ticker1,ticker2)):
        raise ValueError('Use two different valid ticker symbols')
    if date.fromisoformat(start)>=date.fromisoformat(end):
        raise ValueError('Start date must be before end date (exclusive)')
    import yfinance as yf
    rows=[]
    for t in (ticker1,ticker2):
        print(f'Downloading adjusted daily closes for {t}...')
        frame=yf.Ticker(t).history(start=start,end=end,auto_adjust=True)
        if frame.empty or 'Close' not in frame:
            raise ValueError(f'Missing adjusted close history for {t}')
        series=pd.to_numeric(frame['Close'],errors='coerce').rename(t)
        series.index=pd.to_datetime(series.index).tz_localize(None).normalize()
        rows.append(series)
    return clean_pair(pd.concat(rows,axis=1,join='inner'),ticker1,ticker2)


def calculate_spread_and_signals(frame: pd.DataFrame, ticker1: str = TICKER_1, ticker2: str = TICKER_2,
                                 beta_window: int = 90, z_window: int = 30, threshold: float = 2.0):
    """Use data through *t-1* for the hedge regression and spread reference.

    A signal at date t uses the closing price at t; it is only observable
    after that close. The module does not simulate next-session execution.
    """
    if not (20<=beta_window<=1000 and 5<=z_window<=252):
        raise ValueError('Hedge window must be 20–1000 and Z window 5–252')
    if not (math.isfinite(threshold) and 0.1<=threshold<=10):
        raise ValueError('Signal threshold must be finite and between 0.1 and 10')
    result=clean_pair(frame,ticker1,ticker2,beta_window+z_window+3)
    lagged=result[[ticker1,ticker2]].shift(1)
    x=lagged[ticker2]
    y=lagged[ticker1]
    covariance=y.rolling(beta_window).cov(x)
    xvar=x.rolling(beta_window).var()
    beta=(covariance/xvar.where(xvar>1e-14)).replace([np.inf,-np.inf],np.nan)
    intercept=y.rolling(beta_window).mean()-beta*x.rolling(beta_window).mean()
    result['HedgeRatio']=beta
    result['RegressionIntercept']=intercept
    result['Spread']=result[ticker1]-beta*result[ticker2]-intercept
    # Ex ante spread normalizer: only residuals observed before today.
    normalizer=result['Spread'].shift(1)
    center=normalizer.rolling(z_window).mean()
    dispersion=normalizer.rolling(z_window).std()
    result['Z_Score']=((result['Spread']-center)/dispersion.where(dispersion>1e-12))
    result['Signal']=0
    result.loc[result['Z_Score']>threshold,'Signal']=-1  # Short first ticker, long hedge of second
    result.loc[result['Z_Score']<-threshold,'Signal']=1   # Long first ticker, short hedge of second
    if result['Z_Score'].dropna().empty:
        raise ValueError('Cannot estimate a valid Z-score from this sample; check price variance and date range')
    return result,float(result['HedgeRatio'].dropna().iloc[-1])


def plot_results(df: pd.DataFrame, hedge_ratio: float, ticker1: str = TICKER_1,
                 ticker2: str = TICKER_2, threshold: float = 2.0,
                 output: Path = ROOT/'pairs_trading_signals.png'):
    fig,axes=plt.subplots(3,1,figsize=(12,11),sharex=True)
    axes[0].plot(df.index,df[ticker1],label=ticker1)
    axes[0].plot(df.index,df[ticker2],label=ticker2)
    axes[0].set_ylabel('Adjusted price (USD)');axes[0].legend();axes[0].grid(alpha=.2)
    axes[1].plot(df.index,df['Spread'],label='Rolling lagged OLS residual')
    axes[1].set_ylabel('Spread (USD)');axes[1].legend();axes[1].grid(alpha=.2)
    axes[2].plot(df.index,df['Z_Score'],label='Lagged-normalized spread Z-score')
    for value,style,label in ((threshold,'--','Short spread threshold'),(-threshold,'--','Long spread threshold'),(0,':','Zero')):
        axes[2].axhline(value,ls=style,lw=1,label=label)
    for signal,marker,meaning in ((1,'^','Long spread'),(-1,'v','Short spread')):
        sub=df[df['Signal']==signal]
        if not sub.empty:axes[2].scatter(sub.index,sub['Z_Score'],marker=marker,s=25,label=meaning)
    axes[2].set(xlabel='Session',ylabel='Z-score',title='Research signals (not executed trades)')
    axes[2].legend(ncol=2);axes[2].grid(alpha=.2)
    fig.suptitle(f'{ticker1} / {ticker2} rolling relative-price analysis\nLatest hedge ratio: {hedge_ratio:.3f}',fontsize=14)
    fig.tight_layout();fig.savefig(output,dpi=180,bbox_inches='tight');plt.close(fig)


def save_outputs(df: pd.DataFrame,beta: float,ticker1: str,ticker2: str,
                 threshold: float,root: Path = ROOT):
    cols=[ticker1,ticker2,'HedgeRatio','RegressionIntercept','Spread','Z_Score','Signal']
    df[cols].rename_axis('Date').to_csv(root/'pairs_signal_history.csv',float_format='%.6f')
    last=df.iloc[-1]
    state={1:'LONG first / SHORT hedge',-1:'SHORT first / LONG hedge',0:'NEUTRAL'}[int(last['Signal'])]
    with (root/'pairs_signal_summary.csv').open('w',newline='',encoding='utf-8') as fp:
        wr=csv.writer(fp);wr.writerow(['Date','Ticker1','Ticker2','HedgeRatio','ZScore','Signal','Interpretation','Threshold'])
        wr.writerow([df.index[-1].date().isoformat(),ticker1,ticker2,
                     f'{beta:.6f}',f"{last['Z_Score']:.4f}",int(last['Signal']),state,threshold])
    reports=root/'reports';reports.mkdir(exist_ok=True)
    (reports/'pairs_summary.md').write_text(
        f'# Pairs signal research | {ticker1} / {ticker2}\n\n'
        f"**Latest session:** {df.index[-1].date()}. **Hedge ratio:** {beta:.3f}. "
        f"**Z-score:** {last['Z_Score']:.2f}. **Signal:** {state}.\n\n"
        '- The OLS hedge ratio and intercept at *t* are estimated from prior price sessions only.\n'
        '- Spread normalization also uses prior observations (shifted rolling mean and standard deviation).\n'
        '- Signals are observed at the closing price; any hypothetical execution would occur subsequently.\n'
        '- **No Engle–Granger test, stationary-spread proof, transaction-cost simulation, or backtest is performed.**\n'
        '- Correlation or a large Z-score alone does not establish tradable arbitrage.\n',encoding='utf-8')


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ticker1',default=TICKER_1)
    parser.add_argument('--ticker2',default=TICKER_2)
    parser.add_argument('--start',default='2023-01-01')
    parser.add_argument('--end',default=(date.today()+timedelta(days=1)).isoformat())
    parser.add_argument('--beta-window',type=int,default=90)
    parser.add_argument('--z-window',type=int,default=30)
    parser.add_argument('--threshold',type=float,default=2.0)
    args=parser.parse_args(argv)
    try:
        df=download_data(args.ticker1,args.ticker2,args.start,args.end)
        df,beta=calculate_spread_and_signals(df,args.ticker1,args.ticker2,
                                             args.beta_window,args.z_window,args.threshold)
        plot_results(df,beta,args.ticker1,args.ticker2,args.threshold)
        save_outputs(df,beta,args.ticker1,args.ticker2,args.threshold)
    except (ValueError,KeyError) as exc:
        parser.error(str(exc))
    print(f"Pairs scan complete: {args.ticker1}/{args.ticker2}, latest Z={df['Z_Score'].iloc[-1]:.2f}, signal={int(df['Signal'].iloc[-1])}")
    print('Outputs: pairs_signal_history.csv, pairs_signal_summary.csv, pairs_trading_signals.png')


if __name__=='__main__':
    main()
