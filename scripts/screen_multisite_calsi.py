"""
Screen a SWAT+ Toolbox multi-site CALSI run.

Toolbox 3.2.0 wrote one '<Channel N> Daily River Flow Simulations.csv' per gauge. With parallel
processes some rows were empty or inconsistent between files (a nested upstream gauge simulated
higher than its downstream gauge, or values ~1e23). This script recomputes KGE per gauge,
flags physically inconsistent rows and ranks the rest by a weighted KGE.

Usage:
  python screen_multisite_calsi.py <toolbox_scenario_dir> <obs_csv> <out_csv>
"""
import sys, os
import numpy as np
import pandas as pd

SITES = {"P.1": 95, "P.67": 38, "P.73": 167}      # gauge -> channel
WEIGHTS = {"P.1": 0.5, "P.73": 0.3, "P.67": 0.2}
NESTED = [("P.67", "P.1")]                          # (upstream, downstream) pairs
NPAR = 11


def kge(s, o):
    ok = o.notna()
    s, o = s[ok], o[ok]
    r = np.corrcoef(s, o)[0, 1]
    return 1 - np.sqrt((r - 1) ** 2 + (s.std() / o.std() - 1) ** 2 + (s.mean() / o.mean() - 1) ** 2)


def main(scen, obs_csv, out_csv):
    obs = pd.read_csv(obs_csv, index_col=0, parse_dates=True)
    sims, pars = {}, None
    for g, c in SITES.items():
        df = pd.read_csv(os.path.join(scen, f"Channel {c} Daily River Flow Simulations.csv"))
        df = df.dropna(subset=[df.columns[0]])
        q = df.iloc[:, NPAR + 1:].astype(float).T
        q.index = pd.to_datetime(q.index, format="%m/%d/%Y %I:%M:%S %p")
        sims[g] = q
        if pars is None:
            pars = df.iloc[:, :NPAR].copy()
            pars.columns = [x.split(" (")[0] for x in pars.columns]
    for g, q in sims.items():
        o = obs[g].reindex(q.index)
        pars[f"KGE_{g}"] = [kge(q[i], o) for i in q.columns]
        pars[f"mean_{g}"] = q.mean().values
    pars["consistent"] = True
    for up, dn in NESTED:
        pars["consistent"] &= pars[f"mean_{up}"] < pars[f"mean_{dn}"]
    pars["consistent"] &= pars[[f"mean_{g}" for g in SITES]].max(axis=1) < 1e4
    pars["wKGE"] = sum(w * pars[f"KGE_{g}"] for g, w in WEIGHTS.items())
    pars.to_csv(out_csv, index=False)
    print(pars[pars.consistent].sort_values("wKGE", ascending=False).head(10).round(3).to_string())


if __name__ == "__main__":
    main(*sys.argv[1:4])
