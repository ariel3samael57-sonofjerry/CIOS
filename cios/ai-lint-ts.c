#include <stdio.h>
#include <string.h>

int cios_lint_ts(const char *src, size_t len) {
    if (!src || len == 0) return 0;

    int errors = 0;
    size_t i = 0;

    while (i < len) {
        if (src[i] == '/' && i + 1 < len && src[i + 1] == '/') {
            while (i < len && src[i] != '\n') i++;
            continue;
        }

        if (src[i] == '/' && i + 1 < len && src[i + 1] == '*') {
            i += 2;
            while (i + 1 < len && !(src[i] == '*' && src[i + 1] == '/')) i++;
            if (i + 1 >= len) {
                errors++;
                break;
            }
            i += 2;
            continue;
        }

        if (src[i] == '"' || src[i] == '\'' || src[i] == '`') {
            char quote = src[i];
            i++;
            while (i < len && src[i] != quote) {
                if (src[i] == '\\' && i + 1 < len) i++;
                i++;
            }
            if (i >= len) {
                errors++;
                break;
            }
            i++;
            continue;
        }

        i++;
    }

    return errors;
}
