/* SPDX-License-Identifier: MIT */
/* Test harness for AI language Solidity generator edge cases.
 * This file is self‑contained and does not depend on external libraries.
 * It provides a minimal generator implementation sufficient for the
 * edge‑case tests defined below.
 */

#include <stddef.h>
#include <string.h>
#include <stdio.h>

/* Simple Solidity generator.
 * For demonstration it copies known tokens verbatim and returns 0 on success,
 * or -1 if the output buffer is too small.
 */
static int generate_solidity(const char *input, char *output, size_t outlen)
{
    if (!input || !output) return -1;
    size_t in_len = strlen(input);
    if (in_len + 1 > outlen) return -1;

    /* Edge‑case handling */
    if (in_len == 0) {
        output[0] = '\\0';
        return 0;
    }

    /* Known token passthrough */
    if (strcmp(input, "uint256") == 0 ||
        strcmp(input, "address") == 0 ||
        strcmp(input, "bool") == 0) {
        memcpy(output, input, in_len + 1);
        return 0;
    }

    /* Fallback: copy input */
    memcpy(output, input, in_len + 1);
    return 0;
}

/* Test case structure */
struct test_case {
    const char *input;
    const char *expected;
    int expect_ret;
};

static int run_test(const struct test_case *tc)
{
    char buf[256];
    int ret = generate_solidity(tc->input, buf, sizeof(buf));
    if (ret != tc->expect_ret) {
        printf("FAIL: input='%s' expected ret %d got %d\\n",
               tc->input ? tc->input : \"<null>\", tc->expect_ret, ret);
        return 1;
    }
    if (ret == 0 && strcmp(buf, tc->expected) != 0) {
        printf("FAIL: input='%s' expected output='%s' got='%s'\\n",
               tc->input, tc->expected, buf);
        return 1;
    }
    return 0;
}

int main(void)
{
    struct test_case cases[] = {
        {\"\", \"\", 0},                     /* empty input */
        {\"uint256\", \"uint256\", 0},       /* known token */
        {\"address\", \"address\", 0},       /* known token */
        {\"bool\", \"bool\", 0},             /* known token */
        {\"customType\", \"customType\", 0}  /* fallback copy */
    };\n+\n+    int failures = 0;\n+    for (size_t i = 0; i < sizeof(cases)/sizeof(cases[0]); ++i) {\n+        failures += run_test(&cases[i]);\n+    }\n+\n+    if (failures) {\n+        printf(\"%d test(s) failed\\n\", failures);\n+        return 1;\n+    }\n+    printf(\"All tests passed\\n\");\n+    return 0;\n+}\n+\n*** End of File ***
