#include <stdint.h>
static int mesh_own(uint32_t ip) {
    return (ip & 0xffffff00u) == 0x0a080000u;
}
int localgov_should_alert(uint32_t src, int is_ufw_drop) {
    if (is_ufw_drop && mesh_own(src)) return 0;
    return 1;
}
