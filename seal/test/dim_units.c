#include <seal/units.h>
int main(void) {
    dim_t a = dim_new(1,2,3);
    dim_t b = dim_new(1,2,3);
    return dim_eq(a,b) ? 0 : 1;
}
