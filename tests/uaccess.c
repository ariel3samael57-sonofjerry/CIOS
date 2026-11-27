#include <stdio.h>
#include <stdint.h>
#include <string.h>

void test_copy_from_user(void) {
    uint8_t src[10] = {0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0A};
    uint8_t dst[10];
    size_t len = 5;

    if (copy_from_user(dst, src, len)) {
        printf("Test failed: copy_from_user returned non-zero\n");
        return;
    }

    if (memcmp(src, dst, len) != 0) {
        printf("Test failed: data mismatch\n");
        return;
    }

    printf("Test passed: copy_from_user successful\n");
}

void test_copy_to_user(void) {
    uint8_t src[10] = {0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0A};
    uint8_t dst[10];
    size_t len = 5;

    if (copy_to_user(dst, src, len)) {
        printf("Test failed: copy_to_user returned non-zero\n");
        return;
    }

    if (memcmp(src, dst, len) != 0) {
        printf("Test failed: data mismatch\n");
        return;
    }

    printf("Test passed: copy_to_user successful\n");
}

int main(void) {
    test_copy_from_user();
    test_copy_to_user();
    return 0;
}
