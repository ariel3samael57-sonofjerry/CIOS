/* Host test for kernel/block.c slice B (DRIVERS D6): flush, discard,
 * async completion ring and the AIFS 4K shim, against a RAM fake device.
 * Never boots anything; compiles block.c for the host with stubs. */
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include "block.h"

/* ---- stubs for symbols block.c references ---- */
void arch_write(const char *s) { (void)s; }
int virtio_blk_init(void) { return -1; }
struct block_dev *virtio_blk_dev(void) { return 0; }
int virtio_blk_pci_init(void) { return -1; }
struct block_dev *virtio_blk_pci_dev(void) { return 0; }
int nvme_init(void) { return -1; }
struct block_dev *nvme_block_dev(void) { return 0; }

#define NSECT 256
static uint8_t disk[NSECT * BLOCK_SECTOR_SIZE];
static int flushes, discards, reads, writes, fail_next;

static int f_read(uint64_t lba, void *buf, uint32_t n) {
    reads++;
    if (fail_next) { fail_next = 0; return -1; }
    memcpy(buf, disk + lba * BLOCK_SECTOR_SIZE, (size_t)n * BLOCK_SECTOR_SIZE);
    return 0;
}
static int f_write(uint64_t lba, const void *buf, uint32_t n) {
    writes++;
    memcpy(disk + lba * BLOCK_SECTOR_SIZE, buf, (size_t)n * BLOCK_SECTOR_SIZE);
    return 0;
}
static int f_flush(void) { flushes++; return 0; }
static int f_discard(uint64_t lba, uint32_t n) {
    discards++;
    memset(disk + lba * BLOCK_SECTOR_SIZE, 0, (size_t)n * BLOCK_SECTOR_SIZE);
    return 0;
}

static int fails;
#define CHECK(c, m) do { if (!(c)) { printf("FAIL %s\n", m); fails++; } } while (0)

static int order[64], norder;
static void on_done(void *ctx, int status) { order[norder++] = (int)(intptr_t)ctx * 10 + (status == 0 ? 0 : 1); }

static struct block_req chain_req;
static uint8_t chain_buf[BLOCK_SECTOR_SIZE];
static void on_done_resubmit(void *ctx, int status) {
    (void)ctx; (void)status;
    chain_req.op = BLOCK_OP_READ; chain_req.lba = 1; chain_req.buf = chain_buf; chain_req.nsect = 1;
    chain_req.done = on_done; chain_req.ctx = (void *)(intptr_t)9;
    block_submit(&chain_req);
}

int main(void) {
    struct block_dev d;
    memset(&d, 0, sizeof d);
    d.present = 1; d.nsectors = NSECT; strcpy(d.name, "ramfake");
    d.read = f_read; d.write = f_write;

    /* Unset flush/discard (legacy driver): flush is a no-op success, discard unsupported. */
    block_set_dev(&d);
    CHECK(block_flush() == 0, "write-through flush ok");
    CHECK(block_discard(0, 8) == BLOCK_EUNSUPP, "discard unsupported");
    d.flush = f_flush; d.discard = f_discard;
    CHECK(block_flush() == 0 && flushes == 1, "flush calls driver");

    /* Discard: range checks and zeroing. */
    memset(disk, 0xAB, sizeof disk);
    CHECK(block_discard(8, 8) == 0 && disk[8 * 512] == 0 && disk[16 * 512] == 0xAB, "discard zeroes range only");
    CHECK(block_discard(250, 10) == BLOCK_ERANGE, "discard past end rejected");
    CHECK(block_discard(UINT64_MAX - 1, 4) == BLOCK_ERANGE, "discard lba overflow rejected");
    CHECK(block_discard(5, 0) == 0, "zero-length discard ok");

    /* AIFS 4K shim: block 3 = sectors 24..31. */
    uint8_t blk[BLOCK_AIFS_BLOCK_SIZE * 2], back[BLOCK_AIFS_BLOCK_SIZE * 2];
    for (int i = 0; i < (int)sizeof blk; i++) blk[i] = (uint8_t)(i * 7);
    CHECK(aifs_block_write(3, blk, 2) == 0, "aifs write 2 blocks");
    CHECK(memcmp(disk + 24 * 512, blk, sizeof blk) == 0, "aifs block 3 maps to sector 24");
    memset(back, 0, sizeof back);
    CHECK(aifs_block_read(3, back, 2) == 0 && memcmp(back, blk, sizeof blk) == 0, "aifs read back");
    CHECK(aifs_block_read(31, back, 2) == BLOCK_ERANGE, "aifs read past end (block 32 of 32)");
    CHECK(aifs_block_read(31, back, 1) == 0, "aifs last block ok");
    CHECK(aifs_block_read(UINT64_MAX / 4, back, 1) == -1, "aifs blk overflow rejected");
    CHECK(aifs_block_read(0, 0, 1) == -1, "aifs NULL buf");

    /* Async ring: completions run in submit order with per-request status. */
    uint8_t b1[512], b2[512];
    memset(b1, 0x11, 512);
    struct block_req w = { BLOCK_OP_WRITE, 40, b1, 1, on_done, (void *)(intptr_t)1, 0 };
    struct block_req r = { BLOCK_OP_READ, 40, b2, 1, on_done, (void *)(intptr_t)2, 0 };
    struct block_req f = { BLOCK_OP_FLUSH, 0, 0, 0, on_done, (void *)(intptr_t)3, 0 };
    struct block_req bad = { BLOCK_OP_READ, 255, b2, 4, on_done, (void *)(intptr_t)4, 0 };
    CHECK(block_submit(&w) == 0 && block_submit(&r) == 0 && block_submit(&f) == 0 && block_submit(&bad) == 0, "submit 4");
    CHECK(block_pending() == 4 && w.status == 1, "queued, in flight");
    CHECK(norder == 0, "nothing completes before poll");
    CHECK(block_poll() == 4, "poll completes 4");
    CHECK(norder == 4 && order[0] == 10 && order[1] == 20 && order[2] == 30 && order[3] == 41, "in-order callbacks + status");
    CHECK(memcmp(b1, b2, 512) == 0, "read after write sees data");
    CHECK(bad.status == BLOCK_ERANGE && block_pending() == 0, "range error reported");

    /* Ring full and bad requests. */
    struct block_req many[BLOCK_QUEUE_DEPTH + 1];
    int ok = 0;
    for (int i = 0; i <= BLOCK_QUEUE_DEPTH; i++) {
        many[i] = (struct block_req){ BLOCK_OP_FLUSH, 0, 0, 0, 0, 0, 0 };
        ok += block_submit(&many[i]) == 0;
    }
    CHECK(ok == BLOCK_QUEUE_DEPTH, "ring caps at depth");
    CHECK(block_poll() == BLOCK_QUEUE_DEPTH && block_pending() == 0, "drained");
    struct block_req nobuf = { BLOCK_OP_READ, 0, 0, 1, 0, 0, 0 };
    CHECK(block_submit(&nobuf) == -1 && block_submit(0) == -1, "bad requests refused");

    /* A callback that resubmits is completed on the NEXT poll, not this one. */
    norder = 0;
    struct block_req first = { BLOCK_OP_FLUSH, 0, 0, 0, on_done_resubmit, 0, 0 };
    block_submit(&first);
    CHECK(block_poll() == 1 && block_pending() == 1, "resubmitted work deferred");
    CHECK(block_poll() == 1 && norder == 1 && order[0] == 90, "deferred work completes");

    /* Driver failure propagates through the async path. */
    fail_next = 1; norder = 0;
    struct block_req fr = { BLOCK_OP_READ, 0, b2, 1, on_done, (void *)(intptr_t)5, 0 };
    block_submit(&fr); block_poll();
    CHECK(fr.status == -1 && order[0] == 51, "driver error reported");

    /* No device. */
    block_set_dev(0);
    CHECK(block_flush() == -1 && block_discard(0, 1) == -1 && block_submit(&f) == -1, "no device");

    if (fails) { printf("block layer slice B: %d failure(s)\n", fails); return 1; }
    printf("block layer slice B: ok\n");
    return 0;
}
