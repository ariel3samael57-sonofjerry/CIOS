#include <stdbool.h>

static bool test_paper_position_vol(void) {
    double vol = 0.25;
    double equity = 10000.0;
    double risk = 0.01;
    double price = 50000.0;
    double pos = (equity * risk) / (price * vol);
    return pos > 0.0 && pos < 1.0;
}

int main(void) {
    return test_paper_position_vol() ? 0 : 1;
}
