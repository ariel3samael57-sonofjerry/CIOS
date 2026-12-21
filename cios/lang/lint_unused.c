#include <stdio.h>
#include <string.h>

int cios_lint_unused(const char *src, size_t len) {
    if (!src || len == 0) return 0;
    int issues = 0;
    size_t i = 0;
    while (i < len) {
        if (src[i] == 'i' && i + 5 < len && memcmp(&src[i], "int ", 4) == 0) {
            size_t j = i + 4;
            while (j < len && (src[j] == ' ' || src[j] == '\t')) j++;
            size_t start = j;
            while (j < len && (src[j] >= 'a' && src[j] <= 'z' || src[j] >= 'A' && src[j] <= 'Z' || src[j] >= '0' && src[j] <= '9' || src[j] == '_')) j++;
            if (j > start) {
                size_t name_len = j - start;
                int found = 0;
                for (size_t k = j; k < len; k++) {
                    if (memcmp(&src[k], &src[start], name_len) == 0) { found = 1; break; }
                }
                if (!found) issues++;
            }
            i = j;
        } else {
            i++;
        }
    }
    return issues;
}
