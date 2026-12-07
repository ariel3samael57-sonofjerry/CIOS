#ifndef __CIOS_AIOS_H__
#define __CIOS_AIOS_H__

#include <stdint.h>

struct aiios_header {
    uint32_t signature;
    uint32_t version;
};

int aiios_init(void);
void aiios_cleanup(void);

#endif /* __CIOS_AIOS_H__ */
