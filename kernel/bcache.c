/*
 * Block page cache (CIOS dev queue job #138).
 *
 * 32 entries, 512-byte sectors, keyed by (device, block), LRU eviction
 * by a monotonically increasing access counter (no lists: the table
 * is tiny, a linear scan is the cheapest correct structure here).
 * Reads fill the cache on a miss; writes are write-through, updating
 * any cached copy, so cached data is never stale. Write-through also
 * means a crash loses nothing the caller thought was written — the
 * cache is a pure read accelerator, never a dirty store.
 */
#include "include/bcache.h"
#include "include/block.h"
#include "include/arch_hal.h"
#include <stdint.h>

struct bcache_entry {
    struct block_dev *dev;
    uint64_t lba;
    uint64_t last_used;
    uint8_t data[BCACHE_SECTOR];
    int valid;
};

static struct bcache_entry cache[BCACHE_ENTRIES];
static uint64_t bcache_clock;
static uint64_t bcache_hits;
static uint64_t bcache_misses;

void bcache_init(void) {
    int i;
    for (i = 0; i < BCACHE_ENTRIES; i++)
        cache[i].valid = 0;
    bcache_clock = 0;
    bcache_hits = 0;
    bcache_misses = 0;
}

static struct bcache_entry *bcache_find(struct block_dev *dev, uint64_t lba) {
    int i;
    for (i = 0; i < BCACHE_ENTRIES; i++) {
        if (cache[i].valid && cache[i].dev == dev && cache[i].lba == lba)
            return &cache[i];
    }
    return 0;
}

/* First invalid slot, else the least recently used entry. */
static struct bcache_entry *bcache_evict(void) {
    int i;
    int victim = -1;
    uint64_t oldest = 0;
    for (i = 0; i < BCACHE_ENTRIES; i++) {
        if (!cache[i].valid)
            return &cache[i];
        if (victim < 0 || cache[i].last_used < oldest) {
            victim = i;
            oldest = cache[i].last_used;
        }
    }
    return &cache[victim];
}

static int bcache_read_one(struct block_dev *dev, uint64_t lba, uint8_t *buf) {
    struct bcache_entry *e = bcache_find(dev, lba);
    int i;
    bcache_clock++;
    if (e) {
        bcache_hits++;
        e->last_used = bcache_clock;
        for (i = 0; i < BCACHE_SECTOR; i++)
            buf[i] = e->data[i];
        return 0;
    }
    bcache_misses++;
    e = bcache_evict();
    if (block_read(lba, e->data, 1))
        return -1;
    e->dev = dev;
    e->lba = lba;
    e->last_used = bcache_clock;
    e->valid = 1;
    for (i = 0; i < BCACHE_SECTOR; i++)
        buf[i] = e->data[i];
    return 0;
}

int bcache_read(uint64_t lba, void *buf, uint32_t nsect) {
    struct block_dev *dev = block_get();
    uint32_t i;
    if (!dev || !buf)
        return -1;
    for (i = 0; i < nsect; i++) {
        if (bcache_read_one(dev, lba + i, (uint8_t *)buf + i * BCACHE_SECTOR))
            return -1;
    }
    return 0;
}

int bcache_write(uint64_t lba, const void *buf, uint32_t nsect) {
    struct block_dev *dev = block_get();
    uint32_t i;
    int j;
    if (!dev || !buf)
        return -1;
    if (block_write(lba, buf, nsect))
        return -1;
    /* Write-through: refresh any cached copy of the sectors written. */
    for (i = 0; i < nsect; i++) {
        struct bcache_entry *e = bcache_find(dev, lba + i);
        if (!e)
            continue;
        bcache_clock++;
        e->last_used = bcache_clock;
        for (j = 0; j < BCACHE_SECTOR; j++)
            e->data[j] = ((const uint8_t *)buf)[i * BCACHE_SECTOR + j];
    }
    return 0;
}

void bcache_invalidate(uint64_t lba) {
    struct block_dev *dev = block_get();
    struct bcache_entry *e;
    if (!dev)
        return;
    e = bcache_find(dev, lba);
    if (e)
        e->valid = 0;
}

void bcache_invalidate_all(void) {
    int i;
    for (i = 0; i < BCACHE_ENTRIES; i++)
        cache[i].valid = 0;
}

void bcache_stats(uint64_t *hits, uint64_t *misses) {
    if (hits)
        *hits = bcache_hits;
    if (misses)
        *misses = bcache_misses;
}

static void bcache_dec(uint64_t v) {
    char buf[24];
    int i = 0;
    if (!v) { arch_write("0"); return; }
    while (v) { buf[i++] = '0' + (v % 10); v /= 10; }
    while (i--) {
        char c[2] = { buf[i], 0 };
        arch_write(c);
    }
}

void bcache_report(void) {
    arch_write("bcache: entries=");
    bcache_dec(BCACHE_ENTRIES);
    arch_write(" hits=");
    bcache_dec(bcache_hits);
    arch_write(" misses=");
    bcache_dec(bcache_misses);
    arch_write("\n");
}
