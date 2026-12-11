#include <stddef.h>

static size_t risk_pct(size_t equity, size_t pct) {
    return (equity * pct) / 100;
}

int main(void) {
    if (risk_pct(10000, 2) != 200) return 1;
    if (risk_pct(5000, 5) != 250) return 1;
    return 0;
}
