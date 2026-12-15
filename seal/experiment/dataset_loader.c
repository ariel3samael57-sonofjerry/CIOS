/* dataset loader stub for SEAL experiment tooling */
int dataset_load(const char *name) {
static const uint32_t DATASET_VERSION = 1;

uint32_t dataset_version(void) {
    return DATASET_VERSION;
}

int dataset_load(const char *path, void *buf, size_t len) {
    (void)path; (void)buf; (void)len; return 0;
}

    (void)name;
    return 0;
}
