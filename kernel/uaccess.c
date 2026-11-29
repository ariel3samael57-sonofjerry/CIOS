/*
 * copy_from_user / copy_to_user with range check (CIOS dev queue job #109).
 *
 * Validates the user range against the user window before touching it, so
 * a wild user pointer can never make the kernel dereference kernel memory
 * (or an unmapped address) on a syscall's behalf. The check is
 * overflow-safe: it compares the length against the bytes remaining in
 * the window instead of adding address + length.
 *
 * Byte loops on purpose: this is a freestanding kernel, there is no libc
 * memcpy here (see the "avoid struct assign" note in kernel/fd.c).
 */
#include "include/uaccess.h"

int access_ok(const void *uaddr, size_t len) {
    uintptr_t a = (uintptr_t)uaddr;

    if (len == 0)
        return 1; /* nothing to copy, nothing dereferenced */
    if (a < UACCESS_BASE || a >= UACCESS_LIMIT)
        return 0;
    /* Bytes left in the window from a; len must fit without wrapping. */
    if ((uint64_t)len > UACCESS_LIMIT - a)
        return 0;
    return 1;
}

int copy_from_user(void *dst, const void *usrc, size_t len) {
    const uint8_t *s;
    uint8_t *d;
    size_t i;

    if (!dst)
        return -1;
    if (!access_ok(usrc, len))
        return -1;
    s = (const uint8_t *)usrc;
    d = (uint8_t *)dst;
    for (i = 0; i < len; i++)
        d[i] = s[i];
    return 0;
}

int copy_to_user(void *udst, const void *src, size_t len) {
    const uint8_t *s;
    uint8_t *d;
    size_t i;

    if (!src)
        return -1;
    if (!access_ok(udst, len))
        return -1;
    s = (const uint8_t *)src;
    d = (uint8_t *)udst;
    for (i = 0; i < len; i++)
        d[i] = s[i];
    return 0;
}
