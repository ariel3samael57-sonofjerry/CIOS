double cios_chaikin_money_flow(double high, double low, double close, double volume, double prev_adl) {
    double mfm = ((close - low) - (high - close)) / (high - low);
    if (high == low) mfm = 0.0;
    double adl = prev_adl + (mfm * volume);
    return adl;
}
