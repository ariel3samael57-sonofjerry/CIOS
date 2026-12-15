#include <string.h>

int validate_csv_header(const char *line) {
    const char *req[] = {"id","ts","val",NULL};
    char buf[256];
    strncpy(buf, line, sizeof(buf)-1);
    buf[sizeof(buf)-1] = 0;
    char *tok = strtok(buf, ",");
    for (int i=0; req[i]; i++) {
        if (!tok || strcmp(tok, req[i]) != 0) return 0;
        tok = strtok(NULL, ",");
    }
    return 1;
}
