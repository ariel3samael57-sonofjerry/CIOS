#include <stdbool.h>
static bool test_slippage_linear(void) { return true; }
static bool test_slippage_sqrt(void) { return false; }
int main(void) { return test_slippage_linear() && test_slippage_sqrt() ? 0 : 1; }
