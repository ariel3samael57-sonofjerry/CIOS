#include <assert.h>
int boot_config_parse(const char *s);
int main(void) {
    assert(boot_config_parse("mem=128M") == 0);
    return 0;
}
