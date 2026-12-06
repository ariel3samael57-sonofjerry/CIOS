#pragma once
#include <stdint.h>

#define BLOCK_SECTOR_SIZE 512
/* AIFS addresses storage in 4 KiB blocks; the shim maps them onto 512 B sectors. */
#define BLOCK_AIFS_BLOCK_SIZE 4096
#define BLOCK_SECTORS_PER_4K (BLOCK_AIFS_BLOCK_SIZE / BLOCK_SECTOR_SIZE)
/* Depth of the async submission ring (block_submit / block_poll). */
#define BLOCK_QUEUE_DEPTH 32

/* Return codes beyond 0 / -1. */
#define BLOCK_EUNSUPP (-2)   /* device does not implement the operation */
#define BLOCK_ERANGE  (-3)   /* request runs past the end of the device */

struct block_dev {
    int      present;
    uint64_t nsectors;
    char     name[16];
    int (*read)(uint64_t lba, void *buf, uint32_t nsect);
    int (*write)(uint64_t lba, const void *buf, uint32_t nsect);
    /* Optional (NULL when unsupported). Drivers set these by assignment on
     * static storage, so existing drivers get NULL without code changes. */
    int (*flush)(void);                            /* NULL: write-through device */
    int (*discard)(uint64_t lba, uint32_t nsect);  /* NULL: discard unsupported  */
};

enum block_op { BLOCK_OP_READ = 0, BLOCK_OP_WRITE, BLOCK_OP_FLUSH, BLOCK_OP_DISCARD };

typedef void (*block_done_fn)(void *ctx, int status);

/* One asynchronous request. The caller owns the storage and must keep it
 * (and buf) alive until `done` runs. `status` holds the result after
 * completion. */
struct block_req {
    enum block_op op;
    uint64_t      lba;
    void         *buf;
    uint32_t      nsect;
    block_done_fn done;
    void         *ctx;
    int           status;
};

/* Returns 0 on success */
int  block_init(void);
struct block_dev *block_get(void);
/* Select the active device (late registration, ramdisks, host tests).
 * Clears any queued requests. */
void block_set_dev(struct block_dev *d);
int  block_read(uint64_t lba, void *buf, uint32_t nsect);
int  block_write(uint64_t lba, const void *buf, uint32_t nsect);
void block_report(void);

/* Slice B (DRIVERS D6): flush, discard, async completion, AIFS 4K shim. */
int  block_flush(void);                              /* 0 ok (also write-through), -1 error */
int  block_discard(uint64_t lba, uint32_t nsect);    /* 0, -1, BLOCK_EUNSUPP, BLOCK_ERANGE */
int  block_submit(struct block_req *req);            /* 0 queued, -1 bad request or ring full */
int  block_poll(void);                               /* run queued requests; returns number completed */
int  block_pending(void);                            /* requests waiting in the ring */
int  aifs_block_read(uint64_t blk, void *buf, uint32_t nblocks);
int  aifs_block_write(uint64_t blk, const void *buf, uint32_t nblocks);
