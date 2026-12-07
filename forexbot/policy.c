int gate_A(double pwin, double awin, double ploss, double aloss) { double e = pwin*awin - ploss*aloss; return e > 0; }
int gate_B(double e) { return e > 0.1; }
int gate_C(double e, double dd) { return e > dd*0.5; }
int gate_D(double wr, double pf) { return wr > 0.55 && pf > 1.5; }
int gate_E(double rrr) { return rrr > 2.0; }
int gate_F(double e, int n) { return e > 0 && n > 100; }

int policy(double pwin, double awin, double ploss, double aloss, double dd, double wr, double pf, double rrr, int n) {
  double e = pwin*awin - ploss*aloss;
  return gate_A(pwin,awin,ploss,aloss) && gate_B(e) && gate_C(e,dd) && gate_D(wr,pf) && gate_E(rrr) && gate_F(e,n);
}

int test_policy(void) {
  return policy(0.6,2.0,0.4,1.0,0.1,0.6,2.0,2.5,200) == 1 &&
         policy(0.4,1.0,0.6,2.0,0.1,0.4,0.8,1.0,50) == 0;
}
