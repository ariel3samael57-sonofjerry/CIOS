#include <stdint.h>
#include <string.h>

typedef struct {
    uint8_t *data;
    uint32_t size;
    uint32_t page_size;
    uint32_t page_count;
} DbFile;

typedef struct {
    uint32_t rowid;
    uint8_t status;
    uint32_t payload_len;
    uint8_t payload[256];
} QueueRow;

static int db_open(DbFile *db, const uint8_t *buf, uint32_t size) {
    if (size < 100) return -1;
    if (memcmp(buf, "SQLite format 3", 15) != 0) return -1;
    db->data = (uint8_t *)buf;
    db->size = size;
    db->page_size = (uint16_t)buf[16] << 8 | buf[17];
    if (db->page_size < 512 || db->page_size > 65536) return -1;
    db->page_count = size / db->page_size;
    return 0;
}

static int db_read_page(DbFile *db, uint32_t page_idx, uint8_t *out) {
    if (page_idx >= db->page_count) return -1;
    uint32_t offset = page_idx * db->page_size;
    if (offset + db->page_size > db->size) return -1;
    memcpy(out, db->data + offset, db->page_size);
    return 0;
}

static int db_find_table(DbFile *db, const char *name, uint32_t *root_page) {
    uint8_t page[4096];
    if (db_read_page(db, 1, page) != 0) return -1;
    
    uint8_t type = page[0];
    if (type != 0x0D) return -1;

    uint16_t cell_count = (page[3] << 8) | page[4];
    uint16_t cell_start = (page[5] << 8) | page[6];

    for (int i = 0; i < cell_count; i++) {
        uint16_t ptr = (page[cell_start + i*2] << 8) | page[cell_start + i*2 + 1];
        uint8_t *cell = page + ptr;
        
        uint8_t header_len = cell[0];
        uint32_t rowid = 0;
        uint8_t *p = cell + 1;
        
        while (*p < 128) {
            rowid = (rowid << 7) | (*p & 0x7F);
            p++;
        }
        rowid = (rowid << (7 - (*p & 7))) | (*p >> (8 - (*p & 7)));
        p++;

        uint32_t payload_len = 0;
        while (*p < 128) {
            payload_len = (payload_len << 7) | (*p & 0x7F);
            p++;
        }
        payload_len = (payload_len << (7 - (*p & 7))) | (*p >> (8 - (*p & 7)));
        p++;

        uint8_t *payload = p;
        uint32_t name_len = 0;
        uint8_t *np = payload;
        while (*np < 128) {
            name_len = (name_len << 7) | (*np & 0x7F);
            np++;
        }
        name_len = (name_len << (7 - (*np & 7))) | (*np >> (8 - (*np & 7)));
        np++;

        if (name_len == strlen(name) && memcmp(np, name, name_len) == 0) {
            *root_page = rowid;
            return 0;
        }
    }
    return -1;
}

static int db_claim_row(DbFile *db, uint32_t *out_rowid, QueueRow *out_row) {
    uint32_t root_page;
    if (db_find_table(db, "queue", &root_page) != 0) return -1;

    uint8_t page[4096];
    if (db_read_page(db, root_page, page) != 0) return -1;

    uint8_t type = page[0];
    if (type != 0x0D) return -1;

    uint16_t cell_count = (page[3] << 8) | page[4];
    uint16_t cell_start = (page[5] << 8) | page[6];

    for (int i = 0; i < cell_count; i++) {
        uint16_t ptr = (page[cell_start + i*2] << 8) | page[cell_start + i*2 + 1];
        uint8_t *cell = page + ptr;
        
        uint8_t header_len = cell[0];
        uint32_t rowid = 0;
        uint8_t *p = cell + 1;
        
        while (*p < 128) {
            rowid = (rowid << 7) | (*p & 0x7F);
            p++;
        }
        rowid = (rowid << (7 - (*p & 7))) | (*p >> (8 - (*p & 7)));
        p++;

        uint32_t payload_len = 0;
        while (*p < 128) {
            payload_len = (payload_len << 7) | (*p & 0x7F);
            p++;
        }
        payload_len = (payload_len << (7 - (*p & 7))) | (*p >> (8 - (*p & 7)));
        p++;

        uint8_t *payload = p;
        uint8_t status = payload[0];
        
        if (status == 0) {
            *out_rowid = rowid;
            out_row->rowid = rowid;
            out_row->status = 1;
            out_row->payload_len = 0;
            return 0;
        }
    }
    return -1;
}

int cios_queue_init(DbFile *db, const uint8_t *buf, uint32_t size) {
    return db_open(db, buf, size);
}

int cios_queue_claim(DbFile *db, uint32_t *rowid, QueueRow *row) {
    return db_claim_row(db, rowid, row);
}
