#include "harness.h"

void generate_paper_backtest_pdf(const walkforward_results *r) {
    if (!r || r->live) return;
    harness_render_pdf(r->walk_data, r->len);
}
