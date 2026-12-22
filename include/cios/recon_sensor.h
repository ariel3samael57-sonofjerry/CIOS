#ifndef CIOS_RECON_SENSOR_H
#define CIOS_RECON_SENSOR_H

#include <stddef.h>
#include <stdint.h>

#define RECON_SENSOR_TYPE_NONE    0x00
#define RECON_SENSOR_TYPE_THERMAL 0x01
#define RECON_SENSOR_TYPE_POWER   0x02
#define RECON_SENSOR_TYPE_CLOCK   0x03

#define RECON_SENSOR_FLAG_VALID   0x01
#define RECON_SENSOR_FLAG_ALERT   0x02

typedef struct {
    uint32_t sensor_id;
    uint8_t  type;
    uint8_t  flags;
    uint16_t reserved;
    int64_t  reading;
    uint64_t timestamp_ns;
} recon_sensor_sample_t;

typedef struct {
    uint32_t sensor_id;
    uint8_t  type;
    uint8_t  active;
    int64_t  min_threshold;
    int64_t  max_threshold;
} recon_sensor_dev_t;

int recon_sensor_sample(const recon_sensor_dev_t *dev,
                        int64_t raw_value,
                        uint64_t ts,
                        recon_sensor_sample_t *out_sample);

#endif /* CIOS_RECON_SENSOR_H */
