double funding_adjusted_sharpe(double ret, double vol, double fr) {
    if (vol <= 0.0) return 0.0;
    return (ret - fr) / vol;
}
