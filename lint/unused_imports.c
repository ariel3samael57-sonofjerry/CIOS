#include <stdio.h>
#include <string.h>

typedef struct {
    const char *name;
    int used;
} Import;

int lint_unused_imports(const char *code, size_t len, Import *imports, int max_imports) {
    if (!code || !imports || max_imports <= 0) return -1;

    int count = 0;
    const char *p = code;
    const char *end = code + len;

    while (p < end && count < max_imports) {
        if (strncmp(p, "import ", 7) == 0) {
            p += 7;
            const char *start = p;
            while (p < end && *p != '\n' && *p != '\r' && *p != ';' && *p != ' ') p++;
            size_t name_len = p - start;
            if (name_len > 0 && name_len < 256) {
                imports[count].name = start;
                imports[count].used = 0;
                count++;
            }
        } else {
            p++;
        }
    }

    for (int i = 0; i < count; i++) {
        const char *name = imports[i].name;
        size_t nlen = strlen(name);
        const char *scan = code;
        while ((scan = memchr(scan, ' ', len - (scan - code))) != NULL) {
            if (strncmp(scan, name, nlen) == 0 && (scan[nlen] == ' ' || scan[nlen] == '\n' || scan[nlen] == '\r' || scan[nlen] == ';' || scan[nlen] == '\0')) {
                imports[i].used = 1;
                break;
            }
            scan++;
        }
    }

    return count;
}
