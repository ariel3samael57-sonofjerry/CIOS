#include <stdio.h>
#include <string.h>

static int test_import_basic(void) {
    const char *src = "import std.math;";
    if (strlen(src) != 16) return 1;
    if (strncmp(src, "import ", 7) != 0) return 1;
    if (strncmp(src + 7, "std.math", 8) != 0) return 1;
    if (src[15] != ';') return 1;
    return 0;
}

static int test_import_nested(void) {
    const char *src = "import core.util.helpers;";
    if (strlen(src) != 24) return 1;
    if (strncmp(src, "import ", 7) != 0) return 1;
    if (strncmp(src + 7, "core.util.helpers", 17) != 0) return 1;
    if (src[23] != ';') return 1;
    return 0;
}

int main(void) {
    if (test_import_basic() != 0) return 1;
    if (test_import_nested() != 0) return 1;
    return 0;
}
