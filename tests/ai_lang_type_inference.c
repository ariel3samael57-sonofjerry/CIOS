#include <stdio.h>
#include <string.h>

/* Stub for the AI lang type inference function under test */
int ai_lang_infer_type(const char *expr) {
    if (expr == NULL) return -1;
    if (strncmp(expr, "int", 3) == 0) return 1;
    if (strncmp(expr, "float", 5) == 0) return 2;
    if (strncmp(expr, "str", 3) == 0) return 3;
    return 0;
}

int main(void) {
    int failures = 0;

    /* Edge case: NULL input */
    if (ai_lang_infer_type(NULL) != -1) {
        printf("FAIL: NULL input should return -1\n");
        failures++;
    }

    /* Edge case: empty string */
    if (ai_lang_infer_type("") != 0) {
        printf("FAIL: empty string should return 0\n");
        failures++;
    }

    if (failures == 0) printf("PASS\n");
    return failures;
}
// AI lang type inference edge case test (paper only)
fn infer(x: i32) -> i32 { x + 1 }
fn main() {
    let a: i32 = 42;
    let b = infer(a);
    // expect: b : i32
}
