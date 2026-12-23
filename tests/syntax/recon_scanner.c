#include <stdio.h>
#include <string.h>

int main(void) {
    const char *input = "recon scan target=example.com";
    if (strstr(input, "recon") == NULL || strstr(input, "scan") == NULL) {
        return 1;
    }
    if (strstr(input, "target=") == NULL) {
        return 1;
    }
    return 0;
}
