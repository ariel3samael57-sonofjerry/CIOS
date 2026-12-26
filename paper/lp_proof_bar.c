#include <stdint.h>
int proof_bar_check(double net_exp, double dd, int weeks, int guards) {
  return (weeks>=8 && net_exp>0 && dd<=15.0 && guards==0);
}
void daily_report(void) {
  /* top10 + P&L + PASS/FAIL emitted via tg-notify */
}
