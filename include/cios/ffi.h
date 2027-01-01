#ifndef CIOS_FFI_H
#define CIOS_FFI_H

#include <stddef.h>
#include <stdint.h>

#if defined(__x86_64__)
#  define CIOS_FFI_CDECL
#  define CIOS_FFI_STDCALL
#elif defined(__aarch64__)
#  define CIOS_FFI_CDECL
#  define CIOS_FFI_STDCALL
#elif defined(__riscv)
#  define CIOS_FFI_CDECL
#  define CIOS_FFI_STDCALL
#else
#  define CIOS_FFI_CDECL
#  define CIOS_FFI_STDCALL
#endif

typedef int8_t   cios_i8;
typedef int16_t  cios_i16;
typedef int32_t  cios_i32;
typedef int64_t  cios_i64;
typedef uint8_t  cios_u8;
typedef uint16_t cios_u16;
typedef uint32_t cios_u32;
typedef uint64_t cios_u64;
typedef float    cios_f32;
typedef double   cios_f64;
typedef void*    cios_ptr;
typedef const void* cios_cptr;
typedef size_t   cios_size;
typedef int      cios_bool;

typedef struct { cios_ptr data; cios_size len; } cios_slice;
typedef struct { cios_ptr data; cios_size len; cios_size cap; } cios_vec;

typedef cios_i32 (CIOS_FFI_CDECL *cios_fn_i32_v)(void);
typedef cios_i32 (CIOS_FFI_CDECL *cios_fn_i32_i32)(cios_i32);
typedef cios_i32 (CIOS_FFI_CDECL *cios_fn_i32_i32_i32)(cios_i32, cios_i32);
typedef void   (CIOS_FFI_CDECL *cios_fn_v_v)(void);
typedef void   (CIOS_FFI_CDECL *cios_fn_v_ptr)(cios_ptr);
typedef cios_ptr (CIOS_FFI_CDECL *cios_fn_ptr_v)(void);
typedef cios_ptr (CIOS_FFI_CDECL *cios_fn_ptr_size)(cios_size);

static inline cios_bool cios_ffi_null(cios_ptr p) { return p == 0; }
static inline cios_slice cios_ffi_slice(cios_ptr data, cios_size len) {
    cios_slice s = { data, len };
    return s;
}
static inline cios_vec cios_ffi_vec(cios_ptr data, cios_size len, cios_size cap) {
    cios_vec v = { data, len, cap };
    return v;
}

#endif
