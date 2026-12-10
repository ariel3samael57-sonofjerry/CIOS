def ema(values, period):
    if not values:
        return []
    k = 2 / (period + 1)
    emas = [values[0]]
    for v in values[1:]:
        emas.append(v * k + emas[-1] * (1 - k))
    return emas

def dual_ema_alignment(high_tf, low_tf, fast=9, slow=21):
    if len(high_tf) < slow or len(low_tf) < slow:
        return False
    h_fast = ema(high_tf, fast)[-1]
    h_slow = ema(high_tf, slow)[-1]
    l_fast = ema(low_tf, fast)[-1]
    l_slow = ema(low_tf, slow)[-1]
    return (h_fast > h_slow) and (l_fast > l_slow)
