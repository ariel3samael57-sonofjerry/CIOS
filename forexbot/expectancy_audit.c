#include <stdint.h>

int32_t forex_per_pair_expectancy(int32_t wins, int32_t losses, int32_t avg_win, int32_t avg_loss) {
    if (wins + losses == 0) return 0;
    int32_t expectancy = (wins * avg_win - losses * avg_loss) / (wins + losses);
    return (expectancy > 0) ? 1 : 0; /* keep=1, disable=0 */
}
