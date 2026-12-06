/* minimal VFS read test Skynet M0 */
int vfs_read_test(void) {
    char buf[1];
    return vfs_read(0, buf, 1) == 0 ? 0 : -1;
}
