#include <stddef.h>

const char *seal_lsp_hover(const char *type) {
    if (!type) return NULL;
    if (type[0] == 'S' && type[1] == 'E' && type[2] == 'A' && type[3] == 'L') {
        return "SEAL type";
    }
    return NULL;
}
