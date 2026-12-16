#include <stddef.h>
static int infer_vec_type(const void *v, size_t n) { return n ? 1 : 0; }
int main(void) {
    int v[4] = {0};
    if (infer_vec_type(v, 4) != 1) return 1;
    if (infer_vec_type(NULL, 0) != 0) return 1;
    return 0;
}
