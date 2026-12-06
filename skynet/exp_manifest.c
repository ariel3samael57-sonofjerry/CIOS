/* SPDX-License-Identifier: MIT */
/* CIOS Kernel - Skynet Experiment Manifest Versioning Tool */
/* freestanding C11, no libc */

#include <stddef.h>
#include <stdint.h>
#include <string.h>

#define EXP_MANIFEST_MAGIC 0x43494F534558504DULL /* "CIOSEXPM" */
#define EXP_MANIFEST_VERSION 1

struct exp_manifest_header {
    uint64_t magic;
    uint32_t version;
    uint32_t flags;
    uint64_t timestamp;
    uint32_t entry_count;
    uint32_t reserved;
};

struct exp_manifest_entry {
    uint64_t id;
    uint32_t kind;
    uint32_t name_len;
    uint32_t data_len;
    uint32_t checksum;
    uint32_t reserved;
    /* name follows (name_len bytes) */
    /* data follows (data_len bytes) */
};

enum exp_manifest_kind {
    EXP_KIND_CONFIG   = 1,
    EXP_KIND_DATASET  = 2,
    EXP_KIND_MODEL    = 3,
    EXP_KIND_RESULT   = 4,
    EXP_KIND_METRICS  = 5,
};

enum exp_manifest_flags {
    EXP_FLAG_COMPRESSED = 1u << 0,
    EXP_FLAG_ENCRYPTED  = 1u << 1,
    EXP_FLAG_SIGNED     = 1u << 2,
};

static uint32_t crc32c(const void *data, size_t len)
{
    const uint8_t *p = (const uint8_t *)data;
    uint32_t crc = 0xFFFFFFFFu;
    size_t i, j;

    for (i = 0; i < len; i++) {
        crc ^= p[i];
        for (j = 0; j < 8; j++)
            crc = (crc >> 1) ^ (0x82F63B78u & -(crc & 1));
    }
    return ~crc;
}

int exp_manifest_init(void *buf, size_t bufsz, uint32_t flags)
{
    struct exp_manifest_header *hdr = (struct exp_manifest_header *)buf;

    if (bufsz < sizeof(*hdr))
        return -1;

    hdr->magic = EXP_MANIFEST_MAGIC;
    hdr->version = EXP_MANIFEST_VERSION;
    hdr->flags = flags;
    hdr->timestamp = 0; /* filled by caller */
    hdr->entry_count = 0;
    hdr->reserved = 0;

    return 0;
}

int exp_manifest_add_entry(void *buf, size_t bufsz,
                           uint64_t id, uint32_t kind,
                           const char *name, const void *data, size_t data_len)
{
    struct exp_manifest_header *hdr = (struct exp_manifest_header *)buf;
    uint8_t *base = (uint8_t *)buf;
    size_t offset = sizeof(*hdr);
    uint32_t name_len = name ? (uint32_t)strlen(name) : 0;
    size_t entry_sz = sizeof(struct exp_manifest_entry) + name_len + data_len;
    struct exp_manifest_entry *entry;
    uint32_t checksum;

    if (hdr->magic != EXP_MANIFEST_MAGIC)
        return -1;
    if (offset + entry_sz > bufsz)
        return -1;

    /* skip existing entries */
    for (uint32_t i = 0; i < hdr->entry_count; i++) {
        struct exp_manifest_entry *e = (struct exp_manifest_entry *)(base + offset);
        offset += sizeof(*e) + e->name_len + e->data_len;
    }

    entry = (struct exp_manifest_entry *)(base + offset);
    entry->id = id;
    entry->kind = kind;
    entry->name_len = name_len;
    entry->data_len = (uint32_t)data_len;
    entry->reserved = 0;

    if (name_len)
        memcpy((uint8_t *)(entry + 1), name, name_len);

    if (data_len)
        memcpy((uint8_t *)(entry + 1) + name_len, data, data_len);

    checksum = crc32c((uint8_t *)(entry + 1), name_len + data_len);
    entry->checksum = checksum;

    hdr->entry_count++;
    return 0;
}

int exp_manifest_verify(const void *buf, size_t bufsz)
{
    const struct exp_manifest_header *hdr = (const struct exp_manifest_header *)buf;
    const uint8_t *base = (const uint8_t *)buf;
    size_t offset = sizeof(*hdr);

    if (bufsz < sizeof(*hdr))
        return -1;
    if (hdr->magic != EXP_MANIFEST_MAGIC)
        return -1;
    if (hdr->version != EXP_MANIFEST_VERSION)
        return -1;

    for (uint32_t i = 0; i < hdr->entry_count; i++) {
        const struct exp_manifest_entry *entry =
            (const struct exp_manifest_entry *)(base + offset);
        size_t entry_sz = sizeof(*entry) + entry->name_len + entry->data_len;

        if (offset + entry_sz > bufsz)
            return -1;

        uint32_t checksum = crc32c((const uint8_t *)(entry + 1),
                                    entry->name_len + entry->data_len);
        if (checksum != entry->checksum)
            return -1;

        offset += entry_sz;
    }

    return offset == bufsz ? 0 : -1;
}

const struct exp_manifest_entry *
exp_manifest_find(const void *buf, size_t bufsz, uint64_t id)
{
    const struct exp_manifest_header *hdr = (const struct exp_manifest_header *)buf;
    const uint8_t *base = (const uint8_t *)buf;
    size_t offset = sizeof(*hdr);

    if (hdr->magic != EXP_MANIFEST_MAGIC)
        return NULL;

    for (uint32_t i = 0; i < hdr->entry_count; i++) {
        const struct exp_manifest_entry *entry =
            (const struct exp_manifest_entry *)(base + offset);
        size_t entry_sz = sizeof(*entry) + entry->name_len + entry->data_len;

        if (offset + entry_sz > bufsz)
            return NULL;

        if (entry->id == id)
            return entry;

        offset += entry_sz;
    }

    return NULL;
}
