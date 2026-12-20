#include <stdio.h>
#include <string.h>
#include "seal.h"

static int test_journal_hook_contract(void) {
    char buf[256];
    memset(buf, 0, sizeof(buf));
    
    /* Test 1: Hook should accept valid journal entry */
    int ret = seal_journal_hook("INFO", "test message", buf, sizeof(buf));
    if (ret != 0) {
        fprintf(stderr, "FAIL: seal_journal_hook returned %d for valid entry\n", ret);
        return 1;
    }
    
    /* Test 2: Buffer should contain formatted output */
    if (strlen(buf) == 0) {
        fprintf(stderr, "FAIL: journal hook produced empty buffer\n");
        return 1;
    }
    
    /* Test 3: Hook should reject NULL message */
    ret = seal_journal_hook("INFO", NULL, buf, sizeof(buf));
    if (ret == 0) {
        fprintf(stderr, "FAIL: seal_journal_hook accepted NULL message\n");
        return 1;
    }
    
    /* Test 4: Hook should reject NULL buffer */
    ret = seal_journal_hook("INFO", "test", NULL, 0);
    if (ret == 0) {
        fprintf(stderr, "FAIL: seal_journal_hook accepted NULL buffer\n");
        return 1;
    }
    
    printf("PASS: seal_journal_hook contract tests\n");
    return 0;
}

int main(void) {
    int failures = 0;
    failures += test_journal_hook_contract();
    if (failures > 0) {
        fprintf(stderr, "%d test(s) failed\n", failures);
        return 1;
    }
    return 0;
}
