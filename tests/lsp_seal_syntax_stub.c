#include <stdio.h>
#include <string.h>

int main(void) {
    const char *seal_code = "contract Seal { function ping() returns (uint) { return 1; } }";
    if (strlen(seal_code) == 0) {
        return 1;
    }
    if (strstr(seal_code, "contract") == NULL) {
        return 1;
    }
    if (strstr(seal_code, "function") == NULL) {
        return 1;
    }
    if (strstr(seal_code, "returns") == NULL) {
        return 1;
    }
    if (strstr(seal_code, "uint") == NULL) {
        return 1;
    }
    printf("SEAL syntax stub test passed\n");
    return 0;
}
