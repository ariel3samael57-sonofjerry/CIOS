#include <assert.h>

static double position_size(double vol, double equity) {
    if (vol <= 0.0) return 0.0;
    return equity / (vol * 100.0);
}

int main(void) {
    assert(position_size(0.5, 10000.0) == 200.0);
    assert(position_size(2.0, 5000.0) == 25.0);
    assert(position_size(0.0, 10000.0) == 0.0);
    return 0;
}
