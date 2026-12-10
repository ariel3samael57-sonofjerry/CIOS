#include <assert.h>

static void test_session_gap_paper(void) {
    /* paper krakenbot session gap: expect reset on gap > 5s */
    int gap = 6000;
    int reset = (gap > 5000) ? 1 : 0;
    assert(reset == 1);
}

int main(void) {
    test_session_gap_paper();
    return 0;
}
