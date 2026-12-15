#include "seal.h"

int dataset_load(const char *path) {
    seal_file_t f = seal_file_open(path, SEAL_READ);
    if (!f) return -1;
    seal_file_close(f);
    return 0;
}
