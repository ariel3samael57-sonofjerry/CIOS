/* SPDX-License-Identifier: Apache-2.0 */
/* CIOS M0 kernel memory map unit tests (host-testable) */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <assert.h>

/* Mock kernel memory map structures for host testing */
typedef struct {
    uintptr_t base;
    size_t size;
    uint32_t flags;
} cios_mem_region_t;

typedef struct {
    cios_mem_region_t regions[16];
    size_t count;
} cios_mem_map_t;

#define CIOS_MEM_FLAG_READ   0x1
#define CIOS_MEM_FLAG_WRITE  0x2
#define CIOS_MEM_FLAG_EXEC   0x4
#define CIOS_MEM_FLAG_KERNEL 0x8

static cios_mem_map_t g_mem_map;

static void mem_map_init(void)
{
    memset(&g_mem_map, 0, sizeof(g_mem_map));
}

static int mem_map_add_region(uintptr_t base, size_t size, uint32_t flags)
{
    if (g_mem_map.count >= 16)
        return -1;
    if (size == 0)
        return -1;
    if (base & 0xFFF)  /* page aligned */
        return -1;
    if (size & 0xFFF)
        return -1;

    g_mem_map.regions[g_mem_map.count++] = (cios_mem_region_t){
        .base = base,
        .size = size,
        .flags = flags
    };
    return 0;
}

static const cios_mem_region_t *mem_map_find_region(uintptr_t addr)
{
    for (size_t i = 0; i < g_mem_map.count; i++) {
        const cios_mem_region_t *r = &g_mem_map.regions[i];
        if (addr >= r->base && addr < r->base + r->size)
            return r;
    }
    return NULL;
}

static int mem_map_check_perms(uintptr_t addr, uint32_t required)
{
    const cios_mem_region_t *r = mem_map_find_region(addr);
    if (!r)
        return -1;
    return (r->flags & required) == required ? 0 : -1;
}

/* Test cases */
static void test_mem_map_basic(void)
{
    mem_map_init();
    assert(g_mem_map.count == 0);

    assert(mem_map_add_region(0x100000, 0x10000, CIOS_MEM_FLAG_READ | CIOS_MEM_FLAG_WRITE) == 0);
    assert(g_mem_map.count == 1);
    assert(g_mem_map.regions[0].base == 0x100000);
    assert(g_mem_map.regions[0].size == 0x10000);
    assert(g_mem_map.regions[0].flags == (CIOS_MEM_FLAG_READ | CIOS_MEM_FLAG_WRITE));
}

static void test_mem_map_alignment(void)
{
    mem_map_init();

    /* Unaligned base should fail */
    assert(mem_map_add_region(0x100001, 0x1000, CIOS_MEM_FLAG_READ) == -1);
    assert(g_mem_map.count == 0);

    /* Unaligned size should fail */
    assert(mem_map_add_region(0x100000, 0x1001, CIOS_MEM_FLAG_READ) == -1);
    assert(g_mem_map.count == 0);

    /* Zero size should fail */
    assert(mem_map_add_region(0x100000, 0, CIOS_MEM_FLAG_READ) == -1);
    assert(g_mem_map.count == 0);

    /* Aligned should succeed */
    assert(mem_map_add_region(0x200000, 0x2000, CIOS_MEM_FLAG_READ) == 0);
    assert(g_mem_map.count == 1);
}

static void test_mem_map_find_region(void)
{
    mem_map_init();
    mem_map_add_region(0x100000, 0x10000, CIOS_MEM_FLAG_READ);
    mem_map_add_region(0x200000, 0x20000, CIOS_MEM_FLAG_WRITE);

    /* Inside first region */
    const cios_mem_region_t *r = mem_map_find_region(0x100000);
    assert(r != NULL);
    assert(r->base == 0x100000);

    r = mem_map_find_region(0x10FFFF);
    assert(r != NULL);
    assert(r->base == 0x100000);

    /* Inside second region */
    r = mem_map_find_region(0x200000);
    assert(r != NULL);
    assert(r->base == 0x200000);

    r = mem_map_find_region(0x21FFFF);
    assert(r != NULL);
    assert(r->base == 0x200000);

    /* Between regions */
    r = mem_map_find_region(0x150000);
    assert(r == NULL);

    /* Before first */
    r = mem_map_find_region(0x0);
    assert(r == NULL);

    /* After last */
    r = mem_map_find_region(0x300000);
    assert(r == NULL);
}

static void test_mem_map_permissions(void)
{
    mem_map_init();
    mem_map_add_region(0x100000, 0x10000, CIOS_MEM_FLAG_READ | CIOS_MEM_FLAG_WRITE);
    mem_map_add_region(0x200000, 0x10000, CIOS_MEM_FLAG_READ | CIOS_MEM_FLAG_EXEC);
    mem_map_add_region(0x300000, 0x10000, CIOS_MEM_FLAG_KERNEL | CIOS_MEM_FLAG_READ | CIOS_MEM_FLAG_WRITE);

    /* RW region */
    assert(mem_map_check_perms(0x100000, CIOS_MEM_FLAG_READ) == 0);
    assert(mem_map_check_perms(0x100000, CIOS_MEM_FLAG_WRITE) == 0);
    assert(mem_map_check_perms(0x100000, CIOS_MEM_FLAG_READ | CIOS_MEM_FLAG_WRITE) == 0);
    assert(mem_map_check_perms(0x100000, CIOS_MEM_FLAG_EXEC) == -1);

    /* RX region */
    assert(mem_map_check_perms(0x200000, CIOS_MEM_FLAG_READ) == 0);
    assert(mem_map_check_perms(0x200000, CIOS_MEM_FLAG_EXEC) == 0);
    assert(mem_map_check_perms(0x200000, CIOS_MEM_FLAG_WRITE) == -1);

    /* Kernel RW region */
    assert(mem_map_check_perms(0x300000, CIOS_MEM_FLAG_KERNEL) == 0);
    assert(mem_map_check_perms(0x300000, CIOS_MEM_FLAG_KERNEL | CIOS_MEM_FLAG_WRITE) == 0);
    assert(mem_map_check_perms(0x300000, CIOS_MEM_FLAG_EXEC) == -1);

    /* Non-existent address */
    assert(mem_map_check_perms(0x400000, CIOS_MEM_FLAG_READ) == -1);
}

static void test_mem_map_capacity(void)
{
    mem_map_init();

    for (int i = 0; i < 16; i++) {
        assert(mem_map_add_region(0x100000 + i * 0x10000, 0x1000, CIOS_MEM_FLAG_READ) == 0);
    }
    assert(g_mem_map.count == 16);

    /* 17th should fail */
    assert(mem_map_add_region(0x200000, 0x1000, CIOS_MEM_FLAG_READ) == -1);
    assert(g_mem_map.count == 16);
}

static void test_mem_map_overlap_handling(void)
{
    mem_map_init();
    mem_map_add_region(0x100000, 0x10000, CIOS_MEM_FLAG_READ);

    /* Overlapping regions are allowed (find_region returns first match) */
    mem_map_add_region(0x100000, 0x10000, CIOS_MEM_FLAG_WRITE);
    assert(g_mem_map.count == 2);

    const cios_mem_region_t *r = mem_map_find_region(0x100000);
    assert(r != NULL);
    assert(r->flags == CIOS_MEM_FLAG_READ);  /* First match wins */
}

int main(void)
{
    test_mem_map_basic();
    test_mem_map_alignment();
    test_mem_map_find_region();
    test_mem_map_permissions();
    test_mem_map_capacity();
    test_mem_map_overlap_handling();
    return 0;
}
