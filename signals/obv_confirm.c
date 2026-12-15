int obv_confirm(long price, long vol, long *state) {
  long delta = (price > *state) ? vol : (price < *state) ? -vol : 0;
  *state += delta;
  return (delta > 0) ? 1 : (delta < 0) ? -1 : 0;
}
