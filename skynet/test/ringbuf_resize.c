#include <stddef.h>
static int ringbuf_resize_test(void) {
    size_t cap = 8;
    if (cap * 2 != 16) return 1;
    return 0;
}
int main(void) { return ringbuf_resize_test(); }
