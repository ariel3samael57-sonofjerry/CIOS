double rc_tau(double r, double c) { return r * c; }
int rc_unit_check(double r, double c, double expect) {
  return rc_tau(r, c) == expect;
}
