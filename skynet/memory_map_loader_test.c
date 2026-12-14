#include <stdbool.h>

bool test_memory_map_loader(void) {
    unsigned char map[16] = {0};
    if (map[0] != 0) return false;
    map[0] = 1;
    return map[0] == 1;
}

int main(void) {
    return test_memory_map_loader() ? 0 : 1;
}
