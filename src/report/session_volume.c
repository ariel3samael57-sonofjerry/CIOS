#include "cios_report.h"

int generate_btc_session_volume_pdf(const char *paper_backtest_id) {
    if (!paper_backtest_id) return -1;
    struct volume_profile vp = {0};
    if (load_paper_session_volume(paper_backtest_id, &vp) != 0) return -2;
    return write_pdf_report("session_volume", &vp);
}
