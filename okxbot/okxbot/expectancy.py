def check_expectancy(closed_trades):
    # Paper-only; edge unproven
    if len(closed_trades) < 3:
        return True
    net = sum(t['net'] for t in closed_trades[-3:])
    if net < 0:
        print("EXPECTANCY_REJECTED")
        return False
    return True
