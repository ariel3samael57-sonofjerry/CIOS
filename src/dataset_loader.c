#include "dataset_loader.h"
#include <string.h>
#include <stdlib.h>

struct cios_schema_ctx {
    cios_str_t schema;
};

static int json_skip_ws(const char *s, size_t len, size_t *i) {
    while (*i < len) {
        char c = s[*i];
        if (c != ' ' && c != '\t' && c != '\n' && c != '\r') return 1;
        (*i)++;
    }
    return 0;
}

static int json_match(const char *s, size_t len, size_t *i, const char *pat) {
    size_t start = *i;
    if (!json_skip_ws(s, len, i)) return 0;
    size_t plen = strlen(pat);
    if (*i + plen > len) return 0;
    if (memcmp(s + *i, pat, plen) != 0) return 0;
    *i += plen;
    return 1;
}

static int json_parse_value(const char *s, size_t len, size_t *i) {
    if (!json_skip_ws(s, len, i)) return 0;
    if (*i >= len) return 0;
    char c = s[*i];
    if (c == '{') {
        (*i)++;
        if (!json_skip_ws(s, len, i)) return 0;
        if (s[*i] == '}') { (*i)++; return 1; }
        while (1) {
            if (!json_skip_ws(s, len, i)) return 0;
            if (*i >= len || s[*i] != '"') return 0;
            (*i)++;
            while (*i < len && s[*i] != '"') {
                if (s[*i] == '\\' && *i + 1 < len) *i += 2;
                else (*i)++;
            }
            if (*i >= len || s[*i] != '"') return 0;
            (*i)++;
            if (!json_match(s, len, i, ":")) return 0;
            if (!json_parse_value(s, len, i)) return 0;
            if (!json_skip_ws(s, len, i)) return 0;
            if (s[*i] == '}') { (*i)++; break; }
            if (s[*i] != ',') return 0;
            (*i)++;
        }
        return 1;
    } else if (c == '[') {
        (*i)++;
        if (!json_skip_ws(s, len, i)) return 0;
        if (s[*i] == ']') { (*i)++; return 1; }
        while (1) {
            if (!json_parse_value(s, len, i)) return 0;
            if (!json_skip_ws(s, len, i)) return 0;
            if (s[*i] == ']') { (*i)++; break; }
            if (s[*i] != ',') return 0;
            (*i)++;
        }
        return 1;
    } else if (c == '"') {
        (*i)++;
        while (*i < len && s[*i] != '"') {
            if (s[*i] == '\\' && *i + 1 < len) *i += 2;
            else (*i)++;
        }
        if (*i >= len) return 0;
        (*i)++;
        return 1;
    } else if (c == 't' || c == 'f') {
        const char *kw = (c == 't') ? "true" : "false";
        size_t kl = (c == 't') ? 4 : 5;
        if (*i + kl > len) return 0;
        if (memcmp(s + *i, kw, kl) != 0) return 0;
        *i += kl;
        return 1;
    } else if (c == 'n') {
        if (*i + 4 > len) return 0;
        if (memcmp(s + *i, "null", 4) != 0) return 0;
        *i += 4;
        return 1;
    } else if ((c >= '0' && c <= '9') || c == '-') {
        (*i)++;
        while (*i < len && s[*i] >= '0' && s[*i] <= '9') (*i)++;
        if (*i < len && s[*i] == '.') {
            (*i)++;
            while (*i < len && s[*i] >= '0' && s[*i] <= '9') (*i)++;
        }
        if (*i < len && (s[*i] == 'e' || s[*i] == 'E')) {
            (*i)++;
            if (*i < len && (s[*i] == '+' || s[*i] == '-')) (*i)++;
            while (*i < len && s[*i] >= '0' && s[*i] <= '9') (*i)++;
        }
        return 1;
    }
    return 0;
}

static int json_validate_schema(const char *schema, size_t slen, const char *json, size_t jlen) {
    size_t i = 0;
    if (!json_parse_value(schema, slen, &i)) return 0;
    if (!json_skip_ws(schema, slen, &i)) return 0;
    if (i != slen) return 0;
    i = 0;
    if (!json_parse_value(json, jlen, &i)) return 0;
    if (!json_skip_ws(json, jlen, &i)) return 0;
    return i == jlen;
}

cios_schema_ctx_t *cios_schema_compile(const char *schema_json, size_t len) {
    cios_schema_ctx_t *ctx = malloc(sizeof(cios_schema_ctx_t));
    if (!ctx) return NULL;
    ctx->schema.data = schema_json;
    ctx->schema.len = len;
    return ctx;
}

void cios_schema_free(cios_schema_ctx_t *ctx) {
    if (ctx) free(ctx);
}

cios_schema_result_t cios_schema_validate(cios_schema_ctx_t *ctx, const char *json, size_t len) {
    cios_schema_result_t res = {0};
    if (!ctx) {
        res.valid = 0;
        res.error_msg = "null context";
        return res;
    }
    res.valid = json_validate_schema(ctx->schema.data, ctx->schema.len, json, len);
    if (!res.valid) {
        res.error_msg = "schema validation failed";
        res.error_offset = 0;
    }
    return res;
}

int cios_dataset_loader_init(cios_dataset_loader_t *loader, const char *schema_path, cios_loader_io_t io) {
    if (!loader || !schema_path || !io.read_file) return 0;
    cios_str_t schema = io.read_file(schema_path, io.user);
    if (!schema.data || schema.len == 0) return 0;
    loader->schema = cios_schema_compile(schema.data, schema.len);
    if (!loader->schema) return 0;
    loader->io = io;
    return 1;
}

void cios_dataset_loader_free(cios_dataset_loader_t *loader) {
    if (loader && loader->schema) {
        cios_schema_free(loader->schema);
        loader->schema = NULL;
    }
}

cios_schema_result_t cios_dataset_loader_load(cios_dataset_loader_t *loader, const char *data_path, cios_str_t *out) {
    cios_schema_result_t res = {0};
    if (!loader || !loader->schema || !data_path || !out) {
        res.valid = 0;
        res.error_msg = "invalid arguments";
        return res;
    }
    cios_str_t data = loader->io.read_file(data_path, loader->io.user);
    if (!data.data || data.len == 0) {
        res.valid = 0;
        res.error_msg = "failed to read data file";
        return res;
    }
    res = cios_schema_validate(loader->schema, data.data, data.len);
    if (res.valid) {
        *out = data;
    }
    return res;
}
#include <string.h>

int validate_csv_header(const char *line) {
    const char *req[] = {"id","ts","val",NULL};
    char buf[256];
    strncpy(buf, line, sizeof(buf)-1);
    buf[sizeof(buf)-1] = 0;
    char *tok = strtok(buf, ",");
    for (int i=0; req[i]; i++) {
        if (!tok || strcmp(tok, req[i]) != 0) return 0;
        tok = strtok(NULL, ",");
    }
    return 1;
}
