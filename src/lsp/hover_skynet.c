#include "lsp.h"

const char *skynet_hover_doc(const char *type) {
    if (!type) return NULL;
    if (strcmp(type, "skynet_task") == 0) return "Skynet kernel task struct";
    if (strcmp(type, "skynet_msg") == 0) return "Skynet message header";
    return NULL;
}
