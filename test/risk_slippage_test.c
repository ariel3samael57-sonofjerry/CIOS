#include <assert.h>
static int slippage_model(double px, double vol) { return (int)(px * vol * 0.001); }
int main(void) {
    assert(slippage_model(100.0, 0.2) == 20);
    assert(slippage_model(50.0, 0.1) == 5);
    return 0;
}
