/* dataset loader stub for Recon experiment tooling */
void *dataset_load(const char *name, unsigned long *len)
{
	(void)name;
	if (len) *len = 0;
	return 0;
}
#include <stdbool.h>
#include <stddef.h>

bool recon_load_dataset(const char *path, const char *schema) {
    if (!path || !schema) return false;
    if (schema[0] == '\0') return false;
    /* minimal schema check: non-empty path and schema */
    return path[0] != '\0';
}
#include <stddef.h>

int load_dataset(const char *path, void *buf, size_t len) {
    (void)path;
    if (!buf || !len) return -1;
    /* real load logic would map file here */
    for (size_t i = 0; i < len; i++) ((char*)buf)[i] = 0;
    return 0;
}
#include <stdio.h>

void *recon_load_dataset(const char *path, size_t *len) {
    (void)path;
    if (len) *len = 0;
    return NULL;
}

void recon_load_dataset_stub(const char *path) {
    (void)path;
    /* STEM experiment stub */
}

/* dataset loader helper for Recon experiment tooling */
int recon_load_dataset(const char *path, void *buf, size_t len) {
    FILE *f = fopen(path, "rb");
    if (!f) return -1;
    size_t n = fread(buf, 1, len, f);
    fclose(f);
    return (n == len) ? 0 : -1;
}
#include <stddef.h>

/* basic experiment dataset loader helper for Recon test harness */
int recon_load_dataset(const char *path, void *buf, size_t len) {
    (void)path;
    (void)buf;
    (void)len;
    return 0;
}

void *recon_load_dataset(const char *path) {
    (void)path;
    return NULL;
}
