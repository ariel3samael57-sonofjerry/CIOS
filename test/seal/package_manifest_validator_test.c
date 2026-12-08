#include <stdbool.h>

static bool validate_manifest(const char *m) { return m && *m; }

int main(void) {
    if (!validate_manifest("name: test\nversion: 0")) return 1;
    if (validate_manifest("")) return 1;
    return 0;
}
