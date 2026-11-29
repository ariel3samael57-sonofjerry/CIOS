/* userland/malloc.c — M6 #165: malloc/free/calloc/realloc over sys_mmap.
 *
 * A first-fit freelist allocator. Memory comes from the kernel in whole
 * pages via sys_mmap (SYS_MMAP 49, anonymous private, PROT_READ|PROT_WRITE;
 * see kernel/syscall.c #88): each mmap'd region ("chunk") is tiled by
 * blocks, each block is
 *     [32-byte header][payload][8-byte footer]
 * The header holds the total block size (multiple of 16) and the freelist
 * link; the footer repeats the size so free() can find the previous block
 * and coalesce both ways. A chunk whose blocks are all free coalesces
 * into one block covering the whole chunk and is returned with sys_munmap.
 * Sizes are defensive: free() ignores pointers that do not point at a
 * plausible block inside a known chunk instead of corrupting the heap.
 */
#include "libc.h"

#define MALLOC_ALIGN 16
#define MALLOC_HDR 32          /* header bytes before the payload */
#define MALLOC_FTR 8           /* footer bytes (block size) after payload */
#define MALLOC_MIN_BLOCK 64    /* smallest splittable remainder */
#define MALLOC_CHUNK_MIN (16 * 1024)
#define MALLOC_MAX_CHUNKS 64
#define MALLOC_PAGE 4096

struct mhdr {
    unsigned long size;        /* total block size, multiple of 16 */
    struct mhdr *next;         /* freelist link (valid only when free) */
    int free;
};

struct mchunk {
    void *base;
    unsigned long len;
};

static struct mhdr *free_list;
static struct mchunk chunks[MALLOC_MAX_CHUNKS];
static int nchunks;

static unsigned long align_up(unsigned long v, unsigned long a) {
    return (v + a - 1) & ~(a - 1);
}

static void block_set(struct mhdr *b, unsigned long size, int is_free) {
    b->size = size;
    b->free = is_free;
    b->next = 0;
    *(unsigned long *)((char *)b + size - MALLOC_FTR) = size;
}

static struct mchunk *find_chunk(void *p) {
    for (int i = 0; i < nchunks; i++) {
        char *base = (char *)chunks[i].base;
        if ((char *)p >= base && (char *)p < base + chunks[i].len)
            return &chunks[i];
    }
    return 0;
}

static int block_sane(struct mchunk *c, struct mhdr *b) {
    if (!c || !b) return 0;
    char *base = (char *)c->base;
    char *end = base + c->len;
    char *p = (char *)b;
    if (p < base || p + MALLOC_HDR + MALLOC_FTR > end) return 0;
    if (b->size < MALLOC_MIN_BLOCK || (b->size & 15)) return 0;
    if (p + (long)b->size > end) return 0;
    if (*(unsigned long *)(p + b->size - MALLOC_FTR) != b->size) return 0;
    return 1;
}

static void free_list_remove(struct mhdr *b) {
    struct mhdr **pp = &free_list;
    while (*pp) {
        if (*pp == b) {
            *pp = b->next;
            b->next = 0;
            return;
        }
        pp = &(*pp)->next;
    }
}

static void free_list_push(struct mhdr *b) {
    b->next = free_list;
    free_list = b;
}

/* Split `need` bytes off the front of b; the remainder (if big enough)
 * becomes a new free block. Returns the remainder or 0. */
static struct mhdr *block_split(struct mhdr *b, unsigned long need) {
    unsigned long rest = b->size - need;
    if (rest < MALLOC_MIN_BLOCK) return 0;
    struct mhdr *r = (struct mhdr *)((char *)b + need);
    block_set(r, rest, 1);
    block_set(b, need, b->free);
    return r;
}

static void *chunk_alloc(unsigned long need) {
    unsigned long len = need > MALLOC_CHUNK_MIN ? need : MALLOC_CHUNK_MIN;
    len = align_up(len, MALLOC_PAGE);
    if (nchunks >= MALLOC_MAX_CHUNKS) return 0;
    void *base = mmap(0, len, PROT_READ | PROT_WRITE);
    if (base == MAP_FAILED) return 0;
    chunks[nchunks].base = base;
    chunks[nchunks].len = len;
    nchunks++;
    struct mhdr *b = (struct mhdr *)base;
    block_set(b, len, 1);
    return base;
}

/* Internal allocator; malloc() is a thin wrapper so GCC cannot turn
 * calloc's malloc+zero loop into a recursive calloc call (the
 * malloc+memset -> calloc pattern only matches a call to malloc). */
static void *malloc_impl(unsigned long n) {
    if (n == 0) return 0;
    unsigned long need = align_up(n + MALLOC_HDR + MALLOC_FTR, MALLOC_ALIGN);
    if (need < MALLOC_MIN_BLOCK) need = MALLOC_MIN_BLOCK;
    /* First fit in the freelist. */
    struct mhdr **pp = &free_list;
    while (*pp) {
        struct mhdr *b = *pp;
        if (b->size >= need) {
            *pp = b->next;
            b->next = 0;
            struct mhdr *rest = block_split(b, need);
            if (rest) free_list_push(rest);
            block_set(b, b->size, 0);
            return (char *)b + MALLOC_HDR;
        }
        pp = &(*pp)->next;
    }
    /* No fit: mmap a fresh chunk and carve from it. */
    void *base = chunk_alloc(need);
    if (!base) return 0;
    struct mhdr *b = (struct mhdr *)base;
    struct mhdr *rest = block_split(b, need);
    if (rest) free_list_push(rest);
    block_set(b, b->size, 0);
    return (char *)b + MALLOC_HDR;
}

void *malloc(unsigned long n) {
    return malloc_impl(n);
}

void free(void *p) {
    if (!p) return;
    struct mhdr *b = (struct mhdr *)((char *)p - MALLOC_HDR);
    struct mchunk *c = find_chunk(b);
    if (!block_sane(c, b)) return; /* not our block: ignore, do not corrupt */
    char *base = (char *)c->base;
    char *end = base + c->len;
    block_set(b, b->size, 1);
    /* Coalesce with following free blocks. Loop: each merge extends
     * the block, so the new next neighbor may itself be free. */
    for (;;) {
        char *np = (char *)b + b->size;
        if (np >= end) break;
        struct mhdr *nb = (struct mhdr *)np;
        if (!block_sane(c, nb) || !nb->free) break;
        free_list_remove(nb);
        block_set(b, b->size + nb->size, 1);
    }
    /* Coalesce with preceding free blocks (size in the footer before
     * us). Loop: after merging with the previous block, its own
     * predecessor may also be free. (Merging backward does not move
     * the block end, so no forward re-check is needed afterwards.) */
    for (;;) {
        if ((char *)b <= base) break;
        unsigned long prev_size = *(unsigned long *)((char *)b - MALLOC_FTR);
        if (prev_size < MALLOC_HDR + MALLOC_FTR || (prev_size & 15)) break;
        struct mhdr *pb = (struct mhdr *)((char *)b - prev_size);
        if (!block_sane(c, pb) || !pb->free) break;
        free_list_remove(pb);
        block_set(pb, pb->size + b->size, 1);
        b = pb;
    }
    /* Whole chunk free: hand it back to the kernel. */
    if ((char *)b == base && b->size == c->len) {
        munmap(c->base, c->len);
        int idx = (int)(c - chunks);
        nchunks--;
        for (int i = idx; i < nchunks; i++) chunks[i] = chunks[i + 1];
        return;
    }
    free_list_push(b);
}

void *calloc(unsigned long n, unsigned long sz) {
    if (sz != 0 && n > (unsigned long)-1 / sz) return 0;
    unsigned long total = n * sz;
    void *p = malloc_impl(total);
    if (!p) return 0;
    for (unsigned long i = 0; i < total; i++)
        ((unsigned char *)p)[i] = 0;
    return p;
}

void *realloc(void *p, unsigned long n) {
    if (!p) return malloc_impl(n);
    if (n == 0) {
        free(p);
        return 0;
    }
    struct mhdr *b = (struct mhdr *)((char *)p - MALLOC_HDR);
    struct mchunk *c = find_chunk(b);
    if (!block_sane(c, b)) return 0;
    unsigned long need = align_up(n + MALLOC_HDR + MALLOC_FTR, MALLOC_ALIGN);
    if (need < MALLOC_MIN_BLOCK) need = MALLOC_MIN_BLOCK;
    if (b->size >= need) {
        struct mhdr *rest = block_split(b, need);
        if (rest) free_list_push(rest);
        return p;
    }
    unsigned long old_payload = b->size - MALLOC_HDR - MALLOC_FTR;
    void *np = malloc_impl(n);
    if (!np) return 0;
    unsigned long copy = old_payload < n ? old_payload : n;
    for (unsigned long i = 0; i < copy; i++)
        ((unsigned char *)np)[i] = ((unsigned char *)p)[i];
    free(p);
    return np;
}
