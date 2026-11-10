#pragma once
#include <stdint.h>

/* Phase T/X — telemetry + online learning + offline weight blobs */

struct telem_sample {
    uint32_t ticks;
    uint32_t mem_free_pages;
    uint32_t mem_total_pages;
    uint32_t observe_n;
    uint32_t journal_n;
    uint32_t syscall_hint;
};

#define LEARN_BLOB_MAGIC 0x4C524E31u /* LRN1 */
#define LEARN_BLOB_PATH  "var/lib/learn.weights"

struct learn_blob {
    uint32_t magic;
    uint32_t version;
    uint32_t w_mem, w_act, w_stb;
    uint32_t samples;
    uint32_t reserved[4];
};

void learn_init(void);
void learn_note_syscall(void);
void learn_sample(void);
void learn_update(void);
int  learn_hint_sched(void);
int  learn_hint_agent(void);       /* policy-gated */
void learn_report(void);
const struct telem_sample *learn_last(void);
uint32_t learn_weight(int idx);

/* Phase X */
int  learn_export(const char *path);  /* 0 ok */
int  learn_import(const char *path);  /* 0 ok; validates magic */
void learn_set_weights(uint32_t m, uint32_t a, uint32_t s);
