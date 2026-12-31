/* Minimal HTTP GET client for freestanding C11 environment.
 * Supports URLs of the form http://<ip>[:port]/<path>
 * where <ip> is a dotted decimal IPv4 address.
 * Returns number of bytes written to out_buf (excluding null terminator),
 * or a negative error code.
 */

#include <stddef.h>
#include <stdint.h>

/* System call prototypes – assumed to be provided by the kernel. */
extern int socket(int domain, int type, int protocol);
extern int connect(int sockfd, const void *addr, unsigned int addrlen);
extern ssize_t send(int sockfd, const void *buf, size_t len, int flags);
extern ssize_t recv(int sockfd, void *buf, size_t len, int flags);
extern int close(int fd);
extern int inet_pton(int af, const char *src, void *dst);
extern uint16_t htons(uint16_t hostshort);

/* Constants */
enum { AF_INET = 2, SOCK_STREAM = 1, IPPROTO_TCP = 6 };

int http_get(const char *url, char *out_buf, size_t out_len) {
    if (!url || !out_buf || out_len == 0) return -1;

    /* Basic parsing */
    const char *p = url;
    if (p[0]!='h' || p[1]!='t' || p[2]!='t' || p[3]!='p' || p[4]!=':' || p[5]!='/' || p[6]!='/')
        return -2; /* unsupported scheme */
    p += 7; /* skip "http://" */

    /* Extract host */
    char host[64] = {0};
    size_t hi = 0;
    while (*p && *p!=':' && *p!='/' && hi < sizeof(host)-1) {
        host[hi++] = *p++;
    }
    host[hi] = '\0';

    /* Default port */
    uint16_t port = 80;
    if (*p == ':') {
        ++p;
        unsigned int port_val = 0;
        while (*p && *p>='0' && *p<='9') {
            port_val = port_val*10 + (*p - '0');
            ++p;
        }
        if (port_val == 0 || port_val > 65535) return -3;
        port = (uint16_t)port_val;
    }

    /* Path */
    const char *path = (*p=='/') ? p : "/";

    /* Resolve IP */
    uint8_t ip_bytes[4];
    if (inet_pton(AF_INET, host, ip_bytes) != 1) return -4;

    /* Build sockaddr_in */
    struct {
        uint16_t sin_family;
        uint16_t sin_port;
        uint32_t sin_addr;
        uint8_t  sin_zero[8];
    } addr;
    addr.sin_family = AF_INET;
    addr.sin_port = htons(port);
    addr.sin_addr = ((uint32_t)ip_bytes[0] << 24) |
                    ((uint32_t)ip_bytes[1] << 16) |
                    ((uint32_t)ip_bytes[2] << 8)  |
                    ((uint32_t)ip_bytes[3]);
    for (int i=0;i<8;i++) addr.sin_zero[i]=0;

    int sock = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    if (sock < 0) return -5;
    if (connect(sock, &addr, sizeof(addr)) != 0) {
        close(sock);
        return -6;
    }

    /* Build request */
    char req[256];
    int req_len = 0;
    req_len = snprintf(req, sizeof(req),
        "GET %s HTTP/1.0\r\nHost: %s\r\nUser-Agent: cios-http/1.0\r\n\r\n",
        path, host);
    if (req_len <= 0 || (size_t)req_len >= sizeof(req)) {
        close(sock);
        return -7;
    }

    if (send(sock, req, (size_t)req_len, 0) != req_len) {
        close(sock);
        return -8;
    }

    /* Receive response */
    size_t total = 0;
