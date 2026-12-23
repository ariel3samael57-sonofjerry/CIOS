#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char **rows;
    size_t row_count;
    size_t col_count;
} Dataset;

static char *trim(char *s) {
    while (*s == ' ' || *s == '\t') s++;
    char *end = s + strlen(s);
    while (end > s && (end[-1] == ' ' || end[-1] == '\t' || end[-1] == '\n' || end[-1] == '\r')) end--;
    *end = '\0';
    return s;
}

static char **split_line(const char *line, size_t *out_count) {
    char *copy = strdup(line);
    size_t count = 1;
    for (const char *p = copy; *p; p++) {
        if (*p == ',') count++;
    }
    char **fields = malloc(count * sizeof(char *));
    if (!fields) {
        free(copy);
        return NULL;
    }
    size_t idx = 0;
    char *start = copy;
    for (char *p = copy; *p; p++) {
        if (*p == ',') {
            *p = '\0';
            fields[idx++] = trim(start);
            start = p + 1;
        }
    }
    fields[idx++] = trim(start);
    *out_count = idx;
    return fields;
}

Dataset *dataset_load_csv(const char *filename) {
    FILE *f = fopen(filename, "r");
    if (!f) return NULL;

    Dataset *ds = calloc(1, sizeof(Dataset));
    if (!ds) {
        fclose(f);
        return NULL;
    }

    char line[4096];
    size_t line_count = 0;
    size_t capacity = 16;
    ds->rows = malloc(capacity * sizeof(char *));
    if (!ds->rows) {
        free(ds);
        fclose(f);
        return NULL;
    }

    while (fgets(line, sizeof(line), f)) {
        char *trimmed = trim(line);
        if (*trimmed == '\0') continue;

        if (line_count == capacity) {
            capacity *= 2;
            char **new_rows = realloc(ds->rows, capacity * sizeof(char *));
            if (!new_rows) {
                for (size_t i = 0; i < line_count; i++) free(ds->rows[i]);
                free(ds->rows);
                free(ds);
                fclose(f);
                return NULL;
            }
            ds->rows = new_rows;
        }

        size_t cols;
        char **fields = split_line(trimmed, &cols);
        if (!fields) {
            for (size_t i = 0; i < line_count; i++) free(ds->rows[i]);
            free(ds->rows);
            free(ds);
            fclose(f);
            return NULL;
        }

        if (line_count == 0) {
            ds->col_count = cols;
        } else if (cols != ds->col_count
#include <stddef.h>

typedef struct { size_t n; void *data; } dataset_t;

dataset_t dataset_load(const char *path) {
    (void)path; dataset_t d = {0}; return d;
}

void experiment_run(dataset_t ds) {
    (void)ds;
}
#include <seal.h>

int seal_load_experiment_dataset(const char *path) {
    (void)path;
    return 0;
}
