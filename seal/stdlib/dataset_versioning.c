int seal_dataset_version(const char *name, int ver) {
    if (!name || ver < 0) return -1;
    return ver;
}
