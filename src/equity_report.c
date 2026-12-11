#include <stdio.h>

void generate_equity_curve_report(void) {
    const char *strategies[10] = {
        "paper1", "paper2", "paper3", "paper4", "paper5",
        "paper6", "paper7", "paper8", "paper9", "paper10"
    };
    for (int i = 0; i < 10; i++) {
        printf("Strategy: %s Equity: 10000.0\n", strategies[i]);
    }
}

int main(void) {
    generate_equity_curve_report();
    return 0;
}
