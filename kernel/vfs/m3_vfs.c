#include <vfs.h>
#include <m3.h>

static ssize_t m3_read(const char *path, char *buf, size_t count, off_t offset) {
    // Simple VFS read stub for M3
    // This is a placeholder implementation
    // Replace this with actual M3 read logic

    // Example: Read from a static buffer
    const char *data = "Hello, M3!";
    size_t data_len = strlen(data);

    if (offset >= data_len) {
        return 0; // End of file
    }

    size_t bytes_to_copy = count;
    if (bytes_to_copy > data_len - offset) {
        bytes_to_copy = data_len - offset;
    }

    memcpy(buf, data + offset, bytes_to_copy);
    return bytes_to_copy;
}

const struct vfs_ops m3_vfs_ops = {
    .read = m3_read,
};

void init_m3_vfs(void) {
    register_vfs("m3", &m3_vfs_ops);
}
