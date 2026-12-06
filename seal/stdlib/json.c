#include <stdint.h>
#include <stddef.h>

typedef enum {
    JSON_NULL,
    JSON_BOOL,
    JSON_NUMBER,
    JSON_STRING,
    JSON_ARRAY,
    JSON_OBJECT
} json_type_t;

typedef struct json_value {
    json_type_t type;
    union {
        int boolean;
        double number;
        char *string;
        struct {
            struct json_value **items;
            size_t count;
        } array;
        struct {
            char **keys;
            struct json_value **values;
            size_t count;
        } object;
    };
} json_value_t;

static int skip_whitespace(const char **ptr) {
    while (**ptr == ' ' || **ptr == '\t' || **ptr == '\n' || **ptr == '\r') {
        (*ptr)++;
    }
    return 1;
}

static int parse_value(const char **ptr, json_value_t *out);

static int parse_string(const char **ptr, char **out) {
    if (**ptr != '"') return 0;
    (*ptr)++;
    size_t len = 0;
    while (**ptr != '"' && **ptr != '\0') {
        len++;
        (*ptr)++;
    }
    if (**ptr != '"') return 0;
    *out = (char *)malloc(len + 1);
    if (!*out) return 0;
    size_t i = 0;
    const char *start = *ptr - len;
    for (i = 0; i < len; i++) {
        (*out)[i] = start[i];
    }
    (*out)[len] = '\0';
    (*ptr)++;
    return 1;
}

static int parse_number(const char **ptr, double *out) {
    const char *start = *ptr;
    if (**ptr == '-') (*ptr)++;
    while (**ptr >= '0' && **ptr <= '9') (*ptr)++;
    if (**ptr == '.') {
        (*ptr)++;
        while (**ptr >= '0' && **ptr <= '9') (*ptr)++;
    }
    if (**ptr == 'e' || **ptr == 'E') {
        (*ptr)++;
        if (**ptr == '+' || **ptr == '-') (*ptr)++;
        while (**ptr >= '0' && **ptr <= '9') (*ptr)++;
    }
    size_t len = (*ptr) - start;
    char *num_str = (char *)malloc(len + 1);
    if (!num_str) return 0;
    for (size_t i = 0; i < len; i++) num_str[i] = start[i];
    num_str[len] = '\0';
    *out = (double)atoll(num_str);
    free(num_str);
    return 1;
}

static int parse_value(const char **ptr, json_value_t *out) {
    skip_whitespace(ptr);
    if (**ptr == 'n') {
        if (strncmp(*ptr, "null", 4) == 0) {
            *ptr += 4;
            out->type = JSON_NULL;
            return 1;
        }
        return 0;
    }
    if (**ptr == 't') {
        if (strncmp(*ptr, "true", 4) == 0) {
            *ptr += 4;
            out->type = JSON_BOOL;
            out->boolean = 1;
            return 1;
        }
        return 0;
    }
    if (**ptr == 'f') {
        if (strncmp(*ptr, "false", 5) == 0) {
            *ptr += 5;
            out->type = JSON_BOOL;
            out->boolean = 0;
            return 1;
        }
        return 0;
    }
    if (**ptr == '"') {
        return parse_string(ptr, &out->string);
    }
    if (**ptr == '-' || (**ptr >= '0' && **ptr <= '9')) {
        return parse_number(ptr, &out->number);
    }
    return 0;
}

int json_parse(const char *input, json_value_t *out) {
    const char *ptr = input;
    return parse_value(&ptr, out);
}

void json_free(json_value_t *val) {
    if (!val) return;
    if (val->type == JSON_STRING) {
        free(val->string);
    } else if (val->type == JSON_ARRAY) {
        for (size_t i = 0; i < val->array.count; i++) {
            json_free(val->array.items[i]);
            free(val->array.items[i]);
        }
        free(val->array.items);
    } else if (val->type == JSON_OBJECT) {
        for (size_t i = 0; i < val->object.count; i++) {
            free(val->object.keys[i]);
            json_free(val->object.values[i]);
            free(val->object.values[i]);
        }
        free(val->object.keys);
        free(val->object.values);
    }
}

int json_serialize(const json_value_t *val, char *buf, size_t buf_size) {
    if (!val || !buf || buf_size == 0) return 0;
    size_t pos = 0;
    if (val->type == JSON_NULL) {
        if (buf_size < 5) return 0;
        memcpy(buf, "null", 5);
        pos = 5;
    } else if (val->type == JSON_BOOL) {
        const char *s = val->boolean ? "true" : "false";
        size_t len = val->boolean ? 4 : 5;
        if (buf_size < len) return 0;
        memcpy(buf, s, len);
        pos = len;
    }
    return (int)pos;
}
