#include <assert.h>

static int adx_slope_paper_only(int slope) {
    return slope > 0 ? 1 : 0;
}

int main(void) {
    assert(adx_slope_paper_only(5) == 1);
    assert(adx_slope_paper_only(-3) == 0);
    return 0;
}
