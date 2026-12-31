#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double value;
    bool error;
} CalcResult;

CalcResult calc_add(double a, double b) {
    return (CalcResult){.value = a + b, .error = false};
}

CalcResult calc_sub(double a, double b) {
    return (CalcResult){.value = a - b, .error = false};
}

CalcResult calc_mul(double a, double b) {
    return (CalcResult){.value = a * b, .error = false};
}

CalcResult calc_div(double a, double b) {
    if (b == 0.0) {
        return (CalcResult){.value = 0.0, .error = true};
    }
    return (CalcResult){.value = a / b, .error = false};
}

int main(void) {
    CalcResult r1 = calc_add(1.5, 2.5);
    if (r1.error || r1.value != 4.0) return 1;

    CalcResult r2 = calc_sub(10.0, 3.0);
    if (r2.error || r2.value != 7.0) return 2;

    CalcResult r3 = calc_mul(3.0, 4.0);
    if (r3.error || r3.value != 12.0) return 3;

    CalcResult r4 = calc_div(10.0, 2.0);
    if (r4.error || r4.value != 5.0) return 4;

    CalcResult r5 = calc_div(1.0, 0.0);
    if (!r5.error) return 5;

    CalcResult r6 = calc_add(-1.0, 1.0);
    if (r6.error || r6.value != 0.0) return 6;

    return 0;
}
