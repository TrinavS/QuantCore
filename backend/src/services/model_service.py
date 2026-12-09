"""Inference service for the custom PyTorch stock-return model.

The service loads the artifact produced by ``backend/notebooks/model.ipynb``
(``torch_stock_model.pt``) and predicts the 5-day forward log return for the
latest available row of each ticker.

Usage from a route::

    from ..services.model_service import predict, predict_latest, health

    result = predict_latest()          # predict every ticker in data.csv
    result = predict(raw_dataframe)    # predict a caller-supplied history

The result is a JSON-serialisable dict::

    {
        "as_of": "2026-12-01",
        "count": 34,
        "horizon": 5,
        "skipped_tickers": [],
        "predictions": [
            {"Ticker": "ABB.NS", "Date": "2026-12-01",
             "predicted_return_5d": 0.0123},
            ...
        ],
    }
"""

from __future__ import annotations

import os
import threading
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

HORIZON = 5

FEATURES = [
    "ret_1", "ret_2", "ret_3", "ret_5", "ret_10", "ret_20", "ret_60",
    "gap", "intraday", "range",
    "px_sma5", "px_sma10", "px_sma20", "px_sma50", "px_sma200", "px_z20",
    "rsi", "macd", "macd_hist", "bb_pctb", "bb_width",
    "atr_pct", "adx", "di_diff", "stoch_k", "stoch_d",
    "obv_20", "vol_z20",
    "vola_5", "vola_20", "vola_60", "vola_ratio", "park_20",
]

REQUIRED_COLUMNS = [
    "Ticker", "Date", "Open", "High", "Low", "Close", "Adj_Close", "Volume",
]

_BACKEND_DIR = Path(__file__).resolve().parents[2]
_REPO_ROOT = _BACKEND_DIR.parent
DEFAULT_ARTIFACT = _BACKEND_DIR / "notebooks" / "torch_stock_model.pt"
DEFAULT_DATA = _REPO_ROOT / "data.csv"


# ============================================================
# Model architecture (must match model.ipynb)
# ============================================================
class WideDeepNet(nn.Module):
    def __init__(self, n_features: int, n_tickers: int,
                 emb_dim: int = 8, hidden: int = 256, dropout: float = 0.15):
        super().__init__()
        self.ticker_emb = nn.Embedding(n_tickers, emb_dim)
        in_dim = n_features + emb_dim

        self.wide = nn.Linear(in_dim, 1)
        self.deep = nn.Sequential(
            nn.Linear(in_dim, hidden),
            nn.LayerNorm(hidden),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden, hidden),
            nn.LayerNorm(hidden),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden, hidden // 2),
            nn.LayerNorm(hidden // 2),
            nn.GELU(),
            nn.Dropout(dropout * 0.66),
        )
        self.head = nn.Linear(hidden // 2, 1)
        self.dir_head = nn.Linear(hidden // 2, 1)

    def forward(self, x: torch.Tensor, ticker_id: torch.Tensor):
        inp = torch.cat([x, self.ticker_emb(ticker_id)], dim=1)
        z = self.deep(inp)
        regression = (self.head(z) + self.wide(inp)).squeeze(1)
        direction = self.dir_head(z).squeeze(1)
        return regression, direction


# ============================================================
# Feature engineering (must match model.ipynb)
# ============================================================
def _ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False, min_periods=n).mean()


def _wilder(s: pd.Series, n: int = 14) -> pd.Series:
    return s.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def _ticker_features(g: pd.DataFrame) -> pd.DataFrame:
    g = g.copy()
    k = g["Adj_Close"] / g["Close"]
    o, h, l, c = g["Open"] * k, g["High"] * k, g["Low"] * k, g["Adj_Close"]
    v = g["Volume"].astype(float).replace(0, np.nan)
    pc = c.shift(1)
    logret = np.log(c / pc)

    for n in (1, 2, 3, 5, 10, 20, 60):
        g[f"ret_{n}"] = np.log(c / c.shift(n))
    g["gap"] = np.log(o / pc)
    g["intraday"] = np.log(c / o)
    g["range"] = (h - l) / c

    sma20, std20 = c.rolling(20).mean(), c.rolling(20).std()
    for n in (5, 10, 20, 50, 200):
        g[f"px_sma{n}"] = c / c.rolling(n).mean() - 1
    g["px_z20"] = (c - sma20) / std20

    d = c.diff()
    gain, loss = _wilder(d.clip(lower=0)), _wilder(-d.clip(upper=0))
    g["rsi"] = gain / (gain + loss)

    macd = _ema(c, 12) - _ema(c, 26)
    signal = _ema(macd, 9)
    g["macd"] = macd / c
    g["macd_hist"] = (macd - signal) / c

    upper, lower = sma20 + 2 * std20, sma20 - 2 * std20
    g["bb_pctb"] = (c - lower) / (upper - lower)
    g["bb_width"] = (upper - lower) / sma20

    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    atr = _wilder(tr)
    g["atr_pct"] = atr / c

    up, down = h.diff(), -l.diff()
    plus_dm = up.where((up > down) & (up > 0), 0.0)
    minus_dm = down.where((down > up) & (down > 0), 0.0)
    pdi, mdi = _wilder(plus_dm) / atr, _wilder(minus_dm) / atr
    g["adx"] = _wilder((pdi - mdi).abs() / (pdi + mdi))
    g["di_diff"] = pdi - mdi

    ll, hh = l.rolling(14).min(), h.rolling(14).max()
    g["stoch_k"] = (c - ll) / (hh - ll)
    g["stoch_d"] = g["stoch_k"].rolling(3).mean()

    g["obv_20"] = (np.sign(d) * v).rolling(20).sum() / v.rolling(20).sum()
    lv = np.log1p(v)
    g["vol_z20"] = (lv - lv.rolling(20).mean()) / lv.rolling(20).std()

    for n in (5, 20, 60):
        g[f"vola_{n}"] = logret.rolling(n).std() * np.sqrt(252)
    g["vola_ratio"] = g["vola_5"] / g["vola_60"]
    g["park_20"] = np.sqrt(
        (np.log(h / l) ** 2).rolling(20).mean() / (4 * np.log(2)) * 252
    )
    return g


def compute_features(raw: pd.DataFrame) -> pd.DataFrame:
    """Return the engineered frame (one row per ticker/date); no rows dropped."""
    raw = raw.copy()
    raw["Date"] = pd.to_datetime(raw["Date"])
    raw = raw.drop_duplicates(["Ticker", "Date"]).sort_values(["Ticker", "Date"])
    out = pd.concat(
        [_ticker_features(g) for _, g in raw.groupby("Ticker", sort=False)],
        ignore_index=True,
    )
    return out.replace([np.inf, -np.inf], np.nan)


def _validate_frame(raw: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(raw, pd.DataFrame):
        raise ValueError("payload must be a pandas DataFrame of OHLCV rows")
    if raw.empty:
        raise ValueError("payload contains no rows")

    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError(f"missing required columns: {missing}")

    df = raw.copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    numeric = ["Open", "High", "Low", "Close", "Adj_Close", "Volume"]
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["Date", "Ticker", *numeric])
    if df.empty:
        raise ValueError("no rows left after parsing Date/numeric columns")
    return df


# ============================================================
# Service
# ============================================================
class ModelService:
    def __init__(self, artifact_path: str | os.PathLike | None = None,
                 device: str | None = None):
        env_path = os.environ.get("QC_MODEL_PATH")
        self.artifact_path = Path(artifact_path or env_path or DEFAULT_ARTIFACT)
        self.device = torch.device(
            device or os.environ.get("QC_DEVICE") or "cpu"
        )

        self._lock = threading.Lock()
        self._models: list[WideDeepNet] | None = None
        self._features: list[str] | None = None
        self._ticker_to_idx: dict[str, int] | None = None
        self._scaler: dict[str, np.ndarray] | None = None
        self._target_stats: dict[str, float] | None = None
        self._config: dict[str, Any] | None = None

    @property
    def loaded(self) -> bool:
        return self._models is not None

    def load(self) -> "ModelService":
        """Load the artifact once (thread-safe, idempotent)."""
        if self._models is not None:
            return self
        with self._lock:
            if self._models is not None:
                return self
            if not self.artifact_path.exists():
                raise FileNotFoundError(
                    f"model artifact not found: {self.artifact_path}. "
                    "Run the appended cells in model.ipynb to create it."
                )

            # Artifact is trusted (generated by our own notebook).
            ckpt = torch.load(
                self.artifact_path, map_location=self.device, weights_only=False
            )

            features = list(ckpt["features"])
            ticker_to_idx = dict(ckpt["ticker_to_idx"])
            config = dict(ckpt.get("config", {}))
            cfg = {
                "emb_dim": int(config.get("emb_dim", 8)),
                "hidden": int(config.get("hidden", 256)),
                "dropout": float(config.get("dropout", 0.15)),
            }

            models = []
            for state_dict in ckpt["state_dicts"]:
                model = WideDeepNet(
                    len(features), len(ticker_to_idx), **cfg
                ).to(self.device)
                model.load_state_dict(state_dict)
                model.eval()
                models.append(model)

            self._models = models
            self._features = features
            self._ticker_to_idx = ticker_to_idx
            self._scaler = ckpt["scaler"]
            self._target_stats = ckpt["target_stats"]
            self._config = config
        return self

    def predict(self, raw: pd.DataFrame, limit: int | None = None) -> dict[str, Any]:
        """Predict the forward return for the latest row of each ticker in `raw`."""
        self.load()
        df = _validate_frame(raw)
        feats = compute_features(df)

        last = feats.groupby("Ticker", sort=False).tail(1).reset_index(drop=True)
        known = set(self._ticker_to_idx)
        skipped = sorted(set(last["Ticker"]) - known)
        last = last[last["Ticker"].isin(known)]

        # A ticker needs enough history for the 200-day features to be defined.
        last = last.dropna(subset=self._features).reset_index(drop=True)
        if last.empty:
            raise ValueError(
                "no ticker had enough history to compute all features "
                "(~200 trading days are required)"
            )

        mu = self._scaler["mean"]
        sd = self._scaler["std"]
        stats = self._target_stats

        X = np.clip(
            (last[self._features].values - mu) / sd, -5, 5
        ).astype(np.float32)
        tid = last["Ticker"].map(self._ticker_to_idx).to_numpy(dtype=np.int64)

        X_t = torch.tensor(X, device=self.device)
        tid_t = torch.tensor(tid, device=self.device)

        preds = []
        with torch.inference_mode():
            for model in self._models:
                p, _ = model(X_t, tid_t)
                preds.append(p.cpu().numpy() * stats["std"] + stats["mean"])
        pred = np.mean(preds, axis=0)

        out = pd.DataFrame({
            "Ticker": last["Ticker"].to_numpy(),
            "Date": pd.to_datetime(last["Date"]).dt.strftime("%Y-%m-%d").to_numpy(),
            f"predicted_return_{HORIZON}d": pred.astype(float),
        }).sort_values(f"predicted_return_{HORIZON}d", ascending=False)

        if limit is not None:
            out = out.head(int(limit))

        return {
            "as_of": out["Date"].max() if not out.empty else None,
            "count": int(len(out)),
            "horizon": HORIZON,
            "skipped_tickers": skipped,
            "predictions": out.to_dict(orient="records"),
        }

    def predict_latest(self, csv_path: str | os.PathLike | None = None,
                       limit: int | None = None) -> dict[str, Any]:
        """Predict the latest row of every ticker from a CSV (default: data.csv)."""
        path = Path(csv_path or DEFAULT_DATA)
        if not path.exists():
            raise FileNotFoundError(f"data file not found: {path}")
        raw = pd.read_csv(path)
        return self.predict(raw, limit=limit)

    def health(self) -> dict[str, Any]:
        cfg = self._config or {}
        return {
            "ready": self.artifact_path.exists(),
            "loaded": self.loaded,
            "artifact": str(self.artifact_path),
            "device": str(self.device),
            "horizon": cfg.get("horizon", HORIZON),
        }


# Module-level singleton used by routes.
service = ModelService()


def predict(raw: pd.DataFrame, limit: int | None = None) -> dict[str, Any]:
    return service.predict(raw, limit=limit)


def predict_latest(csv_path: str | os.PathLike | None = None,
                   limit: int | None = None) -> dict[str, Any]:
    return service.predict_latest(csv_path=csv_path, limit=limit)


def health() -> dict[str, Any]:
    return service.health()
