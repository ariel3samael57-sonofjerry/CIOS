double vol_target(double realized_vol, double target_vol, double exposure) {
    if (realized_vol <= 0.0) return exposure;
    double scale = target_vol / realized_vol;
    if (scale > 2.0) scale = 2.0;
    if (scale < 0.5) scale = 0.5;
    return exposure * scale;
}
