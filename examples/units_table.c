#include <stdint.h>
static int64_t units_table[4][2] = {
    {1000, 1}, {1, 1000}, {144, 1}, {1, 144}
};
int64_t skynet_fp_convert(int64_t v, int idx) {
    return (v * units_table[idx][0]) / units_table[idx][1];
}
