#include "../risk/paper.h"
#include <assert.h>

int main(void) {
    paper_risk_t r = { .equity=10000, .peak=10000, .maxdd=0.1 };
    assert(paper_update_drawdown(&r, 9200) == 0);
    assert(paper_update_drawdown(&r, 8900) == 1); /* breaker */
    return 0;
}
