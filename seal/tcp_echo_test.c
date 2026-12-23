#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>
#include <assert.h>

static int create_socket_pair(int *client_fd, int *server_fd) {
    int listen_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (listen_fd < 0) return -1;

    struct sockaddr_in addr = {0};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(0);
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);

    if (bind(listen_fd, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
        close(listen_fd);
        return -1;
    }

    socklen_t len = sizeof(addr);
    if (getsockname(listen_fd, (struct sockaddr*)&addr, &len) < 0) {
        close(listen_fd);
        return -1;
    }

    if (listen(listen_fd, 1) < 0) {
        close(listen_fd);
        return -1;
    }

    *client_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (*client_fd < 0) {
        close(listen_fd);
        return -1;
    }

    if (connect(*client_fd, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
        close(*client_fd);
        close(listen_fd);
        return -1;
    }

    *server_fd = accept(listen_fd, NULL, NULL);
    close(listen_fd);

    return (*server_fd < 0) ? -1 : 0;
}

int main(void) {
    int client_fd, server_fd;
    if (create_socket_pair(&client_fd, &server_fd) != 0) {
        fprintf(stderr, "Failed to create socket pair\n");
        return 1;
    }

    const char *msg = "hello";
    size_t msg_len = strlen(msg);

    if (send(client_fd, msg, msg_len, 0) != (ssize_t)msg_len) {
        fprintf(stderr, "Send failed\n");
        close(client_fd);
        close(server_fd);
        return 1;
    }

    char buf[64];
    ssize_t n = recv(server_fd, buf, sizeof(buf), 0);
    if (n != (ssize_t)msg_len || memcmp(buf, msg, msg_len) != 0) {
        fprintf(stderr, "Echo mismatch\n");
        close(client_fd);
        close(server_fd);
        return 1;
    }

    if (send(server_fd, buf, n, 0) != n) {
        fprintf(stderr, "Echo send failed\n");
        close(client_fd);
        close(server_fd);
        return 1;
    }

    ssize_t m = recv(client_fd, buf, sizeof(buf), 0);
    if (m != n || memcmp(buf, msg, msg_len) != 0) {
        fprintf(stderr, "Client echo mismatch\n");
        close(client_fd);
        close(server_fd);
        return 1;
    }

    close(client_fd);
    close(server_fd);
    return 0;
}
