#ifndef KERNEL_AIOS_H
#define KERNEL_AIOS_H

#include <stdint.h>

// Define necessary types and structures here
typedef struct {
    uint32_t image_size;
    uint8_t *image_data;
} UEFIImage;

void load_aios_image(UEFIImage *image);

#endif // KERNEL_AIOS_H
