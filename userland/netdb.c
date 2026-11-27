#include <netdb.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int getaddrinfo(const char *node, const char *service,
                const struct addrinfo *hints, struct addrinfo **res) {
    // Placeholder implementation
    if (hints != NULL && hints->ai_family != AF_INET && hints->ai_family != AF_INET6) {
        return EAI_FAMILY;
    }

    struct addrinfo *result = malloc(sizeof(struct addrinfo));
    if (result == NULL) {
        return EAI_MEMORY;
    }

    memset(result, 0, sizeof(struct addrinfo));
    result->ai_family = AF_INET;
    result->ai_socktype = SOCK_STREAM;
    result->ai_protocol = IPPROTO_TCP;

    if (node != NULL) {
        struct sockaddr_in *sin = malloc(sizeof(struct sockaddr_in));
        if (sin == NULL) {
            free(result);
            return EAI_MEMORY;
        }

        sin->sin_family = AF_INET;
        sin->sin_port = htons(80); // Example port
        inet_pton(AF_INET, node, &sin->sin_addr);

        result->ai_addr = (struct sockaddr *)sin;
        result->ai_addrlen = sizeof(struct sockaddr_in);
    } else {
        result->ai_flags |= AI_PASSIVE;
    }

    *res = result;
    return 0;
}

void freeaddrinfo(struct addrinfo *res) {
    while (res != NULL) {
        struct addrinfo *next = res->ai_next;
        free(res->ai_addr);
        free(res);
        res = next;
    }
}

const char *gai_strerror(int errcode) {
    switch (errcode) {
        case EAI_NONAME:
            return "Name service error";
        case EAI_AGAIN:
            return "Temporary failure in name resolution";
        case EAI_FAIL:
            return "Non-recoverable failure in name resolution";
        case EAI_FAMILY:
            return "Address family not supported";
        case EAI_SOCKTYPE:
            return "Socket type not supported";
        case EAI_SERVICE:
            return "Service not supported";
        case EAI_MEMORY:
            return "Memory allocation failure";
        default:
            return "Unknown error";
    }
}
