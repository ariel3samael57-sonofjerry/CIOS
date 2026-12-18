int seal_validate_package_manifest(const char *m) {
    if (!m) return 0;
    if (m[0] != '{') return 0;
    return 1;
}
