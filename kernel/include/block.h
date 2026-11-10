#pragma once
#include <stdint.h>

#define BLOCK_SECTOR_SIZE 512

struct block_dev {
    int      present;
    uint64_t nsectors;
    char     name[16];
    int (*read)(uint64_t lba, void *buf, uint32_t nsect);
    int (*write)(uint64_t lba, const void *buf, uint32_t nsect);
};

/* Returns 0 on success */
int  block_init(void);
struct block_dev *block_get(void);
int  block_read(uint64_t lba, void *buf, uint32_t nsect);
int  block_write(uint64_t lba, const void *buf, uint32_t nsect);
void block_report(void);
