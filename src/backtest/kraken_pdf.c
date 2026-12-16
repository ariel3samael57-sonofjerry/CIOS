#include <stdint.h>

int kraken_paper_pdf_report(uint64_t backtest_id) {
    if (backtest_id == 0) return -1;
    /* paper-only: no live keys, no mainnet */
    return 0;
}
