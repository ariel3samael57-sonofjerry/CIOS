#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t magic;
    uint32_t version;
    uint32_t device_id;
    uint32_t vendor_id;
    uint64_t features;
    uint32_t queue_num;
    uint32_t queue_align;
    uint32_t queue_pfn;
    uint32_t queue_size;
    uint32_t queue_enable;
    uint32_t queue_notify;
    uint32_t queue_desc;
    uint32_t queue_avail;
    uint32_t queue_used;
} virtio_net_device_t;

static virtio_net_device_t net_dev;

int virtio_net_init(uint64_t base_addr) {
    net_dev.magic = 0x74726976;
    net_dev.version = 1;
    net_dev.device_id = 1;
    net_dev.vendor_id = 0x1af4;
    net_dev.features = 0x0000000000000001ULL;
    net_dev.queue_num = 1;
    net_dev.queue_align = 4096;
    net_dev.queue_size = 256;
    net_dev.queue_enable = 1;
    net_dev.queue_notify = base_addr + 0x10;
    net_dev.queue_desc = base_addr + 0x20;
    net_dev.queue_avail = base_addr + 0x30;
    net_dev.queue_used = base_addr + 0x40;
    return 0;
}

int virtio_net_send(const uint8_t *data, size_t len) {
    if (!net_dev.queue_enable) return -1;
    if (len > 1500) return -1;
    volatile uint32_t *notify = (volatile uint32_t *)net_dev.queue_notify;
    *notify = 0;
    return 0;
}

int virtio_net_recv(uint8_t *buf, size_t len) {
    if (!net_dev.queue_enable) return -1;
    return 0;
}
