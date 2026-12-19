#ifndef CIOS_DATASET_LOADER_H
#define CIOS_DATASET_LOADER_H

#include <stddef.h>
#include <stdint.h>

typedef struct {
    const char *data;
    size_t len;
} cios_str_t;

typedef struct {
    int valid;
    const char *error_msg;
    size_t error_offset;
} cios_schema_result_t;

typedef struct cios_schema_ctx cios_schema_ctx_t;

cios_schema_ctx_t *cios_schema_compile(const char *schema_json, size_t len);
void cios_schema_free(cios_schema_ctx_t *ctx);
cios_schema_result_t cios_schema_validate(cios_schema_ctx_t *ctx, const char *json, size_t len);

typedef struct {
    cios_str_t (*read_file)(const char *path, void *user);
    void *user;
} cios_loader_io_t;

typedef struct {
    cios_schema_ctx_t *schema;
    cios_loader_io_t io;
} cios_dataset_loader_t;

int cios_dataset_loader_init(cios_dataset_loader_t *loader, const char *schema_path, cios_loader_io_t io);
void cios_dataset_loader_free(cios_dataset_loader_t *loader);
cios_schema_result_t cios_dataset_loader_load(cios_dataset_loader_t *loader, const char *data_path, cios_str_t *out);

#endif
