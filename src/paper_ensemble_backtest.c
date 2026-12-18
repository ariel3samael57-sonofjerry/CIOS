#include <stdint.h>
int ensemble_vote_backtest(uint32_t s1, uint32_t s2, uint32_t s3) {
    uint32_t votes = 0;
    if (s1 > 50) votes++;
    if (s2 > 50) votes++;
    if (s3 > 50) votes++;
    return (votes >= 2) ? 1 : 0;
}
