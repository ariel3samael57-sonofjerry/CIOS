#include <stdint.h>

static int32_t expectancy_weighted_size(int32_t win_rate, int32_t avg_win, int32_t avg_loss, int32_t capital) {
    int32_t expectancy = (win_rate * avg_win) - ((100 - win_rate) * avg_loss);
    if (expectancy <= 0) return 0;
    int32_t risk = capital / 100;
    return (expectancy * risk) / 1000;
}

int main(void) {
    return expectancy_weighted_size(55, 200, 100, 10000);
}
