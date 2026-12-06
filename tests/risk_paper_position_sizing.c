#include <stdbool.h>
static double max_adverse_excursion(double entry, double low) {
    double exc = entry - low;
    return exc > 0.0 ? exc : 0.0;
}
bool test_paper_mae(void) {
    return max_adverse_excursion(100.0, 92.0) == 8.0;
}

double kelly_paper(double p, double b) {
    double q = 1.0 - p;
    if (b <= 0.0) return 0.0;
    return (b * p - q) / b;
}
