double paper_vol_target(double target_vol, double realized_vol, double capital) {
    if (realized_vol <= 0.0) return 0.0;
    return (target_vol / realized_vol) * capital;
}
