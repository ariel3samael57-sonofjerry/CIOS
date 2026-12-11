#include <stdbool.h>
bool boot_config_valid(const char *cfg) {
    if (!cfg) return false;
    return cfg[0] == 'v' && cfg[1] == '1';
}
