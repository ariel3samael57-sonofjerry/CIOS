int sr_zone_filter(double price, double support, double resistance) {
    if (price < support * 0.99 || price > resistance * 1.01) return 0;
    return 1;
}
