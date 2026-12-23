/* AI language LSP syntax stub for host editor */
#include <stddef.h>

/* Minimal LSP request/response structures */
typedef struct {
    const char *method;
    const char *params;
} lsp_request_t;

typedef struct {
    int id;
    const char *result;
} lsp_response_t;

/* Stub handler: returns empty result for any request */
static lsp_response_t handle_lsp_request(const lsp_request_t *req) {
    (void)req;
    lsp_response_t resp = {0, ""};
    return resp;
}

/* Entry point called by host editor */
void ai_lang_lsp_process(const char *msg) {
    /* In a real implementation, parse JSON-RPC message */
    (void)msg;
    /* No operation */
}
