#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int timeframe;
    int min_trades;
} RegimeFilter;

int apply_regime_filter(RegimeFilter *filter, int current_timeframe, int trade_count) {
    if (current_timeframe == filter->timeframe && trade_count >= filter->min_trades) {
        return 1;
    }
    return 0;
}

void walk_forward_runner(int *timeframes, int *trade_counts, int num_timeframes, RegimeFilter *filters, int num_filters) {
    for (int i = 0; i < num_timeframes; i++) {
        for (int j = 0; j < num_filters; j++) {
            if (apply_regime_filter(&filters[j], timeframes[i], trade_counts[i])) {
                printf("Timeframe %d meets regime filter %d\n", timeframes[i], j);
            } else {
                printf("Timeframe %d does not meet regime filter %d\n", timeframes[i], j);
            }
        }
    }
}

int main() {
    int timeframes[] = {1, 5, 15, 60};
    int trade_counts[] = {10, 20, 30, 40};
    RegimeFilter filters[] = {{1, 15}, {60, 5}};
    int num_timeframes = sizeof(timeframes) / sizeof(timeframes[0]);
    int num_filters = sizeof(filters) / sizeof(filters[0]);

    walk_forward_runner(timeframes, trade_counts, num_timeframes, filters, num_filters);

    return 0;
}
