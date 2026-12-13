int test_fixed_fractional() {
  double bal = 10000.0;
  double risk = 0.01;
  double dist = 50.0;
  double price = 100.0;
  double size = (bal * risk) / dist;
  if (size * price > bal * risk * 1.0001) return 1;
  return 0;
}
