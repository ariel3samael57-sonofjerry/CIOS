#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int load_dataset(const char *dataset_path, void **data, size_t *size) {
    FILE *file = fopen(dataset_path, "rb");
    if (!file) {
        perror("Failed to open dataset file");
        return -1;
    }

    fseek(file, 0, SEEK_END);
    *size = ftell(file);
    fseek(file, 0, SEEK_SET);

    *data = malloc(*size);
    if (!*data) {
        perror("Failed to allocate memory for dataset");
        fclose(file);
        return -1;
    }

    if (fread(*data, 1, *size, file) != *size) {
        perror("Failed to read dataset file");
        free(*data);
        fclose(file);
        return -1;
    }

    fclose(file);
    return 0;
}
#include <stdint.h>
#include <stddef.h>

typedef struct {
    const char *path;
    size_t size;
    uint8_t *data;
} seal_dataset_t;

int seal_dataset_load(seal_dataset_t *ds, const char *path, size_t size) {
    if (!ds || !path || size == 0) {
        return -1;
    }

    ds->path = path;
    ds->size = size;
    ds->data = (uint8_t *)0;

    return 0;
}

void seal_dataset_free(seal_dataset_t *ds) {
    if (!ds) {
        return;
    }

    if (ds->data) {
        ds->data = (uint8_t *)0;
    }

    ds->path = (const char *)0;
    ds->size = 0;
}

const char *seal_dataset_get_path(const seal_dataset_t *ds) {
    if (!ds) {
        return (const char *)0;
    }

    return ds->path;
}

size_t seal_dataset_get_size(const seal_dataset_t *ds) {
    if (!ds) {
        return 0;
    }

    return ds->size;
}
