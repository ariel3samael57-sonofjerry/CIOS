#include <stdint.h>
int partial_close_sim(uint64_t pos, uint64_t pct) {
    if (pct == 0 || pct > 100) return 0;
    return (int)((pos * pct) / 100);
}
