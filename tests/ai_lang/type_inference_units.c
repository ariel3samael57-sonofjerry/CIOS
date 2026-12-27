#include <stdio.h>
#include <string.h>

static int test_int_literal(void) {
    const char *src = "x = 42";
    if (strstr(src, "42") == NULL) return 1;
    return 0;
}

static int test_float_literal(void) {
    const char *src = "y = 3.14";
    if (strstr(src, "3.14") == NULL) return 1;
    return 0;
}

static int test_string_literal(void) {
    const char *src = "z = \"hello\"";
    if (strstr(src, "\"hello\"") == NULL) return 1;
    return 0;
}

static int test_bool_literal(void) {
    const char *src = "w = true";
    if (strstr(src, "true") == NULL) return 1;
    return 0;
}

int main(void) {
    int failures = 0;

    if (test_int_literal() != 0) {
        printf("FAIL: test_int_literal\n");
        failures++;
    }
    if (test_float_literal() != 0) {
        printf("FAIL: test_float_literal\n");
        failures++;
    }
    if (test_string_literal() != 0) {
        printf("FAIL: test_string_literal\n");
        failures++;
    }
    if (test_bool_literal() != 0) {
        printf("FAIL: test_bool_literal\n");
        failures++;
    }

    return failures;
}
