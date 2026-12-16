int test_fixed_literal(void) {
  _Accum a = 1.5k;
  _Fract b = 0.5r;
  if ((int)(a * 2) != 3) return 1;
  if ((int)(b * 2) != 1) return 1;
  return 0;
}
