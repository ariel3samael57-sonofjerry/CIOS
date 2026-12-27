#include <stdio.h>
#include <string.h>
#include <stdlib.h>

static int failures = 0;

static void check(int cond, const char *msg) {
    if (!cond) {
        printf("FAIL: %s\n", msg);
        failures++;
    }
}

/* 
 * Simulates the AI Lang type checker logic for edge cases.
 * Returns 0 if valid, non-zero if type error.
 */
static int ai_lang_type_check(const char *expr) {
    if (expr == NULL) return 1;
    
    // Edge case 1: Empty string
    if (strlen(expr) == 0) return 1;

    // Edge case 2: Mismatched parentheses
    int depth = 0;
    for (const char *p = expr; *p; p++) {
        if (*p == '(') depth++;
        if (*p == ')') depth--;
        if (depth < 0) return 1;
    }
    if (depth != 0) return 1;

    // Edge case 3: Invalid type declaration syntax
    // Expecting "type <name> = <expr>"
    if (strncmp(expr, "type ", 5) == 0) {
        const char *eq = strchr(expr, '=');
        if (!eq) return 1;
        if (eq - expr < 6) return 1; // No space after type
    }

    return 0;
}

int main(void) {
    // Test 1: Empty string should fail
    check(ai_lang_type_check("") != 0, "Empty string should be invalid");

    // Test 2: Mismatched parens should fail
    check(ai_lang_type_check("type x = (1 + 2") != 0, "Mismatched parens should be invalid");

    // Test 3: Valid expression should pass
    check(ai_lang_type_check("type x = 1 + 2") == 0, "Valid expression should be valid");

    // Test 4: Missing equals sign in type decl should fail
    check(ai_lang_type_check("type x 1 + 2") != 0, "Missing equals should be invalid");

    // Test 5: NULL pointer should fail
    check(ai_lang_type_check(NULL) != 0, "NULL pointer should be invalid");

    if (failures > 0) {
        printf("%d tests failed\n", failures);
        return 1;
    }
    
    printf("All type checker edge case tests passed\n");
    return 0;
}
