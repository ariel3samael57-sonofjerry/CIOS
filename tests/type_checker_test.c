/* Test harness for AI language type checker */
#include <stdio.h>
#include "type_checker.h"

static int run_test(const char *src, int expected) {
    int result = check_type(src);
    if (result != expected) {
        printf("FAIL: \"%s\" expected %d got %d\n", src, expected, result);
        return 1;
    }
    printf("PASS: \"%s\"\n", src);
    return 0;
}

int main(void) {
    int failures = 0;
    /* Add test cases below */
    failures += run_test("let x: int = 5;", 0);
    failures += run_test("let x: int = true;", 1);
    failures += run_test("fn add(a: int, b: int) -> int { a + b }", 0);
    failures += run_test("fn add(a: int, b: int) -> int { a + \"b\" }", 1);
    return failures;
}

