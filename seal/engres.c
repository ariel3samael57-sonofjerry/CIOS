#include "cios.h"

/* ENGRES dataset loader stub */
int engres_load(const char *p, void *b, size_t n)
{
	(void)p;
	(void)b;
	(void)n;
	return 0;
}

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
