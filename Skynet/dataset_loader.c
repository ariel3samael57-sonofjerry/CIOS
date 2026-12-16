struct experiment_metadata {
    unsigned long id;
    unsigned long size;
};

int load_dataset(const char *path, struct experiment_metadata *meta) {
    if (!path || !meta) return -1;
    meta->id = 1;
    meta->size = 0;
    (void)path;
    return 0;
}
