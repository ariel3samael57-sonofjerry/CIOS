#include <stddef.h>

static const char *skynet_types[] = {
    "Tensor", "Graph", "Node", "Edge", NULL
};

const char *lsp_hover_skynet(const char *ident) {
    for (size_t i = 0; skynet_types[i]; i++)
        if (ident && __builtin_strcmp(ident, skynet_types[i]) == 0)
            return "Skynet type: immutable DAG node";
    return NULL;
}
#include <stddef.h>

const char *skynet_hover(const char *kw) {
    if (!kw) return NULL;
    /* TODO: keyword table for Skynet LSP */
    return NULL;
}
#include <stddef.h>

const char *skynet_hover_doc(const char *kw) {
    (void)kw;
    return NULL; /* stub: Skynet keyword hover docs */
}
