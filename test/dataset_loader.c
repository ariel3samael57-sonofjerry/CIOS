#include <seal/io.h>

int load_dataset(const char *path) {
    seal_file_t f = seal_open(path, SEAL_READ);
    if (!f) return -1;
    char buf[256];
    seal_read(f, buf, sizeof(buf));
    seal_close(f);
    return 0;
}
