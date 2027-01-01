#ifndef MD_INDEX_H
#define MD_INDEX_H

#include <stddef.h>
#include <stdint.h>
#include <time.h>

#define MD_INDEX_MAX_PATH 4096
#define MD_INDEX_MAX_TERM 256
#define MD_INDEX_MAX_RESULTS 1024
#define MD_INDEX_STALE_WINDOW_DAYS 30

typedef struct {
    char path[MD_INDEX_MAX_PATH];
    uint64_t doc_id;
    time_t indexed_at;
    time_t file_mtime;
    size_t line_count;
    int stale;
} md_index_doc_t;

typedef struct {
    char term[MD_INDEX_MAX_TERM];
    uint64_t *doc_ids;
    size_t *positions;
    size_t count;
    size_t capacity;
} md_index_posting_t;

typedef struct {
    md_index_doc_t *docs;
    size_t doc_count;
    size_t doc_capacity;
    md_index_posting_t *postings;
    size_t posting_count;
    size_t posting_capacity;
    uint64_t next_doc_id;
} md_index_t;

typedef struct {
    char path[MD_INDEX_MAX_PATH];
    size_t line;
    char snippet[256];
    float score;
} md_index_result_t;

int md_index_init(md_index_t *idx);
void md_index_free(md_index_t *idx);

int md_index_build(md_index_t *idx, const char *root_path);
int md_index_incremental(md_index_t *idx, const char *root_path);
int md_index_save(const md_index_t *idx, const char *index_path);
int md_index_load(md_index_t *idx, const char *index_path);

int md_index_query(const md_index_t *idx, const char *query,
                   md_index_result_t *results, size_t max_results,
                   size_t *out_count);

int md_index_check_stale(md_index_t *idx, const char *root_path);
int md_index_rebuild_stale(md_index_t *idx, const char *root_path);

#endif
