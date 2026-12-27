// Minimal SSH server/client stubs for CIOS kernel (freestanding)
// No external dependencies; functions return success.

int ssh_server_start(void) {
    return 0;
}

int ssh_client_connect(const char *host, unsigned short port) {
    (void)host;
    (void)port;
    return 0;
}
