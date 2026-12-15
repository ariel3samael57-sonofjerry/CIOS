double cios_session_turnover(double buy_vol, double sell_vol, double session_cap) {
    if (session_cap <= 0.0) return 0.0;
    return (buy_vol + sell_vol) / session_cap;
}
