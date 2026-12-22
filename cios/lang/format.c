#include <stdio.h>
#include <string.h>

int cios_format(const char *src, char *out, size_t out_len) {
    if (!src || !out || out_len == 0) return -1;
    size_t o = 0;
    int in_str = 0;
    for (size_t i = 0; src[i] && o < out_len - 1; i++) {
        char c = src[i];
        if (c == '"') {
            in_str = !in_str;
            out[o++] = c;
        } else if (in_str) {
            out[o++] = c;
        } else if (c == ' ' || c == '\t') {
            if (o > 0 && out[o-1] != ' ') out[o++] = ' ';
        } else if (c == '\n') {
            out[o++] = '\n';
        } else {
            out[o++] = c;
        }
    }
    out[o] = '\0';
    return (int)o;
}

int main(void) {
    const char *src = "  let   x = 1 ;\n  let y = \"  hi  \" ;\n";
    char buf[256];
    int n = cios_format(src, buf, sizeof(buf));
    if (n < 0) return 1;
    const char *exp = "let x = 1 ;\nlet y = \"  hi  \" ;\n";
    if (strcmp(buf, exp) != 0) {
        fprintf(stderr, "FAIL: got '%s' expected '%s'\n", buf, exp);
        return 1;
    }
    return 0;
}
