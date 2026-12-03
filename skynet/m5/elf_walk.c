#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t sh_name;
    uint32_t sh_type;
    uint64_t sh_flags;
    uint64_t sh_addr;
    uint64_t sh_offset;
    uint64_t sh_size;
    uint32_t sh_link;
    uint32_t sh_info;
    uint64_t sh_addralign;
    uint64_t sh_entsize;
} Elf64_Shdr;

typedef struct {
    const uint8_t *base;
    size_t size;
    const Elf64_Shdr *sections;
    uint16_t section_count;
} ElfWalker;

int elf_walk_init(ElfWalker *w, const uint8_t *base, size_t size,
                  const Elf64_Shdr *sections, uint16_t count) {
    if (!w || !base || !sections || count == 0) return -1;
    if (size < (size_t)count * sizeof(Elf64_Shdr)) return -1;
    w->base = base;
    w->size = size;
    w->sections = sections;
    w->section_count = count;
    return 0;
}

const Elf64_Shdr *elf_walk_get_section(const ElfWalker *w, uint16_t idx) {
    if (!w || idx >= w->section_count) return NULL;
    return &w->sections[idx];
}

int elf_walk_validate(const ElfWalker *w) {
    if (!w) return -1;
    for (uint16_t i = 0; i < w->section_count; i++) {
        const Elf64_Shdr *s = &w->sections[i];
        if (s->sh_offset + s->sh_size > w->size) return -1;
    }
    return 0;
}
