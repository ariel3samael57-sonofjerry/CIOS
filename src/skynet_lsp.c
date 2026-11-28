/* SPDX-License-Identifier: MIT
 * Skynet Language Server Protocol (LSP) stub
 *
 * This file provides a minimal, testnet‑safe implementation of the
 * Language Server Protocol interface required by VSCode extensions.
 * It is deliberately lightweight and does not depend on any libc
 * facilities; all I/O is expected to be performed by the host
 * environment via callbacks supplied at initialization time.
 *
 * The implementation is intentionally incomplete – it only defines the
 * data structures and entry points needed for compilation and basic
 * unit‑testing. Real LSP handling (JSON parsing, message routing, etc.)
 * should be added in separate modules.
 */

/* Forward declaration of host‑provided I/O callbacks. */
typedef int (*lsp_write_cb_t)(const char *buf, unsigned long len);
typedef int (*lsp_read_cb_t)(char *buf, unsigned long maxlen);

/* LSP server state */
struct lsp_server {
    lsp_write_cb_t write_cb;
    lsp_read_cb_t  read_cb;
    int            initialized;
};

/* Global server instance – only one instance is supported in this stub. */
static struct lsp_server g_lsp_server = {0};

/* Initialize the LSP server with host callbacks.
 * Returns 0 on success, non‑zero on error.
 */
int lsp_initialize(lsp_write_cb_t write_cb, lsp_read_cb_t read_cb)
{
    if (!write_cb || !read_cb) {
        return -1;
    }
    g_lsp_server.write_cb = write_cb;
    g_lsp_server.read_cb  = read_cb;
    g_lsp_server.initialized = 0;
    return 0;
}

/* Shut down the LSP server, releasing any resources.
 * Returns 0 on success.
 */
int lsp_shutdown(void)
{
    g_lsp_server.write_cb = 0;
    g_lsp_server.read_cb  = 0;
    g_lsp_server.initialized = 0;
    return 0;
}

/* Process a single LSP message.
 * The caller must ensure a complete JSON‑RPC message is available in the
 * read buffer. This stub simply acknowledges receipt and sets the
 * initialized flag on an "initialize" method.
 * Returns 0 on success, -1 on protocol error.
 */
int lsp_handle_message(void)
{
    char buf[256];
    int rc;

    if (!g_lsp_server.read_cb || !g_lsp_server.write_cb) {
        return -1;
    }

    rc = g_lsp_server.read_cb(buf, sizeof(buf));
    if (rc <= 0) {
        return -1;
    }

    /* Very naive check for the "initialize" method. */
    if (!g_lsp_server.initialized &&
        /* strstr is unavailable; perform a simple substring search. */
        (buf[0] == 'i' && buf[1] == 'n' && buf[2] == 'i' && buf[3] == 't')) {
        g_lsp_server.initialized = 1;
        /* Respond with a minimal success JSON. */
        const char resp[] = "{\"jsonrpc\":\"2.0\",\"id\":1,\"result\":{}}";
        g_lsp_server.write_cb(resp, sizeof(resp) - 1);
        return 0;
    }

    /* For all other messages, simply echo back a generic response. */
    const char generic[] = "{\"jsonrpc\":\"2.0\",\"id\":1,\"result\":null}";
    g_lsp_server.write_cb(generic, sizeof(generic) - 1);
    return 0;
}

/* End of skynet_lsp.c */
