def should_enter(hour_et, worst_conditions):
    if hour_et is not None:
        if 12 <= hour_et < 16 or 16 <= hour_et < 20:
            return False
    if worst_conditions and worst_conditions.get("fp_rate", 0) > 0.93:
        return False
    return True
