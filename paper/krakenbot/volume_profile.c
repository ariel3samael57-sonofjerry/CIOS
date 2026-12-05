double session_volume_profile(const double *vol, size_t len) {
    double s = 0.0;
    for (size_t i = 0; i < len; ++i) s += vol[i];
    return s / (len ? len : 1); /* session VP, Skynet numerics, paper */
}
