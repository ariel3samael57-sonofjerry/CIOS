int seal_tcp_echo(int s) {
    char b[512];
    for (;;) {
        int n = seal_recv(s, b, sizeof b);
        if (n <= 0) break;
        seal_send(s, b, n);
    }
    return 0;
}
#include "cios.h"

void tcp_echo_server(void) {
    int s = socket(AF_INET, SOCK_STREAM, 0);
    bind(s, (struct sockaddr *)&addr, sizeof(addr));
    listen(s, 1);
    int c = accept(s, NULL, NULL);
    char buf[128];
    while (read(c, buf, sizeof(buf)) > 0)
        write(c, buf, sizeof(buf));
    close(c);
}
