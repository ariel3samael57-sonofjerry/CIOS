#include <stdbool.h>
static bool infer_sc_type(const char *src) { return src && src[0]; }
int main(void) {
    if (!infer_sc_type("contract test {}")) return 1;
    return 0;
}
