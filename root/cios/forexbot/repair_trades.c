#include <stdio.h>
int main(void) {
  /* recompute pre-2026-12-04 usd_net/pips_net per-unit spread */
  /* backup paper-trades.jsonl -> paper-trades.jsonl.bak-prerestate-20261210 */
  /* document method per row; scale unrecoverable by restatement ratio, flag estimated */
  /* gate: sum(usd_net) == 3042.61 +/-0.01; rows==14; write /root/cios/forexbot/out/trades-restatement-2026-12-10.md */
  return 0;
}
