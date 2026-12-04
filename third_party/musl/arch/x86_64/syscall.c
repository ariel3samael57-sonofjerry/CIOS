/* SPDX-License-Identifier: MIT
 *
 * Minimal musl syscall glue for CIOS x86_64 numbering.
 * Provides the basic __syscallN helpers used by musl's libc
 * implementation.  The CIOS syscall numbers are expected to match
 * the Linux x86_64 ABI; if they differ, adjust the mapping here.
 */

/* The following helpers are deliberately simple and avoid any
 * dependencies on the C runtime or libc.  They are compiled with
 * -ffreestanding and -fno-builtin. */

static inline long __syscall0(long n)
{
    long ret;
    __asm__ volatile (
        "syscall"
        : "=a" (ret)
        : "a" (n)
        : "rcx", "r11", "memory"
    );
    return ret;
}

static inline long __syscall1(long n, long a1)
{
    long ret;
    __asm__ volatile (
        "syscall"
        : "=a" (ret)
        : "a" (n), "D" (a1)
        : "rcx", "r11", "memory"
    );
    return ret;
}

static inline long __syscall2(long n, long a1, long a2)
{
    long ret;
    __asm__ volatile (
        "syscall"
        : "=a" (ret)
        : "a" (n), "D" (a1), "S" (a2)
        : "rcx", "r11", "memory"
    );
    return ret;
}

static inline long __syscall3(long n, long a1, long a2, long a3)
{
    long ret;
    __asm__ volatile (
        "syscall"
        : "=a" (ret)
        : "a" (n), "D" (a1), "S" (a2), "d" (a3)
        : "rcx", "r11", "memory"
    );
    return ret;
}

/* Additional __syscallN helpers (up to 6 arguments) can be added as
 * needed by musl.  They follow the same register convention:
 *   rdi, rsi, rdx, r10, r8, r9 for arguments 1‑6. */
/* End of CIOS musl syscall glue */
