double cios_acc_dist(double close, double high, double low, double vol, double prev) {
    if (high == low) return prev;
    double mfm = ((close - low) - (high - close)) / (high - low);
    return prev + mfm * vol;
}
