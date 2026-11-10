#include "include/kernel.h"

struct __attribute__((packed)) idt_entry {
    uint16_t offset_low;
    uint16_t selector;
    uint8_t  ist;
    uint8_t  type_attr;
    uint16_t offset_mid;
    uint32_t offset_high;
    uint32_t zero;
};
struct __attribute__((packed)) idtr {
    uint16_t limit;
    uint64_t base;
};

static struct idt_entry idt[256];
static struct idtr idtr;

extern void irq0_stub(void);
extern void isr80_stub(void);
extern void isr_pf_stub(void);
extern void isr_gp_stub(void);
extern void isr_ud_stub(void);

static void set_gate(int n, void (*handler)(void), uint8_t attr) {
    uint64_t h = (uint64_t)handler;
    idt[n].offset_low  = (uint16_t)(h & 0xffff);
    idt[n].selector    = 0x08;
    idt[n].ist         = 0;
    idt[n].type_attr   = attr;
    idt[n].offset_mid  = (uint16_t)((h >> 16) & 0xffff);
    idt[n].offset_high = (uint32_t)((h >> 32) & 0xffffffff);
    idt[n].zero       = 0;
}

static inline void outb(uint16_t port, uint8_t value) {
    __asm__ volatile ("outb %0,%1" : : "a"(value), "Nd"(port));
}

static void pic_remap(void) {
    outb(0x20, 0x11); outb(0xA0, 0x11);
    outb(0x21, 0x20); outb(0xA1, 0x28);
    outb(0x21, 0x04); outb(0xA1, 0x02);
    outb(0x21, 0x01); outb(0xA1, 0x01);
    outb(0x21, 0xFE); outb(0xA1, 0xFF);
}

void idt_init(void) {
    for (int i = 0; i < 256; i++) {
        idt[i].offset_low = 0;
        idt[i].selector = 0;
        idt[i].ist = 0;
        idt[i].type_attr = 0;
        idt[i].offset_mid = 0;
        idt[i].offset_high = 0;
        idt[i].zero = 0;
    }
    pic_remap();
    set_gate(6,  isr_ud_stub, 0x8e);
    set_gate(13, isr_gp_stub, 0x8e);
    set_gate(14, isr_pf_stub, 0x8e);
    set_gate(32, irq0_stub,   0x8e);
    set_gate(0x80, isr80_stub, 0xee);
    idtr.limit = sizeof(idt) - 1;
    idtr.base  = (uint64_t)&idt[0];
    __asm__ volatile ("lidt %0" : : "m"(idtr));
    __asm__ volatile ("sti");
}
