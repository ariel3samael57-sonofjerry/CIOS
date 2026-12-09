#include <stddef.h>

int seal_complete(const char *prefix, char **out, int max) {
    static const char *kw[] = {"seal", "if", "let", "fn", NULL};
    int n = 0;
    for (int i = 0; kw[i] && n < max; i++) {
        if (prefix[0] == '\0' || kw[i][0] == prefix[0]) out[n++] = (char*)kw[i];
    }
    return n;
}
