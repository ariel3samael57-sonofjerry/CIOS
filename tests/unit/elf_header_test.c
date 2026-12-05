#include <stdint.h>
#include <stdbool.h>
#include <string.h>

/* Minimal ELF header definition for testing */
typedef struct {
    uint8_t e_ident[16];
    uint16_t e_type;
    uint16_t e_machine;
    uint32_t e_version;
    uint64_t e_entry;
    uint64_t e_phoff;
    uint64_t e_shoff;
    uint32_t e_flags;
    uint16_t e_ehsize;
    uint16_t e_phentsize;
    uint16_t e_phnum;
    uint16_t e_shentsize;
    uint16_t e_shnum;
    uint16_t e_shstrndx;
} Elf64_Ehdr;

/* Validator function under test */
static bool validate_elf_header(const Elf64_Ehdr *hdr) {
    if (!hdr) return false;
    if (hdr->e_ident[0] != 0x7f || hdr->e_ident[1] != 'E' || hdr->e_ident[2] != 'L' || hdr->e_ident[3] != 'F') return false;
    if (hdr->e_ident[4] != 2) return false; /* ELFCLASS64 */
    if (hdr->e_ident[5] != 1) return false; /* ELFDATA2LSB */
    if (hdr->e_ident[6] != 1) return false; /* EV_CURRENT */
    return true;
}

int main(void) {
    Elf64_Ehdr valid_hdr = {0};
    valid_hdr.e_ident[0] = 0x7f;
    valid_hdr.e_ident[1] = 'E';
    valid_hdr.e_ident[2] = 'L';
    valid_hdr.e_ident[3] = 'F';
    valid_hdr.e_ident[4] = 2;
    valid_hdr.e_ident[5] = 1;
    valid_hdr.e_ident[6] = 1;

    if (!validate_elf_header(&valid_hdr)) return 1;
    if (validate_elf_header(NULL)) return 1;

    Elf64_Ehdr invalid_hdr = valid_hdr;
    invalid_hdr.e_ident[0] = 0x00;
    if (validate_elf_header(&invalid_hdr)) return 1;

    return 0;
}
