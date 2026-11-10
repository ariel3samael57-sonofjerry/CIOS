/* PL011 UART on QEMU virt @ 0x09000000 */
#include <stdint.h>

#define UART0_BASE 0x09000000UL
#define UART_DR    (*(volatile uint32_t *)(UART0_BASE + 0x00))
#define UART_FR    (*(volatile uint32_t *)(UART0_BASE + 0x18))

void arch_putchar(char c) {
    while (UART_FR & (1u << 5))
        ; /* TX full */
    UART_DR = (uint32_t)c;
}

void arch_write(const char *s) {
    while (*s) {
        if (*s == '\n')
            arch_putchar('\r');
        arch_putchar(*s++);
    }
}
