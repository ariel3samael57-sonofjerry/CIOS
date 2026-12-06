#include <stdio.h>
#include <math.h>

typedef struct {
    double total_return;
    double max_drawdown;
    double annualized_return;
} PaperMetrics;

double calmar_ratio(const PaperMetrics *m) {
    if (m == NULL) return 0.0;
    if (m->max_drawdown == 0.0) {
        return (m->annualized_return > 0.0) ? INFINITY : 0.0;
    }
    return m->annualized_return / fabs(m->max_drawdown);
}

void print_paper_report(const char *label, const PaperMetrics *m) {
    if (label == NULL || m == NULL) return;
    double calmar = calmar_ratio(m);
    printf("=== Paper Krakenbot Report: %s ===\n", label);
    printf("Total Return:      %.4f%%\n", m->total_return * 100.0);
    printf("Annualized Return: %.4f%%\n", m->annualized_return * 100.0);
    printf("Max Drawdown:      %.4f%%\n", m->max_drawdown * 100.0);
    printf("Calmar Ratio:      %.4f\n", calmar);
    printf("================================\n");
}

int main(void) {
    PaperMetrics m = {
        .total_return = 0.15,
        .max_drawdown = -0.05,
        .annualized_return = 0.18
    };
    print_paper_report("TESTNET-2026-12", &m);
    return 0;
}
