#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>

/* Minimal ELF definitions for fuzzing */
#define EI_NIDENT 16
#define ELFCLASSNONE 0
#define ELFCLASS32 1
#define ELFCLASS64 2
#define ELFDATA2LSB 1
#define ELFDATA2MSB 2
#define ET_NONE 0
#define ET_REL 1
#define ET_EXEC 2
#define ET_DYN 3
#define ET_CORE 4
#define ET_LOOS 0xfe00
#define ET_HIOS 0xfeff
#define ET_LOPROC 0xff00
#define ET_HIPROC 0xffff

typedef struct {
    unsigned char e_ident[EI_NIDENT];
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

typedef struct {
    unsigned char e_ident[EI_NIDENT];
    uint16_t e_type;
    uint16_t e_machine;
    uint32_t e_version;
    uint32_t e_entry;
    uint32_t e_phoff;
    uint32_t e_shoff;
    uint32_t e_flags;
    uint16_t e_ehsize;
    uint16_t e_phentsize;
    uint16_t e_phnum;
    uint16_t e_shentsize;
    uint16_t e_shnum;
    uint16_t e_shstrndx;
} Elf32_Ehdr;

static bool validate_elf64_header(const Elf64_Ehdr *ehdr) {
    /* Check magic */
    if (ehdr->e_ident[0] != 0x7f ||
        ehdr->e_ident[1] != 'E' ||
        ehdr->e_ident[2] != 'L' ||
        ehdr->e_ident[3] != 'F') {
        return false;
    }
    
    /* Check class */
    if (ehdr->e_ident[4] != ELFCLASS64) {
        return false;
    }
    
    /* Check data encoding */
    if (ehdr->e_ident[5] != ELFDATA2LSB && ehdr->e_ident[5] != ELFDATA2MSB) {
        return false;
    }
    
    /* Check version */
    if (ehdr->e_ident[6] != 1) {
        return false;
    }
    
    /* Check OS/ABI */
    if (ehdr->e_ident[7] > 255) {
        return false;
    }
    
    /* Check type */
    if (ehdr->e_type < ET_NONE || ehdr->e_type > ET_HIPROC) {
        return false;
    }
    
    /* Check version field */
    if (ehdr->e_version != 1) {
        return false;
    }
    
    /* Check section header table size */
    if (ehdr->e_shentsize != sizeof(Elf64_Ehdr) && ehdr->e_shentsize != 0) {
        /* Allow 0 for no section headers, but if present, should be reasonable */
        if (ehdr->e_shentsize < 64) {
            return false;
        }
    }
    
    /* Check program header table size */
    if (ehdr->e_phentsize != 56 && ehdr->e_phentsize != 0) {
        if (ehdr->e_phentsize < 56) {
            return false;
        }
    }
    
    return true;
}

static bool validate_elf32_header(const Elf32_Ehdr *ehdr) {
    /* Check magic */
    if (ehdr->e_ident[0] != 0x7f ||
        ehdr->e_ident[1] != 'E' ||
        ehdr->e_ident[2] != 'L' ||
        ehdr->e_ident[3] != 'F') {
        return false;
    }
    
    /* Check class */
    if (ehdr->e_ident[4] != ELFCLASS32) {
        return false;
    }
    
    /* Check data encoding */
    if (ehdr->e_ident[5] != ELFDATA2LSB && ehdr->e_ident[5] != ELFDATA2MSB) {
        return false;
    }
    
    /* Check version */
    if (ehdr->e_ident[6] != 1) {
        return false;
    }
    
    /* Check type */
    if (ehdr->e_type < ET_NONE || ehdr->e_type > ET_HIPROC) {
        return false;
    }
    
    /* Check version field */
    if (ehdr->e_version != 1) {
        return false;
    }
    
    return true;
}

int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
    if (size < EI_NIDENT) {
        return 0;
    }
    
    /* Check if it's an ELF file */
    if (data[0] != 0x7f || data[1] != 'E' || data[2] != 'L' || data[3] != 'F') {
        return 0;
    }
    
    uint8_t elf_class = data[4];
    
    if (elf_class == ELFCLASS64) {
        if (size < sizeof(Elf64_Ehdr)) {
            return 0;
        }
        const Elf64_Ehdr *ehdr = (const Elf64_Ehdr *)data;
        validate_elf64_header(ehdr);
    } else if (elf_class == ELFCLASS32) {
        if (size < sizeof(Elf32_Ehdr)) {
            return 0;
        }
        const Elf32_Ehdr *ehdr = (const Elf32_Ehdr *)data;
        validate_elf32_header(ehdr);
    }
    
    return 0;
}

#ifdef FUZZ_MAIN
int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <input_file>\n", argv[0]);
        return 1;
    }
    
    FILE *f = fopen(argv[1], "rb");
    if (!f) {
        perror("fopen");
        return 1;
    }
    
    fseek(f, 0, SEEK_END);
    long size = ftell(f);
    fseek(f, 0, SEEK_SET);
    
    uint8_t *data = malloc(size);
    if (!data) {
        fclose(f);
        return 1;
    }
    
    if (fread(data, 1, size, f) != (size_t)size) {
        free(data);
        fclose(f);
        return 1;
    }
    
    fclose(f);
    LLVMFuzzerTestOneInput(data, size);
    free(data);
    
    return 0;
}
#endif
