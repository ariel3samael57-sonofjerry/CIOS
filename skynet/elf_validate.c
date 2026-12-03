#include <stdint.h>
#include <stddef.h>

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

static const uint8_t EI_NIDENT = 16;
static const uint8_t ELFMAG0 = 0x7f;
static const uint8_t ELFMAG1 = 'E';
static const uint8_t ELFMAG2 = 'L';
static const uint8_t ELFMAG3 = 'F';

int skynet_elf_validate(const uint8_t *buf, size_t len) {
    if (buf == NULL || len < sizeof(Elf64_Ehdr)) {
        return -1;
    }

    const Elf64_Ehdr *ehdr = (const Elf64_Ehdr *)buf;

    if (ehdr->e_ident[0] != ELFMAG0 ||
        ehdr->e_ident[1] != ELFMAG1 ||
        ehdr->e_ident[2] != ELFMAG2 ||
        ehdr->e_ident[3] != ELFMAG3) {
        return -1;
    }

    if (ehdr->e_ehsize < sizeof(Elf64_Ehdr)) {
        return -1;
    }

    if (ehdr->e_phoff + (uint64_t)ehdr->e_phnum * ehdr->e_phentsize > len) {
        return -1;
    }

    return 0;
}
