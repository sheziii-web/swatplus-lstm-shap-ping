"""
Daily and monthly performance (KGE, NSE, logNSE, r, PBIAS) of simulated vs observed flow.

Usage:
  python evaluate_gauges.py <sim_csv> <obs_csv> <out_csv>
  sim_csv : date index + one column per channel gis_id (m3/s)
  obs_csv : date index + one column per gauge (m3/s)
Edit GAUGES and PERIODS below for your basin.
"""
import sys
import numpy as np
import pandas as pd

GAUGES = {"P.1": "95", "P.67": "38", "P.73": "167", "P.14A": "175"}
PERIODS = {"calibration": ("2016-01-01", "2018-12-31"), "validation": ("2019-01-01", "2021-03-31")}


def metrics(sim, obs):
    ok = obs.notna() & sim.notna()
    s, o = sim[ok], obs[ok]
    if len(o) < 30:
        return None
    r = np.corrcoef(s, o)[0, 1]
    kge = 1 - np.sqrt((r - 1) ** 2 + (s.std() / o.std() - 1) ** 2 + (s.mean() / o.mean() - 1) ** 2)
    nse = 1 - ((s - o) ** 2).sum() / ((o - o.mean()) ** 2).sum()
    ls, lo = np.log(s + 0.1), np.log(o + 0.1)
    lognse = 1 - ((ls - lo) ** 2).sum() / ((lo - lo.mean()) ** 2).sum()
    pbias = 100 * (o.sum() - s.sum()) / o.sum()  # SWAT-CUP sign: + = underestimation
    return dict(n=len(o), obs_mean=o.mean(), sim_mean=s.mean(), KGE=kge, NSE=nse, logNSE=lognse, r=r, PBIAS=pbias)


def main(sim_csv, obs_csv, out_csv):
    sim = pd.read_csv(sim_csv, index_col=0, parse_dates=True)
    obs = pd.read_csv(obs_csv, index_col=0, parse_dates=True)
    rows = []
    for g, c in GAUGES.items():
        for p, (a, b) in PERIODS.items():
            s, o = sim[c][a:b], obs[g][a:b]
            for step in ("daily", "monthly"):
                if step == "monthly":
                    keep = o.notna()
                    s, o = s[keep].resample("ME").mean(), o.resample("ME").mean()
                m = metrics(s, o)
                if m:
                    rows.append(dict(gauge=g, period=p, timestep=step, **m))
    out = pd.DataFrame(rows).round(3)
    out.to_csv(out_csv, index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])
