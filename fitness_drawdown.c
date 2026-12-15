double drawdown_duration_penalty(double dur, double max_dur) {
    if (dur <= 0) return 0.0;
    double norm = dur / max_dur;
    if (norm > 1.0) norm = 1.0;
    return norm * 0.25;
}
