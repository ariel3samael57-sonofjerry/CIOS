def merge_intervals(intervals):
    if not intervals:
        return []
    for s, e in intervals:
        if s > e:
            raise ValueError("start must be <= end")
    sorted_intervals = sorted(intervals, key=lambda x: x[0])
    merged = [list(sorted_intervals[0])]
    for s, e in sorted_intervals[1:]:
        if s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return [tuple(m) for m in merged]

def total_covered(intervals):
    merged = merge_intervals(intervals)
    return sum(e - s for s, e in merged)

if __name__ == "__main__":
    assert merge_intervals([(1,3),(2,4),(6,8),(7,7)]) == [(1,4),(6,8)]
    assert merge_intervals([]) == []
    assert merge_intervals([(5,5)]) == [(5,5)]
    assert total_covered([(1,3),(2,4),(6,8)]) == 5
    try:
        merge_intervals([(2,1)])
        assert False, "Expected ValueError"
    except ValueError:
        pass
    print("PASS")
