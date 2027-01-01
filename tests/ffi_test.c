#include <cios/ffi.h>
#include <assert.h>

static cios_i32 test_add(cios_i32 a, cios_i32 b) { return a + b; }
static cios_i32 test_const(void) { return 42; }
static void test_void_ptr(cios_ptr p) { *(cios_i32*)p = 123; }

int main(void) {
    cios_fn_i32_i32_i32 fn_add = test_add;
    cios_fn_i32_v fn_const = test_const;
    cios_fn_v_ptr fn_void = test_void_ptr;

    assert(fn_add(2, 3) == 5);
    assert(fn_const() == 42);

    cios_i32 val = 0;
    fn_void(&val);
    assert(val == 123);

    cios_slice s = cios_ffi_slice(&val, sizeof(val));
    assert(s.data == &val);
    assert(s.len == sizeof(val));

    cios_vec v = cios_ffi_vec(&val, 1, 4);
    assert(v.data == &val);
    assert(v.len == 1);
    assert(v.cap == 4);

    assert(cios_ffi_null(0));
    assert(!cios_ffi_null(&val));

    cios_i32 arr[4] = {1,2,3,4};
    cios_i32 buf[4];
    cios_ffi_memcpy(buf, arr, sizeof(arr));
    assert(cios_ffi_memcmp(buf, arr, sizeof(arr)) == 0);

    cios_ffi_memset(buf, 0, sizeof(buf));
    for (int i = 0; i < 4; i++) assert(buf[i] == 0);

    const char* str = "hello";
    assert(cios_ffi_strlen(str) == 5);
    assert(cios_ffi_strlen("") == 0);

    return 0;
}
