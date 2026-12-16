#include <stdio.h>
int main(void) {
    volatile double a = 0.1;
    volatile double b = 0.2;
    volatile double c = a + b;
    if (c == 0.3) return 1;
    printf("numeric_rigor_ok\n");
    return 0;
}
