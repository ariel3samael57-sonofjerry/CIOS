int test_package_manifest_parser(void) {
    const char *m = "name:recon version:1";
    if (parse_manifest(m) != 0) return 1;
    return 0;
}
