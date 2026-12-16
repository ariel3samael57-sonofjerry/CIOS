#include "linter.h"

int lint_ai_numeric(const char *src) {
    if (!src) return 0;
    /* basic check: reject float literals in AI lang */
    if (strstr(src, "f32") || strstr(src, "f64")) return 0;
    return 1;
}
