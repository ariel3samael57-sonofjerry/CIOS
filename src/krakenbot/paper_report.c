#include <stdio.h>
void add_fib_retrace(double high, double low) {
    double levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};
    for (int i = 0; i < 7; i++) {
        double price = high - (high - low) * levels[i];
        printf("FIB %.3f: %.2f\n", levels[i], price);
    }
}
