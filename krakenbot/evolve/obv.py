def obv(closes, volumes):
    if len(closes) != len(volumes):
        raise ValueError("length mismatch")
    if len(closes) == 0:
        return []
    result = [volumes[0]]
    for i in range(1, len(closes)):
        if closes[i] > closes[i-1]:
            result.append(result[-1] + volumes[i])
        elif closes[i] < closes[i-1]:
            result.append(result[-1] - volumes[i])
        else:
            result.append(result[-1])
    return result

def obv_trend(closes, volumes):
    o = obv(closes, volumes)
    if o[-1] > o[0]:
        return 1
    elif o[-1] < o[0]:
        return -1
    else:
        return 0
