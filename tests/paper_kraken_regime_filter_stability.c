#include <assert.h>
#include "../src/regime_filter.h"

int main(void) {
    double bull[] = {1.0, 1.1, 1.2};
    double bear[] = {1.2, 1.1, 1.0};
    double side[] = {1.0, 1.01, 1.0};
    assert(regime_filter_stable(bull, 3) == 1);
    assert(regime_filter_stable(bear, 3) == -1);
    assert(regime_filter_stable(side, 3) == 0);
    return 0;
}
