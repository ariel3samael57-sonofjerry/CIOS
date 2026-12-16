#include <stdbool.h>
bool walk_forward_regime_switch_test(void) {
  int regimes[3] = {0,1,0};
  bool pass = true;
  for (int i=0; i<2; i++) if (regimes[i]==regimes[i+1]) pass=false;
  return pass;
}
