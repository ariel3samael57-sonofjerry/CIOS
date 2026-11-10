#include "include/learn.h"
#include "include/kernel.h"
#include "include/observe.h"
#include "include/journal.h"
#include "include/vfs.h"
#include "include/policy.h"
#include "include/diskfs.h"


#define TELEM_RING 32
#define W_MEM 0
#define W_ACT 1
#define W_STB 2

static struct telem_sample ring[TELEM_RING];
static int head, count;
static uint32_t weights[3] = { 50, 50, 50 }; /* 0..100 */
static uint32_t syscall_roll;
static struct telem_sample last;

void learn_init(void) {
    head = count = 0;
    syscall_roll = 0;
    weights[0] = weights[1] = weights[2] = 50;
    last.ticks = 0;
}

void learn_note_syscall(void) {
    syscall_roll++;
}

void learn_sample(void) {
    struct telem_sample s;
    s.ticks = (uint32_t)timer_ticks();
    s.mem_free_pages = (uint32_t)pmm_free_count();
    s.mem_total_pages = (uint32_t)pmm_total_count();
    s.observe_n = (uint32_t)observe_count();
    s.journal_n = (uint32_t)journal_count();
    s.syscall_hint = syscall_roll;
    syscall_roll = 0;
    ring[head] = s;
    head = (head + 1) % TELEM_RING;
    if (count < TELEM_RING) count++;
    last = s;
}

static uint32_t ema(uint32_t old, uint32_t neu, uint32_t a /*0..100*/) {
    /* old*(100-a)/100 + neu*a/100 */
    return (old * (100 - a) + neu * a) / 100;
}

void learn_update(void) {
    if (count < 2) {
        learn_sample();
        return;
    }
    learn_sample();
    /* mem pressure 0..100 */
    uint32_t used = 0;
    if (last.mem_total_pages)
        used = 100 - (last.mem_free_pages * 100) / last.mem_total_pages;
    if (used > 100) used = 100;
    /* activity from observe + syscalls */
    uint32_t act = last.observe_n * 3 + last.syscall_hint;
    if (act > 100) act = 100;
    /* stability inverse of journal growth noise — use observe as proxy */
    uint32_t stb = 100 - (act > 80 ? 40 : act / 2);
    weights[W_MEM] = ema(weights[W_MEM], used, 20);
    weights[W_ACT] = ema(weights[W_ACT], act, 25);
    weights[W_STB] = ema(weights[W_STB], stb, 15);
    journal_log(JRN_DBG, "learn update");
}

int learn_hint_sched(void) {
    /* high mem pressure or high activity → shorter quantum hint */
    if (weights[W_MEM] > 70 || weights[W_ACT] > 70) return 1;
    if (weights[W_STB] > 70 && weights[W_ACT] < 30) return 3;
    return 2;
}

int learn_hint_agent(void) {
    int h = 0;
    if (weights[W_ACT] > 60) h = 2;
    else if (weights[W_ACT] > 25) h = 1;
    /* Phase X: policy always wins — when enforcing, never aggressive */
    if (policy_is_enforcing() && h > 1)
        h = 1;
    if (policy_is_enforcing() && policy_check(17) < 0 && h > 0)
        h = 0; /* SYS_KILL denied → agent idle */
    return h;
}

uint32_t learn_weight(int idx) {
    if (idx < 0 || idx > 2) return 0;
    return weights[idx];
}

const struct telem_sample *learn_last(void) { return &last; }

void learn_report(void) {
    console_write("learn/telemetry:\n");
    console_write("  samples=");
    console_write_dec((uint64_t)count);
    console_write("  mem_w=");
    console_write_dec(weights[W_MEM]);
    console_write("  act_w=");
    console_write_dec(weights[W_ACT]);
    console_write("  stb_w=");
    console_write_dec(weights[W_STB]);
    console_write("\n  hint_sched=");
    console_write_dec((uint64_t)learn_hint_sched());
    console_write("  hint_agent=");
    console_write_dec((uint64_t)learn_hint_agent());
    console_write("\n  last: free=");
    console_write_dec(last.mem_free_pages);
    console_write("/");
    console_write_dec(last.mem_total_pages);
    console_write(" obs=");
    console_write_dec(last.observe_n);
    console_write(" jrnl=");
    console_write_dec(last.journal_n);
    console_write("\n");
}


void learn_set_weights(uint32_t m, uint32_t a, uint32_t s) {
    if (m > 100) m = 100;
    if (a > 100) a = 100;
    if (s > 100) s = 100;
    weights[W_MEM] = m;
    weights[W_ACT] = a;
    weights[W_STB] = s;
}

int learn_export(const char *path) {
    if (!path || !path[0]) path = LEARN_BLOB_PATH;
    struct learn_blob b;
    b.magic = LEARN_BLOB_MAGIC;
    b.version = 1;
    b.w_mem = weights[W_MEM];
    b.w_act = weights[W_ACT];
    b.w_stb = weights[W_STB];
    b.samples = (uint32_t)count;
    for (int i = 0; i < 4; i++) b.reserved[i] = 0;
    if (vfs_write(path, (const char *)&b, (int)sizeof(b)) < 0)
        return -1;
    diskfs_sync();
    journal_log(JRN_INFO, "learn export ok");
    return 0;
}

int learn_import(const char *path) {
    if (!path || !path[0]) path = LEARN_BLOB_PATH;
    char buf[64];
    int n = vfs_read(path, buf, (int)sizeof(buf));
    if (n < (int)sizeof(struct learn_blob))
        return -1;
    struct learn_blob *b = (struct learn_blob *)(void *)buf;
    if (b->magic != LEARN_BLOB_MAGIC || b->version != 1)
        return -1;
    learn_set_weights(b->w_mem, b->w_act, b->w_stb);
    journal_log(JRN_INFO, "learn import ok");
    observe_post(OBS_KIND_EVOLVE, b->w_act, b->w_mem, 0);
    return 0;
}
