#include <assert.h>
static int consec = 0;
static int limit = 3;
int update_loss(int loss) {
    if (loss) consec++; else consec=0;
    return consec > limit;
}
int main(void) {
    assert(!update_loss(1));
    assert(!update_loss(1));
    assert(!update_loss(1));
    assert(update_loss(1));
    return 0;
}
