/* Kelly optimal fraction calculator REPL utility (paper‑only) */
/* Compile with: gcc -std=c11 -Wall -Wextra -O2 -o kelly skynet/kelley.c */

#include <stdio.h>

/* Compute Kelly optimal fraction.
 * p: probability of winning (0 < p < 1)
 * b: net odds received on a win (b > 0)
 * Returns fraction of bankroll to wager.
 */
static double kelly_optimal(double p, double b)
{
    double q = 1.0 - p;
    return (b * p - q) / b;
}

int main(void)
{
    double p, b;
    while (1) {
        /* Prompt user */
        if (printf("Enter probability p and odds b (e.g., 0.55 2.0): ") < 0)
            break;
        fflush(stdout);

        /* Read two doubles */
        if (scanf("%lf %lf", &p, &b) != 2)
            break;

        double f = kelly_optimal(p, b);
        printf("Kelly fraction: %f\n", f);
    }
    return 0;
}
