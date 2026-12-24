"""
Shared functions for the SWAT+–LSTM post-processor.

Dataset: one CSV with a 'date' column, the input features and the target 'Q_obs' (m3/s).
"""
import random
import numpy as np
import pandas as pd
import torch
import torch.nn as nn

# ----------------------------------------------------------------------------- feature groups
MET = ["precip", "tmax", "tmin", "rhum", "solar", "wind", "pet"]           # meteorology
QSWAT = ["Q_SWAT"]                                                         # SWAT+ simulated discharge
PROC = ["surq", "latq", "gwq", "perc", "et", "sw", "aq_rchrg", "gw_revap", "dep_wt"]  # SWAT+ processes
TARGET = "Q_obs"

# input features of the LSTM post-processor: meteorology + SWAT+ discharge + SWAT+ processes
FEATURES = MET + QSWAT + PROC

# chronological split (target dates)
PERIODS = {
    "train": ("2015-01-01", "2017-12-31"),
    "val": ("2018-01-01", "2018-12-31"),
    "test": ("2019-01-01", "2021-03-31"),
}

# default hyperparameters
HP = dict(lookback=30, hidden=64, layers=1, dropout=0.2, lr=1e-3, batch=64,
          max_epochs=300, patience=30, weight_decay=1e-5)


# ----------------------------------------------------------------------------- metrics
def metrics(sim, obs):
    sim, obs = np.asarray(sim, float), np.asarray(obs, float)
    ok = ~np.isnan(obs) & ~np.isnan(sim)
    s, o = sim[ok], obs[ok]
    r = np.corrcoef(s, o)[0, 1]
    kge = 1 - np.sqrt((r - 1) ** 2 + (s.std() / o.std() - 1) ** 2 + (s.mean() / o.mean() - 1) ** 2)
    nse = 1 - ((s - o) ** 2).sum() / ((o - o.mean()) ** 2).sum()
    ls, lo = np.log(np.clip(s, 0, None) + 0.1), np.log(o + 0.1)
    lognse = 1 - ((ls - lo) ** 2).sum() / ((lo - lo.mean()) ** 2).sum()
    pbias = 100 * (o.sum() - s.sum()) / o.sum()   # + = model underestimates
    rmse = np.sqrt(((s - o) ** 2).mean())
    return dict(KGE=kge, NSE=nse, logNSE=lognse, r=r, PBIAS=pbias, RMSE=rmse)


# ----------------------------------------------------------------------------- data
def load(path):
    df = pd.read_csv(path, parse_dates=["date"]).set_index("date")
    return df


def set_seed(seed):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)


class Scaler:
    """z-score scaling fitted on the training period only (no information leak)."""
    def fit(self, x):
        self.mu, self.sd = x.mean(0), x.std(0) + 1e-8
        return self
    def transform(self, x):
        return (x - self.mu) / self.sd
    def inverse(self, x):
        return x * self.sd + self.mu


def make_sequences(df, features, lookback, target_transform="none"):
    """Return X (n, lookback, f), y (n,), dates (n,) for every day that has `lookback` days of history."""
    X = df[features].values.astype(np.float32)
    y = df[TARGET].values.astype(np.float32)
    if target_transform == "log":
        y = np.log1p(y)
    idx = np.arange(lookback - 1, len(df))
    Xs = np.stack([X[i - lookback + 1: i + 1] for i in idx])
    return Xs, y[idx], df.index[idx]


def split(dates, period):
    a, b = PERIODS[period]
    return (dates >= pd.Timestamp(a)) & (dates <= pd.Timestamp(b))


# ----------------------------------------------------------------------------- model
class LSTMRegressor(nn.Module):
    def __init__(self, n_features, hidden=64, layers=1, dropout=0.2):
        super().__init__()
        self.lstm = nn.LSTM(n_features, hidden, num_layers=layers, batch_first=True,
                            dropout=dropout if layers > 1 else 0.0)
        self.drop = nn.Dropout(dropout)
        self.head = nn.Linear(hidden, 1)

    def forward(self, x):
        out, _ = self.lstm(x)
        return self.head(self.drop(out[:, -1, :])).squeeze(-1)


def prepare(df, features, hp, target_transform="none"):
    """Sequences + scaling fitted on the training period. Returns a dict with tensors and scalers."""
    X, y, dates = make_sequences(df, features, hp["lookback"], target_transform)
    tr, va, te = split(dates, "train"), split(dates, "val"), split(dates, "test")
    n, L, f = X.shape
    xs = Scaler().fit(X[tr].reshape(-1, f))
    ys = Scaler().fit(y[tr])
    Xn = xs.transform(X.reshape(-1, f)).reshape(n, L, f).astype(np.float32)
    yn = ys.transform(y).astype(np.float32)
    return dict(X=torch.tensor(Xn), y=torch.tensor(yn), dates=dates, masks=dict(train=tr, val=va, test=te),
                xs=xs, ys=ys, features=features, transform=target_transform)


def to_discharge(pred_n, data):
    p = data["ys"].inverse(pred_n)
    if data["transform"] == "log":
        p = np.expm1(p)
    return np.clip(p, 0, None)


def predict(model, X):
    model.eval()
    with torch.no_grad():
        return model(X).numpy()


def train_one(data, hp, seed, verbose=False):
    """Train with Adam + MSE; early stopping on validation NSE; returns the best model."""
    set_seed(seed)
    m = data["masks"]
    Xtr, ytr = data["X"][m["train"]], data["y"][m["train"]]
    Xva = data["X"][m["val"]]
    obs_va = to_discharge(data["y"][m["val"]].numpy(), data)
    model = LSTMRegressor(Xtr.shape[2], hp["hidden"], hp["layers"], hp["dropout"])
    opt = torch.optim.Adam(model.parameters(), lr=hp["lr"], weight_decay=hp["weight_decay"])
    lossf = nn.MSELoss()
    best, best_state, wait = -np.inf, None, 0
    g = torch.Generator().manual_seed(seed)
    for ep in range(hp["max_epochs"]):
        model.train()
        perm = torch.randperm(len(Xtr), generator=g)
        for i in range(0, len(Xtr), hp["batch"]):
            b = perm[i: i + hp["batch"]]
            opt.zero_grad()
            loss = lossf(model(Xtr[b]), ytr[b])
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
        nse_va = metrics(to_discharge(predict(model, Xva), data), obs_va)["NSE"]
        if nse_va > best:
            best, wait = nse_va, 0
            best_state = {k: v.clone() for k, v in model.state_dict().items()}
        else:
            wait += 1
            if wait >= hp["patience"]:
                break
        if verbose and ep % 20 == 0:
            print(f"  epoch {ep:3d}  val NSE {nse_va:.3f}")
    model.load_state_dict(best_state)
    return model, ep + 1, best


def evaluate(model, data):
    p = to_discharge(predict(model, data["X"]), data)
    obs = to_discharge(data["y"].numpy(), data)
    res = {k: metrics(p[v], obs[v]) for k, v in data["masks"].items()}
    return p, res
