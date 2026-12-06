#include <stdio.h>
#include <string.h>
#include <stdlib.h>

typedef struct {
    const char *path;
    int line;
    const char *msg;
} HygieneIssue;

static int check_line(const char *line, size_t len, const char *path, int lineno, HygieneIssue *out) {
    if (len == 0) return 0;
    if (line[len - 1] == '\r') {
        out->path = path;
        out->line = lineno;
        out->msg = "CRLF line ending";
        return 1;
    }
    if (len > 0 && line[len - 1] == ' ') {
        out->path = path;
        out->line = lineno;
        out->msg = "Trailing whitespace";
        return 1;
    }
    return 0;
}

int lang_hygiene_scan(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) return -1;
    char buf[4096];
    int lineno = 0;
    int issues = 0;
    while (fgets(buf, sizeof(buf), f)) {
        lineno++;
        size_t len = strlen(buf);
        if (len > 0 && buf[len - 1] == '\n') len--;
        HygieneIssue issue;
        if (check_line(buf, len, path, lineno, &issue)) {
            fprintf(stderr, "%s:%d: %s\n", issue.path, issue.line, issue.msg);
            issues++;
        }
    }
    fclose(f);
    return issues;
}
