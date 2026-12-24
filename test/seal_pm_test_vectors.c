#include <stdio.h>
#include <string.h>
#include <stdlib.h>

typedef struct {
    const char *name;
    const char *version;
    int valid;
} seal_pkg_t;

static int parse_pkg(const char *line, seal_pkg_t *out) {
    if (!line || !out) return 0;
    const char *sp = strchr(line, ' ');
    if (!sp) return 0;
    size_t nlen = (size_t)(sp - line);
    if (nlen == 0 || nlen > 64) return 0;
    for (size_t i = 0; i < nlen; i++) {
        char c = line[i];
        if (!((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '-' || c == '_')) return 0;
    }
    const char *ver = sp + 1;
    if (*ver == '\0') return 0;
    for (const char *p = ver; *p; p++) {
        if (!((*p >= '0' && *p <= '9') || *p == '.')) return 0;
    }
    memset(out, 0, sizeof(*out));
    out->name = line;
    out->version = ver;
    out->valid = 1;
    return 1;
}

int main(void) {
    seal_pkg_t p;
    if (!parse_pkg("seal-core 1.0.0", &p) || strcmp(p.name, "seal-core") != 0 || strcmp(p.version, "1.0.0") != 0) { printf("FAIL: valid pkg\n"); return 1; }
    if (parse_pkg("bad pkg 1.0", &p)) { printf("FAIL: space in name\n"); return 1; }
    if (parse_pkg("pkg 1.0.0-beta", &p)) { printf("FAIL: invalid version char\n"); return 1; }
    if (parse_pkg("pkg", &p)) { printf("FAIL: missing version\n"); return 1; }
    if (parse_pkg("", &p)) { printf("FAIL: empty string\n"); return 1; }
    if (parse_pkg(NULL, &p)) { printf("FAIL: null input\n"); return 1; }
    if (!parse_pkg("a-b_c 0.1", &p) || strcmp(p.name, "a-b_c") != 0 || strcmp(p.version, "0.1") != 0) { printf("FAIL: valid pkg 2\n"); return 1; }
    printf("PASS: all seal pm test vectors\n");
    return 0;
}
