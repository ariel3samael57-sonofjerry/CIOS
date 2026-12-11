/* TCP socket stub skeleton (paper/testnet only) */
int tcp_socket_create(void) { return -1; }
int tcp_socket_connect(int fd, const char *host, int port) { (void)fd; (void)host; (void)port; return -1; }
int tcp_socket_send(int fd, const void *buf, int len) { (void)fd; (void)buf; (void)len; return -1; }
int tcp_socket_recv(int fd, void *buf, int len) { (void)fd; (void)buf; (void)len; return -1; }
void tcp_socket_close(int fd) { (void)fd; }
