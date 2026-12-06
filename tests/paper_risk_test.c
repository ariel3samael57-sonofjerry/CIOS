#include "risk.h"

static void test_position_sizing_grid(void) {
    double sizes[] = {0.01, 0.05, 0.10};
    for (size_t i = 0; i < 3; i++) {
        paper_risk_check(sizes[i]);
    }
}

int main(void) {
    test_position_sizing_grid();
    return 0;
}
