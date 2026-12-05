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
