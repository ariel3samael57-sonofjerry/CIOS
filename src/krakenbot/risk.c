float krakenbot_max_dd_guard(float equity, float peak) {
    float dd = (peak - equity) / peak;
    if (dd > 0.10f) return 0.0f;
    return 1.0f;
}
