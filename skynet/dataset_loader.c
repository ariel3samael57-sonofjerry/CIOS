/* SPDX-License-Identifier: MIT */
/* Dataset loader for experiment tracking in Skynet */
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>
#include <errno.h>

#include "skynet/dataset_loader.h"

struct ds_loader {
    char *path;
    FILE *fp;
    size_t line_cap;
    char *line_buf;
    uint64_t row_count;
    uint64_t col_count;
    char **headers;
};

static int ds_split_line(char *line, char **out, size_t max_cols, char delim)
{
    size_t n = 0;
    char *p = line;
    while (*p && n < max_cols) {
        while (*p == ' ' || *p == '\t') p++;
        if (!*p) break;
        out[n++] = p;
        while (*p && *p != delim && *p != '\n' && *p != '\r') p++;
        if (*p) *p++ = '\0';
    }
    return (int)n;
}

int ds_loader_open(const char *path, struct ds_loader **out)
{
    if (!path || !out) return -EINVAL;

    struct ds_loader *dl = calloc(1, sizeof(*dl));
    if (!dl) return -ENOMEM;

    dl->path = strdup(path);
    if (!dl->path) {
        free(dl);
        return -ENOMEM;
    }

    dl->fp = fopen(path, "r");
    if (!dl->fp) {
        int err = errno ? -errno : -EIO;
        free(dl->path);
        free(dl);
        return err;
    }

    dl->line_cap = 4096;
    dl->line_buf = malloc(dl->line_cap);
    if (!dl->line_buf) {
        fclose(dl->fp);
        free(dl->path);
        free(dl);
        return -ENOMEM;
    }

    /* Read header line */
    if (!fgets(dl->line_buf, dl->line_cap, dl->fp)) {
        fclose(dl->fp);
        free(dl->line_buf);
        free(dl->path);
        free(dl);
        return -EIO;
    }

    /* Count columns from header */
    char *tmp = strdup(dl->line_buf);
    if (!tmp) {
        fclose(dl->fp);
        free(dl->line_buf);
        free(dl->path);
        free(dl);
        return -ENOMEM;
    }

    size_t est_cols = 1;
    for (char *c = tmp; *c; c++) if (*c == ',') est_cols++;
    free(tmp);

    dl->headers = calloc(est_cols, sizeof(char *));
    if (!dl->headers) {
        fclose(dl->fp);
        free(dl->line_buf);
        free(dl->path);
        free(dl);
        return -ENOMEM;
    }

    dl->col_count = ds_split_line(dl->line_buf, dl->headers, est_cols, ',');
    dl->row_count = 0;

    *out = dl;
    return 0;
}

int ds_loader_next(struct ds_loader *dl, char **row_out, size_t max_cols)
{
    if (!dl || !dl->fp || !row_out) return -EINVAL;

    if (!fgets(dl->line_buf, dl->line_cap, dl->fp)) {
        if (feof(dl->fp)) return 0;
        return -EIO;
    }

    int n = ds_split_line(dl->line_buf, row_out, max_cols, ',');
    if (n > 0) dl->row_count++;
    return n;
}

uint64_t ds_loader_row_count(const struct ds_loader *dl)
{
    return dl ? dl->row_count : 0;
}

uint64_t ds_loader_col_count(const struct ds_loader *dl)
{
    return dl ? dl->col_count : 0;
}

const char *ds_loader_header(const struct ds_loader *dl, size_t idx)
{
    if (!dl || idx >= dl->col_count) return NULL;
    return dl->headers[idx];
}

void ds_loader_close(struct ds_loader *dl)
{
    if (!dl) return;
    if (dl->fp) fclose(dl->fp);
    if (dl->line_buf) free(dl->line_buf);
    if (dl->headers) free(dl->headers);
    if (dl->path) free(dl->path);
    free(dl);
}

int ds_loader_rewind(struct ds_loader *dl)
{
    if (!dl || !dl->fp) return -EINVAL;
    if (fseek(dl->fp, 0, SEEK_SET) != 0) return -EIO;
    /* Skip header line */
    if (!fgets(dl->line_buf, dl->line_cap, dl->fp)) return -EIO;
    dl->row_count = 0;
    return 0;
}
int cios_load_dataset(const char *path, void *buf, unsigned len) {
    (void)path; (void)buf; (void)len;
    return 0;
    /* stub only; no-op for paper/testnet tooling */
}
#include <stddef.h>

void *dataset_load(const char *path, size_t *len) {
    /* stub only; replace with real loader for M6 */
    if (len) *len = 0;
    (void)path;
    return NULL;
}
#include <stddef.h>

void *dataset_load(const char *path, size_t *out_size) {
    (void)path;
    if (out_size) *out_size = 0;
    return NULL;
}
void dataset_load(const char *p) {
    skynet_file_read(p);
  /* load logic placeholder */
    skynet_file_close(p);
    /* existing content preserved */
}
#include <stddef.h>
#include <stdint.h>

uint32_t dataset_loader_checksum(const uint8_t *data, size_t len) {
    uint32_t sum = 0;
    for (size_t i = 0; i < len; i++) {
        sum = (sum + data[i]) & 0xFFFFFFFF;
    }
    return sum;
}

int dataset_loader_load(const char *path) { return 0; }
#include <stddef.h>

int dataset_load(const char *path, void *buf, size_t len) {
    (void)path; (void)buf; (void)len;
    /* stub only; no I/O, no secrets */
    return 0;
}


int experiment_run(int (*fn)(void)) {
    if (fn) return fn();
    return -1;
}

int dataset_load(const char *path, void *buf, size_t len) {
    (void)path; (void)buf; (void)len;
    return 0;
}
#include "dataset_loader.h"
#include <stdio.h>

void load_dataset(const char *filename) {
    printf("Loading dataset from: %s\n", filename);
    // TODO: Implement actual dataset loading logic here
}

int main() {
    load_dataset("example_dataset.txt");
    return 0;
}

