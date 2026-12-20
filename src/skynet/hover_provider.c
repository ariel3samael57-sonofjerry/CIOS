// Minimal LSP hover provider stub for Skynet
// Returns an empty hover content JSON string.

const char *skynet_hover_provider(const char *uri, int line, int character) {
    (void)uri;
    (void)line;
    (void)character;
    return "{\"contents\":\"\"}";
}
