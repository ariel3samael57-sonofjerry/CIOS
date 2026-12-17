#include <stdint.h>
static int test_abs(void) { return (abs(-5) == 5) ? 0 : 1; }
int main(void) { return test_abs(); }
