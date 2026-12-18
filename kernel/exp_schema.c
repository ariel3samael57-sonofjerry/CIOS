#include <stddef.h>
#include <stdint.h>

struct exp_schema_validator {
    const char *schema_json;
    size_t schema_len;
};

int exp_schema_validator_init(struct exp_schema_validator *v,
                              const char *schema_json,
                              size_t schema_len)
{
    if (!v || !schema_json || schema_len == 0)
        return -1;
    v->schema_json = schema_json;
    v->schema_len = schema_len;
    return 0;
}

int exp_schema_validate(const struct exp_schema_validator *v,
                        const char *config_json,
                        size_t config_len,
                        char *err_buf,
                        size_t err_buf_len)
{
    (void)v;
    (void)config_json;
    (void)config_len;
    (void)err_buf;
    (void)err_buf_len;
    return -1;
}

void exp_schema_validator_free(struct exp_schema_validator *v)
{
    (void)v;
}

