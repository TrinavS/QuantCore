from flask import Blueprint, jsonify, request

from ..services.model_service import predict, predict_latest, service

predict_bp = Blueprint("predict", __name__, url_prefix="/api/predict")


@predict_bp.get("/health")
def health():
    return jsonify(service.health()), 200


@predict_bp.get("/latest")
def latest():
    """Predict the latest row of every ticker in data.csv.

    Query params:
        limit (int, optional): return only the top-N ranked tickers.
    """
    limit = request.args.get("limit", type=int)
    try:
        return jsonify(predict_latest(limit=limit)), 200
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:  # pragma: no cover - unexpected model failure
        return jsonify({"error": "prediction failed", "detail": str(exc)}), 500


@predict_bp.route("/", methods=["POST"], strict_slashes=False)
def predict_from_payload():
    """Predict from caller-supplied OHLCV history.

    Expected JSON body::

        {
            "data": [
                {"Ticker": "ABB.NS", "Date": "2026-12-01",
                 "Open": 1.0, "High": 1.1, "Low": 0.9, "Close": 1.05,
                 "Adj_Close": 1.05, "Volume": 100000},
                ...
            ]
        }

    Send at least ~200 trading days per ticker so the rolling features
    (notably the 200-day SMA) are defined. `rows` is accepted as an alias
    for `data`.
    """
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "expected a JSON object body"}), 400

    rows = payload.get("data", payload.get("rows"))
    if not isinstance(rows, list) or not rows:
        return jsonify({"error": "expected non-empty 'data' or 'rows' list"}), 400

    try:
        import pandas as pd

        df = pd.DataFrame(rows)
        limit = payload.get("limit")
        result = predict(df, limit=int(limit) if limit is not None else None)
        return jsonify(result), 200
    except (ValueError, KeyError) as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:  # pragma: no cover - unexpected model failure
        return jsonify({"error": "prediction failed", "detail": str(exc)}), 500
