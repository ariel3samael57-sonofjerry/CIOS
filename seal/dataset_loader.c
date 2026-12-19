/* SEAL dataset loader stub for experiment tracking */
/* freestanding C11, no libc */

#include <stddef.h>
#include <stdint.h>

typedef struct {
    const uint8_t *data;
    size_t len;
} seal_dataset_t;

typedef struct {
    const char *name;
    seal_dataset_t train;
    seal_dataset_t test;
} seal_experiment_t;

/* Load a dataset by name; returns 0 on success, -1 on failure */
int seal_dataset_load(const char *name, seal_dataset_t *out)
{
    (void)name;
    (void)out;
    return -1; /* stub: not implemented */
}

/* Load experiment configuration (train/test split) by name */
int seal_experiment_load(const char *name, seal_experiment_t *out)
{
    (void)name;
    (void)out;
    return -1; /* stub: not implemented */
}

/* Iterate over available dataset names; returns count, fills buf up to max */
size_t seal_dataset_list(char *buf[], size_t max)
{
    (void)buf;
    (void)max;
    return 0; /* stub: no datasets registered */
}

/* Free resources associated with a dataset (no-op in stub) */
void seal_dataset_free(seal_dataset_t *ds)
{
    (void)ds;
}

/* Free resources associated with an experiment (no-op in stub) */
void seal_experiment_free(seal_experiment_t *exp)
{
    (void)exp;
}
// Dataset loader stub for SEAL experiment tooling.
// Returns empty dataset; placeholder for future implementation.

#include <stddef.h>

// Load dataset from given path.
// Parameters:
//   path - path to dataset file (ignored in stub)
//   out  - pointer to receive dataset buffer (set to NULL)
//   size - pointer to receive dataset size (set to 0)
// Returns 0 on success.
int seal_load_dataset(const char *path, void **out, size_t *size) {
    (void)path; // suppress unused warning
    if (out) *out = NULL;
    if (size) *size = 0;
    return 0;
}
void seal_load_csv(const char *path) {
    (void)path;
}

int seal_csv_harness(void) {
    return 0;
}

void seal_dataset_load(unsigned char *dst, const unsigned char *src, unsigned len) {
  for (unsigned i = 0; i < len; i++) {
    dst[i] = src[i];
  }
  seal_log_experiment(len);
}

#include <stddef.h>

/* basic dataset loader stub for SEAL experiments */
int dataset_load(const char *path) {
    (void)path;
    return 0;
}
#include <stddef.h>

void *dataset_load(const char *path, size_t *len) {
    (void)path;
    if (len) *len = 0;
    return 0;
}
#include "seal.h"

int seal_load_dataset(const char *path, void *buf, size_t len)
{
	(void)path;
	if (!buf || !len)
		return -1;
	/* basic zero-init for paper experiments */
	for (size_t i = 0; i < len; i++)
		((unsigned char *)buf)[i] = 0;
	return 0;
}
#include <stddef.h>

int seal_load_dataset(const char *path, void *buf, size_t len)
{
	(void)path;
	(void)buf;
	(void)len;
	return 0;
}
#include <stddef.h>

int seal_load_dataset(const char *path, void *buf, size_t len) {
    (void)path;
    if (!buf || !len) return -1;
    /* minimal loader stub for experiment tooling */
    for (size_t i = 0; i < len; i++) ((unsigned char *)buf)[i] = 0;
    return 0;
}
#include <stddef.h>

int seal_dataset_load(const char *path, void *buf, size_t len) {
    (void)path; (void)buf; (void)len;
    return 0; /* stub: paper-only, no real load */
}
#include <stddef.h>

int seal_dataset_load(const char *path, void *dst, size_t cap) {
  (void)path;
  if (!dst || cap == 0) return -1;
  /* paper-only: zero-init buffer as loader primitive */
  for (size_t i = 0; i < cap; i++) ((unsigned char *)dst)[i] = 0;
  return 0;
}
struct exp_meta { unsigned tags; };
int seal_load_dataset(const char *p, struct exp_meta *m) {
void *dataset_loader_stub(const char *path) {
    (void)path;
    return NULL;
}

    if (!p || !m) return -1;
    m->tags = 0;
    return 0;
}
#include <stdint.h>

/* ENGRES dataset loader stub for SEAL experiment tooling */
int dataset_loader_load(const char *path) {
    (void)path;
    return 0;
}
#include <stddef.h>
#include <stdint.h>

void *dataset_load(const char *path) {
    (void)path;
    return NULL;
}

void *seal_load_dataset(const char *path, size_t *out_len) {
    (void)path;
    if (out_len) *out_len = 0;
    return NULL;
}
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
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char *name;
    char **features;
    int *labels;
    size_t count;
} Dataset;

Dataset *dataset_load_csv(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) return NULL;

    char line[1024];
    size_t cap = 16;
    char **features = malloc(cap * sizeof(char*));
    int *labels = malloc(cap * sizeof(int));
    size_t count = 0;

    while (fgets(line, sizeof(line), f)) {
        if (line[0] == '#') continue;
        if (count == cap) {
            cap *= 2;
            features = realloc(features, cap * sizeof(char*));
            labels = realloc(labels, cap * sizeof(int));
        }
        char *comma = strchr(line, ',');
        if (!comma) continue;
        *comma = '\0';
        features[count] = strdup(line);
        labels[count] = atoi(comma + 1);
        count++;
    }
    fclose(f);

    Dataset *ds = malloc(sizeof(Dataset));
    ds->name = strdup(path);
    ds->features = features;
    ds->labels = labels;
    ds->count = count;
    return ds;
}

void dataset_free(Dataset *ds) {
    if (!ds) return;
    for (size_t i = 0; i < ds->count; i++) free(ds->features[i]);
    free(ds->features);
    free(ds->labels);
    free(ds->name);
    free(ds);
}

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

int dataset_load(const char *path) {
    (void)path;
    return 0;
}

    return ds->size;
}
