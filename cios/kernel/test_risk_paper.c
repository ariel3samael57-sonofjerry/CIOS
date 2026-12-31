#include <assert.h>
#include "risk_paper.h"

int main(void) {
    PaperRiskState s;
    paper_risk_init(&s, 3);

    assert(paper_risk_on_trade_result(&s, false) == true);
    assert(paper_risk_on_trade_result(&s, true) == true);
    assert(paper_risk_on_trade_result(&s, true) == true);
    assert(paper_risk_on_trade_result(&s, true) == false);
    assert(paper_risk_is_halted(&s) == true);
    assert(paper_risk_on_trade_result(&s, false) == false);

    paper_risk_reset(&s);
    assert(paper_risk_is_halted(&s) == false);
    assert(paper_risk_on_trade_result(&s, true) == true);

    return 0;
}
