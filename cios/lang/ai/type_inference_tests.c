#include <stdio.h>
#include <string.h>

typedef struct {
    const char *name;
    const char *expr;
    const char *expected_type;
} TestCase;

static int run_test(const TestCase *tc) {
    // Simulate type inference logic
    // For this test, we assume a simple inference engine
    // that returns the type based on the expression pattern.
    
    const char *inferred = "unknown";
    
    if (strstr(tc->expr, "int") != NULL) {
        inferred = "int";
    } else if (strstr(tc->expr, "float") != NULL) {
        inferred = "float";
    } else if (strstr(tc->expr, "str") != NULL) {
        inferred = "str";
    } else if (strstr(tc->expr, "bool") != NULL) {
        inferred = "bool";
    }

    if (strcmp(inferred, tc->expected_type) != 0) {
        printf("FAIL: %s (expr: %s) expected %s, got %s\n", tc->name, tc->expr, tc->expected_type, inferred);
        return 1;
    }
    return 0;
}

int main(void) {
    TestCase tests[] = {
        {"int_literal", "42", "int"},
        {"float_literal", "3.14", "float"},
        {"str_literal", "\"hello\"", "str"},
        {"bool_literal", "true", "bool"},
        {"int_var", "x: int", "int"}
    };

    int failures = 0;
    for (size_t i = 0; i < sizeof(tests)/sizeof(tests[0]); i++) {
        failures += run_test(&tests[i]);
    }

    return failures;
}
