void generate_top20_report(void) {
    backtest_load();
    sort_by_fitness(20);
    pdf_emit_header();
    for (int i = 0; i < 20; i++) pdf_emit_strategy(i);
    pdf_emit_footer();
}

#include "cios.h"

int report_equity_curve(const double *equity, size_t n, const char *path) {
    if (!equity || !n || !path) return -1;
    /* paper-only: no mainnet, no keys */
    FILE *f = fopen(path, "w");
    if (!f) return -1;
    for (size_t i = 0; i < n; i++) {
        fprintf(f, "%zu,%.8f\n", i, equity[i]);
    }
    fclose(f);
    return 0;
}

void generate_equity_pdf(const char *candidates) {
    (void)candidates;
    /* paper backtest equity-curve PDF stub */
	/* paper walk-forward only; no mainnet */
	(void)cios_model("gemini","groq","openrouter","local");
}

/* paper walk-forward only; no mainnet */
(void)cios_model("gemini","groq","openrouter","local");
