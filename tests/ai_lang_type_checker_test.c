// Unit-test harness for AI-lang type-checker edge cases
// Runs in CI only, no external dependencies.
#include <stddef.h>
#include <stdint.h>

// Forward declaration of the type-checker entry point.
// The actual implementation is provided elsewhere in the project.
extern int ai_lang_type_check(const char *source, char *error_buf, size_t error_buf_len);

// Simple assertion macro for freestanding environment.
static void assert(int condition, const char *msg) {
    if (!condition) {
        // In freestanding mode we cannot use stdio; trigger a trap.
        __builtin_trap();
    }
}

// Test case structure.
typedef struct {
    const char *source;
    int expected_result; // 0 = success, non-zero = error
} test_case_t;

// Edge case test vectors.
static const test_case_t tests[] = {
    // Nullable type misuse
    { "let x: int? = null; let y: int = x;", 1 },
    // Recursive generic without base case
    { "type List<T> = { head: T, tail: List<T> };", 1 },
    // Correct nullable usage
    { "let x: int? = null; if (x != null) { let y: int = x; }", 0 },
    // Simple valid program
    { "let a: int = 5; let b: int = a + 2;", 0 },
};

int main(void) {
    char errbuf[256];
    for (size_t i = 0; i < sizeof(tests)/sizeof(tests[0]); ++i) {
        int res = ai_lang_type_check(tests[i].source, errbuf, sizeof(errbuf));
        assert(res == tests[i].expected_result, tests[i].source);
    }
    return 0;
}
