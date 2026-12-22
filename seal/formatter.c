#include <stdio.h>
#include <string.h>

typedef struct {
    char *buf;
    size_t len;
    size_t cap;
} FmtBuf;

static int fmt_append(FmtBuf *b, const char *s, size_t n) {
    if (b->len + n + 1 > b->cap) return -1;
    memcpy(b->buf + b->len, s, n);
    b->buf[b->len + n] = '\0';
    b->len += n;
    return 0;
}

int seal_format(const char *src, char *out, size_t out_cap) {
    FmtBuf b = { .buf = out, .len = 0, .cap = out_cap };
    const char *p = src;
    int indent = 0;

    while (*p) {
        while (*p == ' ' || *p == '\t') p++;
        if (*p == '\n') {
            if (fmt_append(&b, "\n", 1) != 0) return -1;
            p++;
            continue;
        }
        if (*p == '{') {
            if (fmt_append(&b, " {\n", 3) != 0) return -1;
            indent++;
            p++;
            continue;
        }
        if (*p == '}') {
            indent--;
            if (fmt_append(&b, "\n", 1) != 0) return -1;
            for (int i = 0; i < indent; i++) {
                if (fmt_append(&b, "  ", 2) != 0) return -1;
            }
            if (fmt_append(&b, "}", 1) != 0) return -1;
            p++;
            continue;
        }
        if (fmt_append(&b, p, 1) != 0) return -1;
        p++;
    }
    return 0;
}
