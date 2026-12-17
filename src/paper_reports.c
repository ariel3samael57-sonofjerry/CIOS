#include <stdint.h>

void paper_report_histograms(double *profits, size_t n, uint32_t *wins) {
    double pf = 0.0;
    for (size_t i = 0; i < n; i++) pf += profits[i] > 0 ? profits[i] : 0;
    double loss = 0.0;
    for (size_t i = 0; i < n; i++) loss += profits[i] < 0 ? -profits[i] : 0;
    pf = loss > 0 ? pf / loss : 0.0;
    uint32_t wr = 0;
    for (size_t i = 0; i < n; i++) wr += wins[i];
    wr = n > 0 ? (wr * 100) / n : 0;
    (void)pf; (void)wr;
}
