#include <stdio.h>
#include <math.h>

typedef struct {
    double high;
    double low;
    double close;
} PaperBar;

typedef struct {
    double level;
    double price;
} FibLevel;

static double fib_ratio(int idx) {
    static const double ratios[] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};
    if (idx < 0 || idx > 6) return 0.0;
    return ratios[idx];
}

void generate_fib_levels(const PaperBar *bar, FibLevel *out) {
    if (!bar || !out) return;

    double range = bar->high - bar->low;
    if (range <= 0.0) {
        for (int i = 0; i < 7; i++) {
            out[i].level = fib_ratio(i);
            out[i].price = bar->close;
        }
        return;
    }

    for (int i = 0; i < 7; i++) {
        double r = fib_ratio(i);
        out[i].level = r;
        out[i].price = bar->high - (range * r);
    }
}

void print_fib_report(const FibLevel *levels) {
    if (!levels) return;
    printf("Fibonacci Retracement Levels:\n");
    for (int i = 0; i < 7; i++) {
        printf("  %.3f: %.4f\n", levels[i].level, levels[i].price);
    }
}
