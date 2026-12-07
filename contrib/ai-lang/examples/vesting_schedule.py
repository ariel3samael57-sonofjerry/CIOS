def vested_at(total, cliff_months, duration_months, month):
    if month < cliff_months:
        return 0.0
    elif month >= duration_months:
        return float(total)
    else:
        return total * month / duration_months

def schedule(total, cliff, duration):
    return [vested_at(total, cliff, duration, m) for m in range(duration + 1)]

if __name__ == "__main__":
    total = 1200
    cliff = 3
    duration = 12
    
    assert vested_at(2, 0, 0, 0) == 0.0
    assert vested_at(2, 3, 12, 3) == 300.0
    assert vested_at(2, 6, 12, 6) == 600.0
    assert vested_at(2, 12, 12, 12) == 1200.0
    assert vested_at(2, 20, 12, 20) == 1200.0
    
    assert len(schedule(1200, 3, 12)) == 13
    
    print("PASS")
