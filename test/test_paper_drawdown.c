#include <assert.h>
#include "../src/paper/drawdown.h"

int main(void) {
    drawdown_state_t s = {0};
    assert(paper_drawdown_update(&s, 100.0, 1) == 0);
    assert(paper_drawdown_update(&s, 90.0, 2) == 1);
    assert(paper_drawdown_duration(&s) == 1);
    assert(paper_drawdown_update(&s, 95.0, 3) == 0);
    assert(paper_drawdown_duration(&s) == 0);
    return 0;
}
