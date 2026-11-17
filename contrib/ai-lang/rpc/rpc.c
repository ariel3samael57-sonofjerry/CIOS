#include <stdint.h>
#include <stddef.h>
#include <string.h>

typedef struct {
    const char *host;
    const char *path;
    int port;
} rpc_config_t;

typedef struct {
    int success;
    char *result;
    char *error;
} rpc_response_t;

static int mock_transport(const char *host, const char *path, int port, const char *request, char *response, size_t response_size) {
    (void)host;
    (void)path;
    (void)port;
    
    if (strstr(request, "eth_blockNumber")) {
        snprintf(response, response_size, "{\"jsonrpc\":\"2.0\",\"id\":1,\"result\":\"0x1234\"}");
        return 1;
    } else if (strstr(request, "eth_getBalance")) {
        snprintf(response, response_size, "{\"jsonrpc\":\"2.0\",\"id\":1,\"result\":\"0x0de0b6b3a7640000\"}");
        return 1;
    } else if (strstr(request, "eth_call")) {
        snprintf(response, response_size, "{\"jsonrpc\":\"2.0\",\"id\":1,\"result\":\"0x0000000000000000000000000000000000000000000000000000000000000001\"}");
        return 1;
    } else {
        snprintf(response, response_size, "{\"jsonrpc\":\"2.0\",\"id\":1,\"error\":{\"code\":-32601,\"message\":\"Method not found\"}}");
        return 1;
    }
}

static int parse_json_response(const char *json, rpc_response_t *response) {
    if (!json || !response) return 0;
    
    response->success = 0;
    response->result = NULL;
    response->error = NULL;
    
    const char *result_start = strstr(json, "\"result\":\"");
    if (result_start) {
        result_start += strlen("\"result\":\"");
        const char *result_end = strchr(result_start, '"');
        if (result_end) {
            size_t len = result_end - result_start;
            response->result = (char*)malloc(len + 1);
            if (response->result) {
                memcpy(response->result, result_start, len);
                response->result[len] = '\0';
                response->success = 1;
                return 1;
            }
        }
    }
    
    const char *error_start = strstr(json, "\"error\":{");
    if (error_start) {
        const char *message_start = strstr(error_start, "\"message\":\"");
        if (message_start) {
            message_start += strlen("\"message\":\"");
            const char *message_end = strchr(message_start, '"');
            if (message_end) {
                size_t len = message_end - message_start;
                response->error = (char*)malloc(len + 1);
                if (response->error) {
                    memcpy(response->error, message_start, len);
                    response->error[len] = '\0';
                    return 1;
                }
            }
        }
    }
    
    return 0;
}

int rpc_call(const rpc_config_t *config, const char *method, const char *params, rpc_response_t *response) {
    if (!config || !method || !response) return 0;
    
    char request[1024];
    snprintf(request, sizeof(request), "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"%s\",\"params\":[%s]}", method, params ? params : "[]");
    
    char response_buf[1024];
    int transport_ok = mock_transport(config->host, config->path, config->port, request, response_buf, sizeof(response_buf));
    
    if (!transport_ok) {
        response->success = 0;
        response->result = NULL;
        response->error = (char*)malloc(64);
        if (response->error) {
            snprintf(response->error, 64, "Transport failed");
        }
        return 0;
    }
    
    return parse_json_response(response_buf, response);
}

int rpc_get_block_number(const rpc_config_t *config, rpc_response_t *response) {
    return rpc_call(config, "eth_blockNumber", "", response);
}

int rpc_get_balance(const rpc_config_t *config, const char *address, const char *block, rpc_response_t *response) {
    char params[256];
    snprintf(params, sizeof(params), "\"%s\",\"%s\"", address, block ? block : "latest");
    return rpc_call(config, "eth_getBalance", params, response);
}

int rpc_call_contract(const rpc_config_t *config, const char *to, const char *data, const char *block, rpc_response_t *response) {
    char params[512];
    snprintf(params, sizeof(params), "{\"to\":\"%s\",\"data\":\"%s\"},\"%s\"", to, data ? data : "0x", block ? block : "latest");
    return rpc_call(config, "eth_call", params, response);
}

void rpc_response_free(rpc_response_t *response) {
    if (response) {
        if (response->result) {
            free(response->result);
            response->result = NULL;
        }
        if (response->error) {
            free(response->error);
            response->error = NULL;
        }
    }
}

int rpc_test_offline(void) {
    rpc_config_t config = {
        .host = "localhost",
        .path = "/rpc",
        .port = 8545
    };
    
    rpc_response_t resp;
    
    if (!rpc_get_block_number(&config, &resp)) {
        rpc_response_free(&resp);
        return 0;
    }
    if (!resp.success || strcmp(resp.result, "0x1234") != 0) {
        rpc_response_free(&resp);
        return 0;
    }
    rpc_response_free(&resp);
    
    if (!rpc_get_balance(&config, "0x1234567890123456789012345678901234567890", "latest", &resp)) {
        rpc_response_free(&resp);
        return 0;
    }
    if (!resp.success || strcmp(resp.result, "0x0de0b6b3a7640000") != 0) {
        rpc_response_free(&resp);
        return 0;
    }
    rpc_response_free(&resp);
    
    if (!rpc_call_contract(&config, "0x1234567890123456789012345678901234567890", "0xabcdef", "latest", &resp)) {
        rpc_response_free(&resp);
        return 0;
    }
    if (!resp.success || strcmp(resp.result, "0x0000000000000000000000000000000000000000000000000000000000000001") != 0) {
        rpc_response_free(&resp);
        return 0;
    }
    rpc_response_free(&resp);
    
    return 1;
}
