/* 16550-compatible UART on QEMU riscv64 virt @ 0x10000000 */
#include <stdint.h>

#define UART0_BASE 0x10000000UL
#define UART_THR   (*(volatile uint8_t *)(UART0_BASE + 0x00))
#define UART_LSR   (*(volatile uint8_t *)(UART0_BASE + 0x05))

void arch_putchar(char c) {
    while ((UART_LSR & 0x20) == 0)
        ;
    UART_THR = (uint8_t)c;
}

void arch_write(const char *s) {
    while (*s) {
        if (*s == '\n')
            arch_putchar('\r');
        arch_putchar(*s++);
    }
}
