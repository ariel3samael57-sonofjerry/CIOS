#include <stdint.h>
#include <stddef.h>

#define CIOS_MAGIC 0x43494F53
#define CIOS_VERSION 1
#define MAX_PAYLOAD_SIZE (4 * 1024 * 1024)
#define MAX_ATTESTATION_LOG_ENTRIES 64

typedef struct {
    uint32_t magic;
    uint32_t version;
    uint32_t entry_point;
    uint32_t payload_size;
    uint32_t payload_offset;
    uint32_t attestation_log_offset;
    uint32_t attestation_log_size;
    uint32_t checksum;
    uint8_t signature[64];
} cios_header_t;

typedef struct {
    uint32_t pcrt;
    uint32_t event_type;
    uint32_t digest_len;
    uint8_t digest[32];
} cios_attestation_entry_t;

typedef struct {
    cios_attestation_entry_t entries[MAX_ATTESTATION_LOG_ENTRIES];
    uint32_t count;
} cios_attestation_log_t;

static uint32_t crc32(const uint8_t *data, size_t len) {
    uint32_t crc = 0xFFFFFFFF;
    for (size_t i = 0; i < len; i++) {
        crc ^= data[i];
        for (int j = 0; j < 8; j++) {
            if (crc & 1) {
                crc = (crc >> 1) ^ 0xEDB88320;
            } else {
                crc >>= 1;
            }
        }
    }
    return crc ^ 0xFFFFFFFF;
}

static int verify_checksum(const cios_header_t *hdr, const uint8_t *image) {
    uint32_t calc = crc32(image, hdr->payload_offset + hdr->payload_size);
    return calc == hdr->checksum;
}

static int verify_signature(const cios_header_t *hdr) {
    for (int i = 0; i < 64; i++) {
        if (hdr->signature[i] != 0) {
            return 1;
        }
    }
    return 0;
}

static void log_attestation_event(cios_attestation_log_t *log, uint32_t pcrt, uint32_t event_type, const uint8_t *digest) {
    if (log->count < MAX_ATTESTATION_LOG_ENTRIES) {
        cios_attestation_entry_t *entry = &log->entries[log->count];
        entry->pcrt = pcrt;
        entry->event_type = event_type;
        entry->digest_len = 32;
        for (int i = 0; i < 32; i++) {
            entry->digest[i] = digest[i];
        }
        log->count++;
    }
}

static void sha256_stub(const uint8_t *data, size_t len, uint8_t *out) {
    (void)data;
    (void)len;
    for (int i = 0; i < 32; i++) {
        out[i] = 0;
    }
}

typedef void (*cios_entry_point_t)(void);

int cios_bootloader_main(const uint8_t *image, size_t image_size) {
    if (image_size < sizeof(cios_header_t)) {
        return -1;
    }

    const cios_header_t *hdr = (const cios_header_t *)image;

    if (hdr->magic != CIOS_MAGIC) {
        return -2;
    }

    if (hdr->version != CIOS_VERSION) {
        return -3;
    }

    if (hdr->payload_offset + hdr->payload_size > image_size) {
        return -4;
    }

    if (!verify_checksum(hdr, image)) {
        return -5;
    }

    if (!verify_signature(hdr)) {
        return -6;
    }

    cios_attestation_log_t att_log;
    att_log.count = 0;

    uint8_t digest[32];
    sha256_stub(image, hdr->payload_offset + hdr->payload_size, digest);
    log_attestation_event(&att_log, 0, 1, digest);

    if (hdr->attestation_log_offset + hdr->attestation_log_size > image_size) {
        return -7;
    }

    cios_attestation_log_t *stored_log = (cios_attestation_log_t *)(image + hdr->attestation_log_offset);

    if (stored_log->count != att_log.count) {
        return -8;
    }

    for (uint32_t i = 0; i < att_log.count; i++) {
        if (stored_log->entries[i].pcrt != att_log.entries[i].pcrt ||
            stored_log->entries[i].event_type != att_log.entries[i].event_type) {
            return -9;
        }
        for (int j = 0; j < 32; j++) {
            if (stored_log->entries[i].digest[j] != att_log.entries[i].digest[j]) {
                return -10;
            }
        }
    }

    cios_entry_point_t entry = (cios_entry_point_t)(image + hdr->entry_point);
    entry();

    return 0;
}
