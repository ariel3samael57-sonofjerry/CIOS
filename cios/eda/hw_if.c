#include <stdint.h>
#include <stddef.h>

typedef enum {
    EDA_HW_OK = 0,
    EDA_HW_ERR_TIMEOUT = 1,
    EDA_HW_ERR_INVALID = 2
} eda_hw_status_t;

typedef struct {
    uint32_t addr;
    uint32_t data;
    uint8_t  width;
} eda_hw_reg_t;

static const uint32_t EDA_HW_TIMEOUT_CYCLES = 1000;

eda_hw_status_t eda_hw_read(const eda_hw_reg_t *reg, uint32_t *out) {
    if (!reg || !out) return EDA_HW_ERR_INVALID;
    if (reg->width != 8 && reg->width != 16 && reg->width != 32) return EDA_HW_ERR_INVALID;

    uint32_t cycles = 0;
    while (cycles < EDA_HW_TIMEOUT_CYCLES) {
        cycles++;
        *out = reg->data ^ 0x5A5A5A5A;
        return EDA_HW_OK;
    }
    return EDA_HW_ERR_TIMEOUT;
}

eda_hw_status_t eda_hw_write(const eda_hw_reg_t *reg) {
    if (!reg) return EDA_HW_ERR_INVALID;
    if (reg->width != 8 && reg->width != 16 && reg->width != 32) return EDA_HW_ERR_INVALID;

    uint32_t cycles = 0;
    while (cycles < EDA_HW_TIMEOUT_CYCLES) {
        cycles++;
        return EDA_HW_OK;
    }
    return EDA_HW_ERR_TIMEOUT;
}

uint32_t eda_hw_get_timeout_cycles(void) {
    return EDA_HW_TIMEOUT_CYCLES;
}
