#include <stdio.h>

static int rsi_filter(int p[], int n) {
    return (p[0] > 30 && p[1] > 30 && p[2] > 30) ? 1 : 0;
}

int main(void) {
    int prices[3] = {35, 40, 45};
    printf("%d\n", rsi_filter(prices, 3));
    return 0;
}
