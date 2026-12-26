#include <stdio.h>
#include <string.h>
#include <stdlib.h>

static int validate_manifest(const char *name, const char *version, const char *deps) {
    if (!name || !version || !deps) return 0;
    if (strlen(name) == 0 || strlen(name) > 64) return 0;
    if (strlen(version) == 0 || strlen(version) > 32) return 0;
    if (strlen(deps) > 256) return 0;
    return 1;
}

int main(void) {
    int failures = 0;

    if (!validate_manifest("core", "1.0.0", "")) {
        printf("FAIL: valid manifest rejected\n");
        failures++;
    }

    if (validate_manifest("", "1.0.0", "")) {
        printf("FAIL: empty name accepted\n");
        failures++;
    }

    if (validate_manifest("core", "", "")) {
        printf("FAIL: empty version accepted\n");
        failures++;
    }

    if (validate_manifest(NULL, "1.0.0", "")) {
        printf("FAIL: null name accepted\n");
        failures++;
    }

    char long_name[65];
    memset(long_name, 'a', 64);
    long_name[64] = '\0';
    if (validate_manifest(long_name, "1.0.0", "")) {
        printf("FAIL: name too long accepted\n");
        failures++;
    }

    if (failures == 0) {
        printf("PASS: all manifest tests passed\n");
    }
    return failures;
}
