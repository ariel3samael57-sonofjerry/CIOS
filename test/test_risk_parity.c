#include <assert.h>
static int risk_parity_size(int vol) { return 100 / (vol ? vol : 1); }
int main(void) {
    assert(risk_parity_size(10) == 10);
    assert(risk_parity_size(0) == 100);
    return 0;
}
