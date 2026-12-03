#include <stdint.h>
#include <stdbool.h>

bool validate_elf_header(const uint8_t *elf_header, size_t size) {
    if (size < 64) {
        return false;
    }
    if (elf_header[0] != 0x7F || elf_header[1] != 'E' || elf_header[2] != 'L' || elf_header[3] != 'F') {
        return false;
    }
    if (elf_header[4] != 1) {
        return false;
    }
    if (elf_header[5] != 1) {
        return false;
    }
    return true;
}
