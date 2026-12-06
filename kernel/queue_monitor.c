#include <stdbool.h>
bool queue_monitor(uint32_t runnable, uint32_t claimable, bool doc_gate, bool deps_ready) {
    if (doc_gate && deps_ready && claimable == 0 && runnable > 0) return true;
    return false;
}

#ifdef TEST
#include <assert.h>
int main(void) {
    assert(queue_monitor(34, 0, true, true) == true);
    assert(queue_monitor(34, 5, true, true) == false);
    assert(queue_monitor(0, 0, true, true) == false);
    return 0;
}
#endif
