#include "include/proc.h"
#include "include/kernel.h"

#define USER_CODE_VIRT  0x02000000ULL
#define USER_STACK_VIRT 0x02100000ULL
#define USER_STACK_SIZE 8192ULL

extern void enter_user_mode(uint64_t entry, uint64_t user_stack);
extern uint64_t pml4_boot[512];
extern uint64_t pdpt_boot[512];
extern uint64_t pd_boot[512];

static void build_user_image(uint8_t *page) {
    for (int i = 0; i < 4096; i++) page[i] = 0x90;
    const char *msg1 = "Hello from user mode!\n";
    const char *msg2 = "user done\n";
    for (int i = 0; msg1[i]; i++) page[0x80 + i] = (uint8_t)msg1[i];
    for (int i = 0; msg2[i]; i++) page[0xA0 + i] = (uint8_t)msg2[i];

    uint8_t *c = page;
    int n = 0;
    c[n++] = 0x48; c[n++] = 0xBF;
    uint64_t a1 = USER_CODE_VIRT + 0x80;
    for (int i = 0; i < 8; i++) c[n++] = (a1 >> (i*8)) & 0xFF;
    c[n++] = 0x48; c[n++] = 0xC7; c[n++] = 0xC6;
    c[n++] = 22; c[n++] = 0; c[n++] = 0; c[n++] = 0;
    c[n++] = 0x48; c[n++] = 0xC7; c[n++] = 0xC0;
    c[n++] = 1; c[n++] = 0; c[n++] = 0; c[n++] = 0;
    c[n++] = 0xCD; c[n++] = 0x80;
    c[n++] = 0x48; c[n++] = 0xC7; c[n++] = 0xC0;
    c[n++] = 3; c[n++] = 0; c[n++] = 0; c[n++] = 0;
    c[n++] = 0xCD; c[n++] = 0x80;
    c[n++] = 0x48; c[n++] = 0xBF;
    uint64_t a2 = USER_CODE_VIRT + 0xA0;
    for (int i = 0; i < 8; i++) c[n++] = (a2 >> (i*8)) & 0xFF;
    c[n++] = 0x48; c[n++] = 0xC7; c[n++] = 0xC6;
    c[n++] = 10; c[n++] = 0; c[n++] = 0; c[n++] = 0;
    c[n++] = 0x48; c[n++] = 0xC7; c[n++] = 0xC0;
    c[n++] = 1; c[n++] = 0; c[n++] = 0; c[n++] = 0;
    c[n++] = 0xCD; c[n++] = 0x80;
    c[n++] = 0x48; c[n++] = 0x31; c[n++] = 0xFF;
    c[n++] = 0x48; c[n++] = 0xC7; c[n++] = 0xC0;
    c[n++] = 0; c[n++] = 0; c[n++] = 0; c[n++] = 0;
    c[n++] = 0xCD; c[n++] = 0x80;
}

void user_init(void) {
    /* USER bit required at EVERY level of the page walk */
    pml4_boot[0] |= (1ULL << 2);
    pdpt_boot[0] |= (1ULL << 2);
    unsigned idx = (unsigned)(USER_CODE_VIRT >> 21) & 0x1FF;
    pd_boot[idx] |= (1ULL << 2);
    __asm__ volatile ("mov %%cr3, %%rax; mov %%rax, %%cr3" ::: "rax", "memory");

    build_user_image((uint8_t *)USER_CODE_VIRT);
    uint8_t *sp = (uint8_t *)USER_STACK_VIRT;
    for (int i = 0; i < (int)USER_STACK_SIZE; i++) sp[i] = 0;

    console_write("User: code@");
    console_write_hex(USER_CODE_VIRT);
    console_write(" U=");
    console_write_hex(pd_boot[idx]);
    console_write("\n");
}

void user_enter(void) {
    console_write("User: entering ring 3...\n");
    proc_mark_user_enter();
    enter_user_mode(USER_CODE_VIRT, USER_STACK_VIRT + USER_STACK_SIZE);
    proc_mark_user_leave();
}
