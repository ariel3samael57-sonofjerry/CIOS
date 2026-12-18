#ifndef SEAL_REGISTER_MAP_H
#define SEAL_REGISTER_MAP_H

typedef struct {
    unsigned long addr;
    unsigned long value;
} seal_reg_entry;

static inline void seal_reg_write(seal_reg_entry *map, unsigned long val) {
    *(volatile unsigned long *)map->addr = val;
}

#endif
