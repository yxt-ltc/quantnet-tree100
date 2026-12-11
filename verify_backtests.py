"""Verify the staged replay artifacts, not a raw-market execution replay."""
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd


def main():
    root=Path(__file__).resolve().parent/'backtests'
    for r in json.loads((root/'results.json').read_bytes()):
        d=root/r['period']
        for name,wanted in r['artifact_sha256'].items():
            with (d/name).open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=wanted:
                    raise ValueError(f'Artifact differs: {d/name}')
        nav=pd.read_parquet(d/'minute_nav.parquet').set_index('time_utc').nav
        expected=pd.date_range(r['start_utc'],r['end_utc'],freq='min')
        if not nav.index.equals(expected) or nav.iloc[0]!=1:
            raise ValueError('Minute grid or start equity differs')
        fills=pd.read_parquet(d/'fills.parquet')
        funding=pd.read_parquet(d/'funding_receipts.parquet')
        pnl=100*(nav.iloc[-1]-1); dd=100*(nav/nav.cummax()-1).min()
        fee=100*fills.execution_cost.sum()
        np.testing.assert_allclose(fills.execution_cost,0.00075*(fills.quantity*fills.price).abs(),atol=1e-12,rtol=1e-12)
        np.testing.assert_allclose([pnl,dd,fee,100*funding.cost.sum()],
            [r['net_return_pct'],r['max_minute_drawdown_pct'],r['simulated_execution_cost_usdt'],r['simulated_funding_cost_usdt']],rtol=0,atol=1e-9)
        print(f"{r['period']}: return {pnl:+.2f}%, drawdown {dd:.2f}%, artifact and costs verified")


if __name__=='__main__':main()
