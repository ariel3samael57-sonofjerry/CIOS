#include "cios.h"

int test_paper_walkforward_pdf(void) {
    pdf_t p = {0};
    walkforward_result r = paper_walkforward(&p, 100, 10);
    return r.pdf_pages > 0 && r.sharpe > 0.0 ? 0 : 1;
}

int main(void) {
    return test_paper_walkforward_pdf();
}
