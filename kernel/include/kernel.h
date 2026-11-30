#pragma once
#include "types.h"

void console_clear(void);
void console_write(const char *s);
void console_write_hex(uint64_t value);
void console_write_dec(uint64_t value);
int  console_tcsetpgrp(int pgid);   /* M5 #158: set tty foreground group */
int  console_tcgetpgrp(void);       /* M5 #158: get tty foreground group */
int  console_is_foreground(int pid); /* M5 #158: pid in the fg group? */
void console_sigint_foreground(void); /* M5 #158: SIGINT to the fg group */
void console_ctrl_c(void);            /* M5 #158: Ctrl-C entry point */

void gdt_init(void);
void gdt_load_tss(void);
void gdt_set_kernel_stack(uint64_t rsp0);
void idt_init(void);
void pit_init(uint32_t hz);
uint64_t timer_ticks(void);

void pmm_init(uint64_t mb2_info);
uint64_t pmm_alloc_frame(void);
void pmm_free_frame(uint64_t paddr);
uint64_t pmm_free_count(void);
uint64_t pmm_total_count(void);
void pmm_report(void);

void vmm_init(void);
int  vmm_map_page(uint64_t virt, uint64_t phys, uint64_t flags);
int  vmm_map_2m(uint64_t virt, uint64_t phys, uint64_t flags);
int  vmm_unmap_page(uint64_t virt);
uint64_t vmm_alloc_kstack(int slot);  /* kernel stack with guard page (job #11) */
uint64_t vmm_get_phys(uint64_t virt);
void vmm_report(void);
uint64_t vmm_get_cr3(void);
void     vmm_set_cr3(uint64_t cr3);
uint64_t vmm_create_user_as(void);  /* new CR3 with kernel maps + empty user window */
uint64_t vmm_clone_user_as(uint64_t parent_cr3); /* P2 COW share of user pages */
int      vmm_cow_fault(uint64_t cr2, uint64_t err); /* 1 if handled */
int      vmm_map_user_page(uint64_t cr3, uint64_t virt, uint64_t phys, uint64_t flags);
int      vmm_split_2m_user_page(uint64_t cr3, uint64_t virt); /* split a 2M PDE into 4K PTEs (identity) */
uint64_t vmm_unmap_user_page(uint64_t cr3, uint64_t virt); /* unmap one 4K user page; returns old PTE (0 if absent) */
void     vmm_user_window_init(uint64_t cr3); /* map USER_BASE..LIMIT identity with U */

#define VMM_PRESENT   (1ULL << 0)
#define VMM_WRITE     (1ULL << 1)
#define VMM_USER      (1ULL << 2)
#define VMM_NX        (1ULL << 63)

void  heap_init(void);
void *kmalloc(size_t size);
void *kcalloc(size_t n, size_t size);
void  kfree(void *ptr);
void  heap_report(void);

typedef void (*thread_fn)(void *arg);
void sched_init(void);
void sched_start(void);
int  thread_create(thread_fn fn, void *arg, const char *name);
void thread_yield(void);
void thread_exit(void);
void thread_set_priority(int id, int prio);
int  thread_get_priority(int id);
void thread_set_cr3(int id, uint64_t cr3);
void thread_set_current_cr3(uint64_t cr3);
int sched_current_pid(void);
void thread_start(int id);
void thread_set_pid(int id, int pid);
void thread_set_current_pid(int pid);
void sched_report(void);
uint64_t *sched_exit_frame_slot(void); /* &current thread's exit_rsp (+8 rbp) */

/* Scheduler priority levels (M2, job #96): 0 is the idle level,
 * 3 is the highest. New threads start at the default level. */
#define SCHED_PRIO_LEVELS 4
#define SCHED_PRIO_IDLE   0
#define SCHED_PRIO_DEFAULT 1
#define SCHED_PRIO_MAX    3
void sched_tick(void);
void timer_sleep_until(uint64_t wake_tick); /* block current thread until tick (M2, job #94) */

#include "proc.h"
#include "syscall.h"

void user_init(void);
void user_enter(void);

int cc_compile(const char *source);
int64_t cc_run(void);
const char *cc_error(void);
void cc_report(void);

/* Framebuffer */
void fb_init(uint64_t mb2_info);
int  fb_active(void);
uint32_t fb_width(void);
uint32_t fb_height(void);
void fb_clear(uint32_t color);
void fb_put_pixel(int x, int y, uint32_t color);
void fb_fill_rect(int x, int y, int w, int h, uint32_t color);
void fb_pixel(int x, int y, uint32_t color);
void fb_draw_char(int x, int y, char c, uint32_t fg, uint32_t bg);
void fb_draw_string(int x, int y, const char *s, uint32_t fg, uint32_t bg);
void fb_map(void);
void fb_report(void);
int  fb_screenshot(const char *path);
uint32_t fb_get_pixel(int x, int y);

/* Block + AIFS */
int  block_init(void);
void block_report(void);
int  diskfs_mount(void);
int  diskfs_sync(void);
int  diskfs_format(void);
void diskfs_report(void);

/* VFS (ramfs) */
void vfs_init(void);
int  vfs_list(char *out, int max);
int  vfs_read(const char *path, char *buf, int max);
int  vfs_write(const char *path, const char *data, int len);

/* GUI */
void gui_run(void);

void shell_run(void);
void kernel_panic(const char *message);
void exception_handler(uint64_t vector, uint64_t err, uint64_t rip, uint64_t cs);
void irq0_handler(void);

/* CPU (x86-64 / amd64 – Intel, AMD, …) */
void cpu_init(void);
void cpu_report(void);
const char *cpu_vendor(void);
const char *cpu_brand(void);
int cpu_has_nx(void);
int cpu_has_apic(void);
int cpu_has_sse2(void);

#define CIOS_VERSION "0.99.0"

void pmm_portable_init(void);
uint64_t pmm_portable_alloc(void);
void pmm_portable_free(uint64_t paddr);
int pmm_portable_selftest(void);

#define CIOS_ARCH "x86_64"


void proc_init(void);
int  proc_spawn(const char *name);
void proc_report(void);

void shell_port_run(void);
void shell_port_demo(void);

int  net_init(void);
int  net_present(void);
void net_report(void);
int  net_send_test(void);
int  net_recv(void *buf, uint32_t max);
int  net_drain(int n);
int  net_rx_test(void);

void arp_init(void);
int  arp_resolve(uint32_t ip, uint8_t mac[6]);
void arp_cache_show(void);

int icmp_ping(uint32_t dst_ip, int count);
void ipv4_init(void);

/* Multiboot2 helpers */
void mb2_parse(uint64_t mb2_info);
const char *mb2_cmdline(void);
char mb2_boot_slot(void);

char aios_build_slot(void);
const char *aios_build_slot_name(void);

void damage_init(void);
int damage_post(int x, int y, int w, int h);
uint64_t damage_poll(void);
void damage_report(void);
