#include "backtest.h"

int rolling_cv_run(const asset_list *assets, size_t window, size_t step) {
    if (!assets || window == 0 || step == 0) return -1;
    for (size_t i = 0; i + window <= assets->count; i += step) {
        backtest_slice(assets, i, window);
    }
    return 0;
}
