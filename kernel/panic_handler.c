/*
 * Skynet Kernel Panic Handler
 *
 * This file contains the implementation of the kernel panic handler,
 * which captures the register state and memory map on kernel faults.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

void skynet_panic_handler(void) {
    // Capture register state
    uint64_t rax = __builtin_read_register("rax");
    uint64_t rbx = __builtin_read_register("rbx");
    uint64_t rcx = __builtin_read_register("rcx");
    uint64_t rdx = __builtin_read_register("rdx");
    uint64_t rsp = __builtin_read_register("rsp");
    uint64_t rbp = __builtin_read_register("rbp");
    uint64_t rsi = __builtin_read_register("rsi");
    uint64_t rdi = __builtin_read_register("rdi");
    uint64_t rflags = __builtin_read_register("rflags");

    // Print register state
    printf("Kernel Panic: Register State\n");
    printf("RAX: %lx\n", rax);
    printf("RBX: %lx\n", rbx);
    printf("RCX: %lx\n", rcx);
    printf("RDX: %lx\n", rdx);
    printf("RSP: %lx\n", rsp);
    printf("RBP: %lx\n", rbp);
    printf("RSI: %lx\n", rsi);
    printf("RDI: %lx\n", rdi);
    printf("RFLAGS: %lx\n", rflags);

    // TODO: Capture and print memory map
}

__attribute__((section(".init_array"))) void (*skynet_init_functions[])() = {skynet_panic_handler};
