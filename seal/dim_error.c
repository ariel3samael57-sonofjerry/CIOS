#include "seal.h"

void dim_error(const char *op, int d1, int d2) {
    if (d1 != d2) {
        seal_log("DIMERR %s %d != %d\n", op, d1, d2);
        seal_abort();
    }
}
