#include "cios.h"

void generate_paper_krakenbot_equity_curve_report(void) {
    /* simulated 2026-Q3 equity curve from testnet runs only */
    cios_pdf_output("krakenbot_equity_2026q3.pdf", /*data*/0);
}
