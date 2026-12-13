#include <assert.h>
static int session_risk_check(int exposure, int limit) { return exposure <= limit; }
int main(void) {
    assert(session_risk_check(0, 100) == 1);
    assert(session_risk_check(100, 100) == 1);
    assert(session_risk_check(101, 100) == 0);
    return 0;
}
