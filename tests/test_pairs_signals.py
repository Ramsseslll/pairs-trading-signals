import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from pairs_trading_signals import calculate_spread_and_signals,save_outputs,plot_results

class PairsMathTests(unittest.TestCase):
    @staticmethod
    def sample(n=260):
        dates=pd.bdate_range('2025-01-01',periods=n)
        seq=np.arange(n)
        x=60+seq*.08+np.sin(seq*.12)*3
        y=1.6*x+0.6*np.cos(seq*.29)
        return pd.DataFrame({'V':y,'MA':x},index=dates)

    def test_signals_have_finite_lagged_zscore(self):
        results,beta=calculate_spread_and_signals(self.sample(),beta_window=90,z_window=30)
        self.assertTrue(np.isfinite(beta))
        self.assertTrue(np.isfinite(results.Z_Score.iloc[-1]))
        self.assertTrue(set(results.Signal.unique()) <= {-1,0,1})

    def test_future_data_cannot_rewrite_past_signal(self):
        base=self.sample(260)
        earlier,beta=calculate_spread_and_signals(base)
        last=base.iloc[-1].copy()
        extended=pd.concat([base,pd.DataFrame({'V':[last['V']*4],'MA':[last['MA']]},
                                                   index=[base.index[-1]+pd.offsets.BDay(1)])])
        later,_=calculate_spread_and_signals(extended)
        for col in ('HedgeRatio','Spread','Z_Score','Signal'):
            pd.testing.assert_series_equal(earlier[col],later[col].iloc[:-1],check_names=True,check_freq=False)

    def test_short_sample_and_invalid_threshold_fail(self):
        with self.assertRaises(ValueError): calculate_spread_and_signals(self.sample(30))
        with self.assertRaises(ValueError): calculate_spread_and_signals(self.sample(),threshold=-2)

    def test_outputs_reflect_engine_results(self):
        df,beta=calculate_spread_and_signals(self.sample())
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            save_outputs(df,beta,'V','MA',2.0,root)
            plot_results(df,beta,output=root/'pairs_trading_signals.png')
            with (root/'pairs_signal_summary.csv').open() as fp:
                rows=list(csv.DictReader(fp))
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0]['Ticker1'],'V')
            self.assertTrue((root/'pairs_trading_signals.png').is_file())

if __name__=='__main__': unittest.main()
