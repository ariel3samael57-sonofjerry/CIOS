#include <stdbool.h>
#include <stddef.h>

bool cios_numerics_la_test(void) {
    /* minimal harness: identity multiply check */
    double a[4] = {1.0, 0.0, 0.0, 1.0};
    double b[4] = {2.0, 3.0, 4.0, 5.0};
    double r[4] = {0};
    for (size_t i = 0; i < 2; i++)
        for (size_t j = 0; j < 2; j++)
            for (size_t k = 0; k < 2; k++)
                r[i*2+j] += a[i*2+k] * b[k*2+j];
    return r[0]==2.0 && r[3]==5.0;
}
