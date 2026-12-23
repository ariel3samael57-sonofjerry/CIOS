#ifndef SEAL_HTTP_CLIENT_H
#define SEAL_HTTP_CLIENT_H

#include <stdint.h>
#include <stdbool.h>

typedef struct {
    char *url;
    uint16_t port;
    bool use_ssl;
} seal_http_client_config;

typedef enum {
    SEAL_HTTP_METHOD_GET,
    SEAL_HTTP_METHOD_POST,
    // Add other methods as needed
} seal_http_method;

typedef struct {
    int status_code;
    char *response_body;
} seal_http_response;

seal_http_response *seal_http_request(seal_http_client_config *config, seal_http_method method, const char *endpoint, const char *body);

#endif // SEAL_HTTP_CLIENT_H
