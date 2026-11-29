#pragma once
#include <stdint.h>
#include <stddef.h>

/*
 * User pointer validation (CIOS dev queue job #109).
 *
 * The user address window is 0x02000000..0x02400000 (4 MiB), matching
 * USER_BASE/USER_LIMIT in kernel/elf.c and the CLONE_USER_* window in
 * kernel/vmm.c. Kernel code must never dereference a user-supplied
 * pointer directly: validate with access_ok() first, then copy with
 * copy_from_user()/copy_to_user().
 *
 * Return convention (house style, like fd_read/fd_write): 0 on success,
 * -1 on fault (EFAULT). copy_*_user() copy nothing when the range is
 * invalid, so a failed copy leaves the destination untouched.
 */

/* User address window. */
#define UACCESS_BASE  0x02000000ULL
#define UACCESS_LIMIT 0x02400000ULL

/* 1 if [uaddr, uaddr+len) lies wholly inside the user window, else 0.
   A zero length copies nothing and is always OK (nothing is dereferenced). */
int access_ok(const void *uaddr, size_t len);

/* Copy len bytes from user address usrc to kernel address dst. */
int copy_from_user(void *dst, const void *usrc, size_t len);

/* Copy len bytes from kernel address src to user address udst. */
int copy_to_user(void *udst, const void *src, size_t len);
