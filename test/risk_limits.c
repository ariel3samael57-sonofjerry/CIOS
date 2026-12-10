#include <stdbool.h>
bool risk_under_limit(double pct) { return pct <= 0.05; }
int main(void) { return risk_under_limit(0.03) ? 0 : 1; }
