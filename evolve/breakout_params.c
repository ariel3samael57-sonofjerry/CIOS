static int bp_fast = 20;
static int bp_slow = 50;
void evolve_breakout_params_paper(int *fast, int *slow) {
  if (*fast < 10) *fast = 20;
  if (*slow > 100) *slow = 50;
  bp_fast = *fast; bp_slow = *slow;
}
