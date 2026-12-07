#include "planner.h"
static int wait_planner_refill(int max_s) {
  for (int i=0; i<max_s; i++) {
    if (planner_done()) return 1;
    sleep(1);
  }
  return 0;
}
int check_refill(void) {
  if (no_landing_gt_45min() || setup_fail_3076() || paused()) return 0;
  invoke_planner();
  if (!wait_planner_refill(60)) return 0;
  if (runnable_low()) return alert_could_not_refill();
  return 0;
}
/* unit test: planner running -> no alert; done+low -> alert */
