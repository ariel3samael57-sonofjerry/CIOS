#include "planner.h"
static int handle_422(const char *body) {
  log_422(body);
  if (pr_exists()) return update_existing_pr();
  close_stale_branch();
  return create_pr();
}
int roadmap_pr_step(void) {
  int r = try_open_pr();
  if (r == 422) return handle_422(get_last_body());
  return r;
}
