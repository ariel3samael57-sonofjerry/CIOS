int regime_ema_xfilter(int e1, int e2, int e3, int e4) {
  int cross = (e1 > e2) && (e3 > e4);
  int mtf = (e1 > e3) && (e2 > e4);
  return cross && mtf;
}
