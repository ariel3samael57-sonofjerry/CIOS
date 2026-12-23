#include <stdio.h>
#include <string.h>

int cios_lsp_highlight(const char *code, char *out, size_t out_size) {
    if (!code || !out || out_size == 0) return -1;
    size_t len = strlen(code);
    if (len + 1 > out_size) return -1;
    strcpy(out, code);
    return 0;
}

int main(void) {
    char buf[256];
    return cios_lsp_highlight("int x;", buf, sizeof(buf));
}
