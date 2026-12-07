def parabolic_sar(highs, lows, af_start=0.02, af_step=0.02, af_max=0.20):
    """
    Wilder PSAR long/short with trend flips; returns list of SAR values aligned with input.
    """
    if len(highs) != len(lows):
        raise ValueError("Length mismatch between highs and lows.")

    sar = [min(highs[0], lows[0])] * len(highs)
    ep = min(highs[0], lows[0])
    af = af_start
    direction = 1  # 1 for long, -1 for short

    for i in range(2, len(highs)):
        if direction == 1:
            sar[i] = sar[i - 1] + af * (ep - sar[i - 1])
            if highs[i] > ep:
                ep = highs[i]
                af += af_step
                if af > af_max:
                    af = af_max
            elif lows[i] < sar[i]:
                direction = -1
                sar[i] = ep
                ep = lows[i]
                af = af_start
        else:
            sar[i] = sar[i - 1] + af * (ep - sar[i - 1])
            if lows[i] < ep:
                ep = lows[i]
                af += af_step
                if af > af_max:
                    af = af_max
            elif highs[i] > sar[i]:
                direction = 1
                sar[i] = ep
                ep = highs[i]
                af = af_start

    return sar

if __name__ == "__main__":
    highs = [10, 11, 12, 13, 14]
    lows = [9, 10, 11, 12, 13]
    sar = parabolic_sar(highs, lows)
    assert sar[-1] > sar[0], "SAR did not increase"
    print("PASS")
