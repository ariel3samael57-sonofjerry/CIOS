/* paper-only VWAP deviation filter for position sizing */
static int vwap_dev_filter(double vwap, double price, double thresh) {
    double dev = (price > vwap) ? (price - vwap) / vwap : (vwap - price) / vwap;
    return dev <= thresh;
}
