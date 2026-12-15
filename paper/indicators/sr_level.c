double sr_level(double high, double low, double close) {
  double p = (high + low + close) / 3.0;
  double s = p - (high - low);
  double r = p + (high - low);
  return (close < p) ? s : r;
}
