import time, sys, itertools, json
import torch, pandas as pd, numpy as np
from lstm_common import *
torch.set_num_threads(2)
df = load("data.csv")
rows = []
for tt, L in itertools.product(["none", "log"], [15, 30, 60]):
    hp = dict(HP, lookback=L)
    d = prepare(df, FEATURES, hp, tt)
    for seed in (1, 2):
        t = time.time(); m, ep, best = train_one(d, hp, seed)
        rows.append(dict(transform=tt, lookback=L, seed=seed, epochs=ep, valNSE=best, sec=round(time.time()-t)))
        print(rows[-1], flush=True)
r = pd.DataFrame(rows); print(r.groupby(["transform","lookback"]).valNSE.mean().round(3))
r.to_csv("tuning_lookback_transform.csv", index=False)
