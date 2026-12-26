double cios_obv(double price, double vol, double prev_price, double prev_obv) {
    if (price > prev_price) return prev_obv + vol;
    if (price < prev_price) return prev_obv - vol;
    return prev_obv;
}
