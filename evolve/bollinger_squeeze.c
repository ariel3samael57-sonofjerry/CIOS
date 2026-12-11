int cios_bollinger_squeeze(double upper, double lower, double mid, double thresh) {
    double width = upper - lower;
    if (width < 0) width = -width;
    double ratio = (mid > 0) ? (width / mid) : width;
    return ratio < thresh;
}
