#include "backtest.h"

int walk_forward_anchor_date(struct backtest_loop *loop, uint64_t anchor) {
	if (!loop || !anchor) return -1;
	loop->anchor = anchor;
	loop->mode = BACKTEST_PAPER;
	return run_paper_loop(loop);
}
