#include <stdio.h>
#include <string.h>

typedef struct {
    int line;
    int col;
    const char *msg;
} Diagnostic;

int cios_lint(const char *src, Diagnostic *out, int max) {
    int n = 0;
    int line = 1;
    int col = 0;
    for (const char *p = src; *p; p++) {
        if (*p == '\n') { line++; col = 0; continue; }
        col++;
        if (*p == '\t') {
            if (n < max) {
                out[n].line = line;
                out[n].col = col;
                out[n].msg = "no-tabs";
                n++;
            }
        }
        if (*p == ' ' && p[1] == ' ') {
            if (n < max) {
                out[n].line = line;
                out[n].col = col;
                out[n].msg = "double-space";
                n++;
            }
        }
    }
    return n;
}

int cios_format(const char *src, char *buf, int size) {
    int i = 0;
    for (const char *p = src; *p && i < size - 1; p++) {
        if (*p == '\t') buf[i++] = ' ';
        else if (*p == ' ' && p[1] == ' ') continue;
        else buf[i++] = *p;
    }
    buf[i] = '\0';
    return i;
}
