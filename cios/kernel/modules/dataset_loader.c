#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char *name;
    int size;
} ExperimentMetadata;

ExperimentMetadata load_experiment_metadata(const char *filename) {
    FILE *file = fopen(filename, "r");
    if (!file) {
        perror("Failed to open file");
        exit(EXIT_FAILURE);
    }

    ExperimentMetadata metadata;
    if (fscanf(file, "%ms %d", &metadata.name, &metadata.size) != 2) {
        fprintf(stderr, "Failed to read experiment metadata\n");
        fclose(file);
        exit(EXIT_FAILURE);
    }

    fclose(file);
    return metadata;
}

void free_experiment_metadata(ExperimentMetadata *metadata) {
    free(metadata->name);
}

int main() {
    ExperimentMetadata metadata = load_experiment_metadata("experiment.txt");
    printf("Experiment Name: %s, Size: %d\n", metadata.name, metadata.size);
    free_experiment_metadata(&metadata);
    return 0;
}
