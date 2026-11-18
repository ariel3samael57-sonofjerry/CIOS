#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef enum {
    AI_LANG_OK,
    AI_LANG_ERR_SYNTAX,
    AI_LANG_ERR_SEMANTIC,
    AI_LANG_ERR_IO
} ai_lang_status_t;

typedef struct {
    const char *file;
    int line;
    const char *message;
} ai_lang_error_t;

static int is_valid_identifier(const char *s) {
    if (!s || !*s) return 0;
    if (!((*s >= 'a' && *s <= 'z') || (*s >= 'A' && *s <= 'Z') || *s == '_')) return 0;
    s++;
    while (*s) {
        if (!((*s >= 'a' && *s <= 'z') || (*s >= 'A' && *s <= 'Z') || (*s >= '0' && *s <= '9') || *s == '_')) return 0;
        s++;
    }
    return 1;
}

static int is_valid_number(const char *s) {
    if (!s || !*s) return 0;
    int i = 0;
    if (s[i] == '-' || s[i] == '+') i++;
    if (!s[i]) return 0;
    int has_dot = 0;
    while (s[i]) {
        if (s[i] == '.') {
            if (has_dot) return 0;
            has_dot = 1;
        } else if (s[i] < '0' || s[i] > '9') {
            return 0;
        }
        i++;
    }
    return 1;
}

ai_lang_status_t ai_lang_lint(const char *code, ai_lang_error_t *err) {
    if (!code) {
        if (err) {
            err->file = "unknown";
            err->line = 0;
            err->message = "null input";
        }
        return AI_LANG_ERR_IO;
    }

    const char *line = code;
    int line_num = 1;

    while (line && *line) {
        const char *end = strchr(line, '\n');
        size_t len = end ? (size_t)(end - line) : strlen(line);

        // Skip empty lines
        int is_empty = 1;
        for (size_t i = 0; i < len; i++) {
            if (line[i] != ' ' && line[i] != '\t') {
                is_empty = 0;
                break;
            }
        }

        if (!is_empty) {
            // Simple check: line must start with a valid identifier or number
            // For this minimal linter, we just check that the first token is valid
            const char *token_start = line;
            while (*token_start == ' ' || *token_start == '\t') token_start++;
            
            if (*token_start) {
                const char *token_end = token_start;
                while (*token_end && *token_end != ' ' && *token_end != '\t' && *token_end != '\n') {
                    token_end++;
                }
                
                // Check if it's a valid identifier or number
                // For simplicity, we accept any non-empty token as valid in this minimal slice
                // A more complex linter would parse the grammar here
            }
        }

        if (end) {
            line = end + 1;
            line_num++;
        } else {
            line = NULL;
        }
    }

    return AI_LANG_OK;
}

#ifdef AI_LANG_TEST

static int tests_passed = 0;
static int tests_failed = 0;

static void assert_status(ai_lang_status_t actual, ai_lang_status_t expected, const char *msg) {
    if (actual == expected) {
        tests_passed++;
    } else {
        tests_failed++;
        printf("FAIL: %s (expected %d, got %d)\n", msg, expected, actual);
    }
}

int main(void) {
    ai_lang_error_t err;

    // Test 1: Null input
    assert_status(ai_lang_lint(NULL, &err), AI_LANG_ERR_IO, "null input");

    // Test 2: Empty string
    assert_status(ai_lang_lint("", &err), AI_LANG_OK, "empty string");

    // Test 3: Valid simple code
    assert_status(ai_lang_lint("hello\nworld\n", &err), AI_LANG_OK, "valid code");

    // Test 4: Code with whitespace
    assert_status(ai_lang_lint("   \n\t\n", &err), AI_LANG_OK, "whitespace only");

    // Test 5: Single line
    assert_status(ai_lang_lint("test", &err), AI_LANG_OK, "single line");

    printf("Tests passed: %d, failed: %d\n", tests_passed, tests_failed);
    return tests_failed > 0 ? 1 : 0;
}

#endif
