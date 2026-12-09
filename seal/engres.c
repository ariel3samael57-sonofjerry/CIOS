#include "cios.h"

int engres_calc(int a, int b, char op) {
    if (op == '+') return a + b;
    if (op == '-') return a - b;
    if (op == '*') return a * b;
    if (op == '/') return b ? a / b : 0;
    return 0;
}

int main(void) {
    return engres_calc(2, 3, '+');
}
