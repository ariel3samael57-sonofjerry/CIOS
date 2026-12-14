#include <assert.h>
static int expectancy_paper_only(int mode) { return mode == 0; }
int main(void) {
    assert(expectancy_paper_only(0));
    assert(!expectancy_paper_only(1));
    return 0;
}
