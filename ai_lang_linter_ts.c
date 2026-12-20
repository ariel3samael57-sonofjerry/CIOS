/* Simple TypeScript linter stub for CI tests */
#include <stddef.h>

/* 
 * lint_ts - analyze TypeScript source code.
 * @code: null-terminated string containing the source.
 * @issues: output pointer to an array of issue strings (NULL if none).
 * @count: output number of issues.
 *
 * Returns 0 on success. Currently always reports no issues.
 */
int lint_ts(const char *code, const char ***issues, size_t *count) {
    (void)code; /* unused */
    if (issues) {
        *issues = NULL;
    }
    if (count) {
        *count = 0;
    }
    return 0;
}
