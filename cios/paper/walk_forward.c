#include <stdio.h>
#include <string.h>

typedef struct {
    const char *name;
    double sharpe;
    double max_dd;
    int trades;
} Candidate;

void print_header(void) {
    printf("%-20s %10s %10s %8s\n", "Candidate", "Sharpe", "MaxDD", "Trades");
    printf("%-20s %10s %10s %8s\n", "------------------", "----------", "----------", "--------");
}

void print_row(const Candidate *c) {
    printf("%-20s %10.4f %10.4f %8d\n", c->name, c->sharpe, c->max_dd, c->trades);
}

int main(void) {
    Candidate candidates[] = {
        {"momentum_v1", 1.25, 0.05, 42},
        {"mean_revert_v2", 0.85, 0.08, 31},
        {"vol_target_v3", 1.10, 0.06, 55}
    };
    size_t n = sizeof(candidates) / sizeof(candidates[0]);

    print_header();
    for (size_t i = 0; i < n; i++) {
        print_row(&candidates[i]);
    }

    double best_sharpe = -1.0;
    const Candidate *best = NULL;
    for (size_t i = 0; i < n; i++) {
        if (candidates[i].sharpe > best_sharpe) {
            best_sharpe = candidates[i].sharpe;
            best = &candidates[i];
        }
    }

    if (best) {
        printf("\nBest: %s (Sharpe: %.4f)\n", best->name, best->sharpe);
    }

    return 0;
}
