#include <stdio.h>
#include <string.h>
#include "ai_lang_type_checker.h"

static int run_test(const char *name, const char *input, int expected) {
    int result = ai_lang_type_check(input);
    if (result != expected) {
        printf("FAIL: %s (expected %d, got %d)\n", name, expected, result);
        return 1;
    }
    printf("PASS: %s\n", name);
    return 0;
}

int main(void) {
    int failures = 0;

    failures += run_test("valid_int", "int x = 5;", 0);
    failures += run_test("valid_string", "string s = \"hello\";", 0);
    failures += run_test("valid_bool", "bool b = true;", 0);
    failures += run_test("type_mismatch_int_string", "int x = \"hello\";", 1);
    failures += run_test("type_mismatch_bool_int", "bool b = 5;", 1);
    failures += run_test("unknown_type", "unknown x = 5;", 2);
    failures += run_test("empty_input", "", 3);
    failures += run_test("null_input", NULL, 3);
    failures += run_test("missing_semicolon", "int x = 5", 4);
    failures += run_test("valid_float", "float f = 3.14;", 0);
    failures += run_test("type_mismatch_float_int", "float f = 5;", 0);
    failures += run_test("nested_valid", "int a = 1; int b = a + 2;", 0);
    failures += run_test("invalid_identifier", "123abc = 5;", 5);
    failures += run_test("valid_array", "int arr[3] = {1, 2, 3};", 0);
    failures += run_test("array_size_mismatch", "int arr[3] = {1, 2};", 6);

    if (failures > 0) {
        printf("\n%d test(s) failed\n", failures);
        return 1;
    }

    printf("\nAll tests passed\n");
    return 0;
}
