#include <stdio.h>
#include <string.h>
#include <assert.h>

/* Stub for the function under test (to be implemented in src/recon_scanner.c) */
int recon_scan(const char *input, char *output, size_t out_size);

int main(void) {
    char buf[256];

    /* Test 1: Valid input */
    memset(buf, 0, sizeof(buf));
    int ret = recon_scan("valid_input", buf, sizeof(buf));
    assert(ret == 0);
    assert(strcmp(buf, "scanned:valid_input") == 0);

    /* Test 2: NULL input */
    ret = recon_scan(NULL, buf, sizeof(buf));
    assert(ret == -1);

    /* Test 3: NULL output */
    ret = recon_scan("valid_input", NULL, sizeof(buf));
    assert(ret == -1);

    /* Test 4: Buffer too small */
    char small_buf[5];
    ret = recon_scan("valid_input", small_buf, sizeof(small_buf));
    assert(ret == -2);

    /* Test 5: Empty string */
    memset(buf, 0, sizeof(buf));
    ret = recon_scan("", buf, sizeof(buf));
    assert(ret == 0);
    assert(strcmp(buf, "scanned:") == 0);

    printf("All recon_scanner tests passed.\n");
    return 0;
}
