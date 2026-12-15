#ifndef SEAL_CSV_LOGGER_H
#define SEAL_CSV_LOGGER_H

#include <stddef.h>
#include <stdint.h>

typedef enum { COL_I64, COL_U64, COL_F64, COL_STR } col_type_t;

typedef struct {
    const char *name;
    col_type_t type;
} col_def_t;

int csv_log_open(const char *path, const col_def_t *cols, size_t n_cols);
int csv_log_write(const void *row);
void csv_log_close(void);

#endif
