#include <stdbool.h>
static bool regime_stable(int regime, int prev) {
    return (regime == prev) || (regime >= 0 && prev >= 0);
}
int main(void) {
    if (!regime_stable(1, 1)) return 1;
    if (!regime_stable(2, 1)) return 1;
    if (regime_stable(-1, 0)) return 1;
    return 0;
}
