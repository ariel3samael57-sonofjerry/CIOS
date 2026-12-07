#ifndef __CIOS_UEFI_H__
#define __CIOS_UEFI_H__

#include <stdint.h>

typedef struct {
    uint32_t signature;
    uint32_t revision;
    uint32_t header_size;
    uint32_t checksum;
    uint32_t reserved;
} UEFI_IMAGE_HEADER;

int load_uefi_image(const char *filename);

#endif /* __CIOS_UEFI_H__ */
