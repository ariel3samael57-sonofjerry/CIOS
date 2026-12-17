#include <assert.h>
int boot_parse_memmap(void);
int main(void) {
    assert(boot_parse_memmap() == 0);
    return 0;
}
