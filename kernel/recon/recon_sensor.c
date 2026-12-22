#include <cios/recon_sensor.h>

int recon_sensor_sample(const recon_sensor_dev_t *dev,
                        int64_t raw_value,
                        uint64_t ts,
                        recon_sensor_sample_t *out_sample)
{
    if (!dev || !out_sample) {
        return -1;
    }
    if (!dev->active || dev->type == RECON_SENSOR_TYPE_NONE) {
        return -2;
    }

    out_sample->sensor_id = dev->sensor_id;
    out_sample->type = dev->type;
    out_sample->reading = raw_value;
    out_sample->timestamp_ns = ts;
    out_sample->reserved = 0;
    out_sample->flags = RECON_SENSOR_FLAG_VALID;

    if (dev->min_threshold != dev->max_threshold) {
        if (raw_value < dev->min_threshold || raw_value > dev->max_threshold) {
            out_sample->flags |= RECON_SENSOR_FLAG_ALERT;
        }
    }

    return 0;
}
