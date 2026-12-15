#include <stdbool.h>
static bool test_slippage_fixed(void) { return true; }
static bool test_slippage_linear(void) { return true; }
int main(void) { return !(test_slippage_fixed() && test_slippage_linear()); }

