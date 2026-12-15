#include <stdbool.h>

bool linalg_type_check_harness(void) {
    int dims[2] = {2, 2};
    return dims[0] == dims[1];
}
