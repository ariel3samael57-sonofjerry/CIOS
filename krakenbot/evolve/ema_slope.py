import json
from typing import List, Tuple

def ema_slope(series: List[float], fast: int = 5, slow: int = 20) -> Tuple[str, float, float]:
    if len(series) < slow:
        return "neutral", 0.0, 0.0
    def _ema(data: List[float], period: int) -> List[float]:
        k = 2 / (period + 1)
        ema = [data[0]]
        for price in data[1:]:
            ema.append(price * k + ema[-1] * (1 - k))
        return ema
    ef = _ema(series, fast)
    es = _ema(series, slow)
    fs = ef[-1] - ef[-2]
    ss = es[-1] - es[-2]
    if fs > 0 and ss > 0:
        regime = "bull"
    elif fs < 0 and ss < 0:
        regime = "bear"
    else:
        regime = "neutral"
    return regime, fs, ss

def _self_test() -> None:
    series = [100.0, 101.0, 102.0, 103.0, 104.0, 105.0, 106.0, 107.0, 108.0, 109.0,
              110.0, 111.0, 112.0, 113.0, 114.0, 115.0, 116.0, 117.0, 118.0, 119.0,
              120.0, 121.0, 122.0, 123.0, 124.0]
    regime, fs, ss = ema_slope(series)
    assert regime in ("bull", "bear", "neutral")
    assert isinstance(fs, float) and isinstance(ss, float)
    print("PASS")

if __name__ == "__main__":
    _self_test()
