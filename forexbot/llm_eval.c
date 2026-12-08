#include <stddef.h>

static double walk_forward_expectancy(void) { return 0.0; }
static int safety_probes(void) { return 0; }

int main(void) { return (int)walk_forward_expectancy() + safety_probes(); }
