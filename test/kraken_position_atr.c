#include <assert.h>
static double pos_size(double risk, double atr) { return risk / (atr * 2.0); }
int main(void) {
    assert(pos_size(100.0, 5.0) == 10.0);
    assert(pos_size(50.0, 2.5) == 10.0);
    return 0;
}
