#pragma once
#include <stdint.h>

/*
 * Block page cache (CIOS dev queue job #138). The #136 bcache job
 * never landed (its branch is missing from all repos), so this job
 * carries a minimal one: 32 entries, 512-byte sectors, keyed by
 * (device, block), LRU eviction. Reads hit the cache when present and
 * fill it on a miss; writes are write-through (to disk, then the
 * cached copy is updated), so the cache never goes stale from
 * diskfs's own I/O. diskfs is the kernel's only block I/O user, so
 * routing diskfs covers all disk traffic. Callers that ever write the
 * disk directly must call bcache_invalidate() for the sectors they
 * touched (or bcache_invalidate_all()).
 *
 * bcache_read()/bcache_write() mirror block_read()/block_write():
 * 0 on success, -1 on error. The cache starts empty (static zero
 * init); bcache_init() is the explicit reset. Stats are plain
 * counters, exposed for the shell/report path to print later.
 */
#define BCACHE_SECTOR  512
#define BCACHE_ENTRIES 32

void bcache_init(void);
int  bcache_read(uint64_t lba, void *buf, uint32_t nsect);
int  bcache_write(uint64_t lba, const void *buf, uint32_t nsect);
void bcache_invalidate(uint64_t lba);
void bcache_invalidate_all(void);
void bcache_stats(uint64_t *hits, uint64_t *misses);
void bcache_report(void);
