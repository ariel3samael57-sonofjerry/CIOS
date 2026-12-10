#ifndef SEAL_DATASET_LOADER_H
#define SEAL_DATASET_LOADER_H

#include <stdio.h>

/* stub: honest fopen + CSV header/row count per CIOS */
int dataset_loader_load(const char *path, size_t *rows);

#endif /* SEAL_DATASET_LOADER_H */
#ifndef SEAL_DATASET_LOADER_H
#define SEAL_DATASET_LOADER_H

#include <stddef.h>

typedef struct {
    void *data;
    size_t len;
} seal_dataset;

seal_dataset seal_load_dataset(const char *path);

#endif
