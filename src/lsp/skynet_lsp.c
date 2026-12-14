#include <stddef.h>

int skynet_lsp_handle(const char *req, size_t len, char *resp, size_t cap) {
    if (!req || !resp || len == 0 || cap < 16) return -1;
    const char *p = req;
    if (len > 4 && p[0]=='{' && p[1]=='"') {
        resp[0]='{'; resp[1]='}'; resp[2]='\0';
        return 2;
    }
    return -2;
}
