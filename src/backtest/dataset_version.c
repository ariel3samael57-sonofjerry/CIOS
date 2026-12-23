#include <stdint.h>
#include <stddef.h>

#define DATASET_VERSION_MAGIC 0x44535631
#define MAX_SNAPSHOTS 256
#define HASH_LEN 32
#define MAX_PATH 256

typedef struct {
    uint32_t magic;
    uint32_t version;
    uint64_t timestamp;
    uint8_t hash[HASH_LEN];
    char path[MAX_PATH];
    uint32_t rows;
    uint32_t cols;
} dataset_snapshot_t;

typedef struct {
    dataset_snapshot_t snapshots[MAX_SNAPSHOTS];
    uint32_t count;
    uint8_t head_hash[HASH_LEN];
} dataset_version_t;

static dataset_version_t g_dataset_version = {0};

static void sha256(const uint8_t *data, size_t len, uint8_t *out) {
    uint32_t h[8] = {
        0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
        0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19
    };
    uint32_t k[64] = {
        0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
        0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
        0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
        0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
        0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
        0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
        0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
        0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
    };

    uint8_t block[64];
    size_t i, j;
    uint64_t bit_len = len * 8;

    for (i = 0; i < len; i += 64) {
        size_t chunk = len - i < 64 ? len - i : 64;
        for (j = 0; j < chunk; j++) block[j] = data[i + j];
        if (chunk < 64) {
            block[chunk] = 0x80;
            for (j = chunk + 1; j < 64; j++) block[j] = 0;
            if (chunk > 55) {
                for (j = 0; j < 16; j++) {
                    uint32_t w = (block[j*4]<<24)|(block[j*4+1]<<16)|(block[j*4+2]<<8)|block[j*4+3];
                    uint32_t a=h[0],b=h[1],c=h[2],d=h[3],e=h[4],f=h[5],g=h[6],hh=h[7];
                    uint32_t t1 = hh + ((e>>6|e<<26)^(e>>11|e<<21)^(e>>25|e<<7)) + ((e&f)^(~e&g)) + k[j] + w;
                    uint32_t t2 = ((a>>2|a<<30)^(a>>13|a<<19)^(a>>22|a<<10)) + ((a&b)^(a&c)^(b&c));
                    hh = g; g = f; f = e; e = d + t1; d = c; c = b; b = a; a = t1 + t2;
                    h[0]+=a; h[1]+=b; h[2]+=c; h[3]+=d; h[4]+=e; h[5]+=f; h[6]+=g; h[7]+=hh;
                }
                for (j = 0; j < 64; j++) block[j] = 0;
            }
            block[63] = bit_len & 0xff;
            block[62] = (bit_len>>8)&0xff;
            block[61] = (bit_len>>16)&0xff;
            block[60] = (bit_len>>24)&0xff;
            block[59] = (bit_len>>32)&0xff;
            block[58] = (bit_len>>40)&0xff;
            block[57] = (bit_len>>48)&0xff;
            block[56] = (bit_len>>56)&0xff;
        }
        for (j = 0; j < 16; j++) {
            uint32_t w = (block[j*4]<<24)|(block[j*4+1]<<16)|(block[j*4+2]<<8)|block[j*4+3];
            uint32_t a=h[0],b=h[1],c=h[2],d=h[3],e=h[4],f=h[5],g=h[6],hh=h[7];
            uint32_t t1 = hh + ((e>>6|e<<26)^(e>>11|e<<21)^(e>>25|e<<7)) + ((e&f)^(~e&g)) + k[j] + w;
            uint32_t t2 = ((a>>2|a<<30)^(a>>13|a<<19)^(a>>22|a<<10)) + ((a&b)^(a&c)^(b&c));
            hh = g; g = f; f = e; e = d + t1; d = c; c = b; b = a; a = t1 + t2;
            h[0]+=a; h[1]+=b; h[2]+=c; h[3]+=d; h[4]+=e; h[5]+=f; h[6]+=g; h[7]+=hh;
        }
    }
    for (i = 0; i < 8; i++) {
        out[i*4] = h[i]>>24;
        out[i*4+1] = h[i]>>16;
        out[i*4+2] = h[i]>>8;
        out[i*4+3] = h[i];
    }
}

int dataset_version_init(void) {
    g_dataset_version.count = 0;
    for (int i = 0; i < HASH_LEN; i++) g_dataset_version.head_hash[i] = 0;
    return 0;
}

int dataset_version_add_snapshot(const char *path, const uint8_t *csv_data, size_t csv_len,
                                  uint64_t timestamp, uint32_t rows, uint32_t cols) {
    if (g_dataset_version.count >= MAX_SNAPSHOTS) return -1;
    if (!path || !csv_data || csv_len == 0) return -1;

    dataset_snapshot_t *snap = &g_dataset_version.snapshots[g_dataset_version.count];
    snap->magic = DATASET_VERSION_MAGIC;
    snap->version = g_dataset_version.count + 1;
    snap->timestamp = timestamp;
    snap->rows = rows;
    snap->cols = cols;

    size_t path_len = 0;
    while (path[path_len] && path_len < MAX_PATH - 1) path_len++;
    for (size_t i = 0; i < path_len; i++) snap->path[i] = path[i];
    snap->path[path_len] = 0;

    sha256(csv_data, csv_len, snap->hash);

    uint8_t combined[HASH_LEN * 2];
    for (int i = 0; i < HASH_LEN; i++) combined[i] = g_dataset_version.head_hash[i];
    for (int i = 0; i < HASH_LEN; i++) combined[HASH_LEN + i] = snap->hash[i];
    sha256(combined, HASH_LEN * 2, g_dataset_version.head_hash);

    g_dataset_version.count++;
    return 0;
}

const dataset_snapshot_t *dataset_version_get_snapshot(uint32_t version) {
    if (version == 0 || version > g_dataset_version.count) return 0;
    return &g_dataset_version.snapshots[version - 1];
}

uint32_t dataset_version_get_count(void) {
    return g_dataset_version.count;
}

const uint8_t *dataset_version_get_head_hash(void) {
    return g_dataset_version.head_hash;
}

int dataset_version_verify_chain(void) {
    uint8_t computed[HASH_LEN] = {0};
    for (uint32_t i = 0; i < g_dataset_version.count; i++) {
        uint8_t combined[HASH_LEN * 2];
        for (int j = 0; j < HASH_LEN; j++) combined[j] = computed[j];
        for (int j = 0; j < HASH_LEN; j++) combined[HASH_LEN + j] = g_dataset_version.snapshots[i].hash[j];
        sha256(combined, HASH_LEN * 2, computed);
    }
    for (int i = 0; i < HASH_LEN; i++) {
        if (computed[i] != g_dataset_version.head_hash[i]) return -1;
    }
    return 0;
}
