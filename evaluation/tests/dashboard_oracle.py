"""Line-by-line Python port of the dashboard's TradingIndicators.tsx, used as a test oracle.

Each function takes the candles currently loaded (a list of dicts, oldest first)
and returns what the dashboard would show. Deliberately slow and literal: it is
only used to check the vectorised implementation in signal_eval.indicators.
The MACD signal line is computed correctly unless ``baseline_defect`` is set.
"""
import math


def sma(data, period):
    if len(data) < period:
        return None
    return sum(d["close"] for d in data[-period:]) / period


def rsi(data, period=14):
    if len(data) < period + 1:
        return None
    changes = [data[i + 1]["close"] - data[i]["close"] for i in range(len(data) - period - 1, len(data) - 1)]
    avg_gain = sum(c for c in changes if c > 0) / period
    avg_loss = sum(-c for c in changes if c < 0) / period
    if avg_loss == 0:
        return 100.0
    return 100 - 100 / (1 + avg_gain / avg_loss)


def ema(prices, period):
    if len(prices) < period:
        return None
    k = 2 / (period + 1)
    e = sum(prices[:period]) / period
    for p in prices[period:]:
        e = (p - e) * k + e
    return e


def macd(data, baseline_defect=False):
    if len(data) < 26:
        return None
    closes = [d["close"] for d in data]
    line = ema(closes, 12) - ema(closes, 26)
    if baseline_defect:
        signal = 0.0                               # ema([macd], 9) || 0
    else:
        history = [ema(closes[:i], 12) - ema(closes[:i], 26) for i in range(26, len(closes) + 1)]
        signal = ema(history, 9)
        if signal is None:
            return None
    return {"macd": line, "signal": signal, "hist": line - signal}


def bollinger(data, period=20):
    if len(data) < period:
        return None
    m = sma(data, period)
    var = sum((d["close"] - m) ** 2 for d in data[-period:]) / period
    sd = math.sqrt(var)
    return {"upper": m + 2 * sd, "lower": m - 2 * sd}


def volume(data):
    if len(data) < 20:
        return None
    recent = sum(d["volume"] for d in data[-5:]) / 5
    avg = sum(d["volume"] for d in data[-20:]) / 20
    ratio = recent / avg
    pc = (data[-1]["close"] - data[-5]["close"]) / data[-5]["close"] * 100
    if ratio > 1.5 and pc > 1:
        return "BUY"
    if ratio > 1.5 and pc < -1:
        return "SELL"
    return "NEUTRAL"


def stochastic(data, k_period=14, d_period=3):
    if len(data) < k_period + d_period:
        return None
    recent = data[-k_period:]
    hi, lo = max(d["high"] for d in recent), min(d["low"] for d in recent)
    if hi == lo:
        return None
    return (data[-1]["close"] - lo) / (hi - lo) * 100


def fibonacci(data):
    if len(data) < 20:
        return None
    hi, lo = max(d["high"] for d in data), min(d["low"] for d in data)
    diff = hi - lo
    return {"l236": hi - diff * 0.236, "l618": hi - diff * 0.618}


def midpoint(data):
    return (max(d["high"] for d in data) + min(d["low"] for d in data)) / 2


def ichimoku(data):
    if len(data) < 52:
        return None
    t, k = midpoint(data[-9:]), midpoint(data[-26:])
    return {"a": (t + k) / 2, "b": midpoint(data[-52:])}


def obv(data):
    if len(data) < 20:
        return None
    o, values = 0, []
    for i in range(1, len(data)):
        if data[i]["close"] > data[i - 1]["close"]:
            o += data[i]["volume"]
        elif data[i]["close"] < data[i - 1]["close"]:
            o -= data[i]["volume"]
        values.append(o)
    recent, old = values[-10:], values[-20:-10]
    ra, oa = sum(recent) / len(recent), sum(old) / len(old)
    pc = (data[-1]["close"] - data[-10]["close"]) / data[-10]["close"] * 100
    if ra > oa and pc > 0:
        return "BUY"
    if ra < oa and pc < 0:
        return "SELL"
    return "NEUTRAL"


def votes(data, fib_data=None, baseline_defect=False):
    """Dict of indicator -> 'BUY'/'SELL'/'NEUTRAL' for the last candle, as the dashboard shows it."""
    if len(data) < 50:
        return {}
    price = data[-1]["close"]
    out = {}
    r = rsi(data)
    if r is not None:
        out["rsi"] = "BUY" if r < 30 else "SELL" if r > 70 else "NEUTRAL"
    m20, m50 = sma(data, 20), sma(data, 50)
    if m20 and m50 and price:
        out["ma_cross"] = ("BUY" if m20 > m50 and price > m20 else
                           "SELL" if m20 < m50 and price < m20 else "NEUTRAL")
    m = macd(data, baseline_defect)
    if m:
        out["macd"] = ("BUY" if m["hist"] > 0 and m["macd"] > m["signal"] else
                       "SELL" if m["hist"] < 0 and m["macd"] < m["signal"] else "NEUTRAL")
    bb = bollinger(data)
    if bb and price:
        out["bollinger"] = "BUY" if price < bb["lower"] else "SELL" if price > bb["upper"] else "NEUTRAL"
    v = volume(data)
    if v:
        out["volume"] = v
    s = stochastic(data)
    if s is not None:
        out["stochastic"] = "BUY" if s < 20 else "SELL" if s > 80 else "NEUTRAL"
    if len(data) >= 15:
        out["atr"] = "NEUTRAL"
    f = fibonacci(fib_data if fib_data is not None else data)
    if f and price:
        out["fibonacci"] = "BUY" if price <= f["l236"] else "SELL" if price >= f["l618"] else "NEUTRAL"
    ich = ichimoku(data)
    if ich and price:
        out["ichimoku"] = ("BUY" if price > ich["a"] and price > ich["b"] else
                           "SELL" if price < ich["a"] and price < ich["b"] else "NEUTRAL")
    o = obv(data)
    if o:
        out["obv"] = o
    return out


def overall(v):
    if not v:
        return "NEUTRAL"
    buys = sum(x == "BUY" for x in v.values())
    sells = sum(x == "SELL" for x in v.values())
    if buys > sells + 1:
        return "BUY"
    if sells > buys + 1:
        return "SELL"
    return "NEUTRAL"
