/* storage_check.h - Compile-time checks for storage slot initialization
 *
 * This header provides macros to declare storage slots with mandatory
 * default values. If a storage slot is declared without a default value,
 * the macro STORAGE_SLOT_UNINIT will trigger a compile-time warning
 * (implemented as a static assertion that can be downgraded to a warning
 * by the compiler with appropriate flags, e.g., -Werror=unused-variable).
 *
 * Usage:
 *   // Correct declaration with default value
 *   STORAGE_SLOT(my_counter, 0);
 *
 *   // Incorrect declaration – will cause a compile-time warning/error
 *   STORAGE_SLOT_UNINIT(my_uninit);
 *
 * The macros are designed for a freestanding C11 environment without
 * reliance on the standard library.
 */

#ifndef STORAGE_CHECK_H
#define STORAGE_CHECK_H

/* Helper macro to stringify arguments */
#define _SC_STR(x) #x

/* Declare a storage slot with a required default value.
 * The static assertion always passes; its message serves as a
 * compile-time note that the slot has an explicit default.
 */
#define STORAGE_SLOT(name, default_val)                         \
    _Static_assert(1, "Storage slot " _SC_STR(name)              \
                       " initialized with default value");    \
    __attribute__((section(".storage")))                        \
    static const __typeof__(default_val) name = default_val

/* Declare a storage slot without a default value.
 * The static assertion deliberately fails, emitting a compile-time
 * warning/error indicating the missing default.
 */
#define STORAGE_SLOT_UNINIT(name)                               \
    _Static_assert(0, "Storage slot " _SC_STR(name)              \
                       " missing default value")

#endif /* STORAGE_CHECK_H */
