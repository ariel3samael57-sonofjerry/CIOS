#include "md_index.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <dirent.h>
#include <sys/stat.h>
#include <errno.h>
#include <time.h>

static int is_markdown(const char *path) {
    const char *ext = strrchr(path, '.');
    return ext && (strcmp(ext, ".md") == 0 || strcmp(ext, ".markdown") == 0);
}

static void normalize_term(char *term) {
    for (char *p = term; *p; p++) {
        *p = tolower((unsigned char)*p);
    }
}

static int add_doc(md_index_t *idx, const char *path, time_t mtime) {
    if (idx->doc_count >= idx->doc_capacity) {
        size_t new_cap = idx->doc_capacity ? idx->doc_capacity * 2 : 64;
        md_index_doc_t *new_docs = realloc(idx->docs, new_cap * sizeof(md_index_doc_t));
        if (!new_docs) return -1;
        idx->docs = new_docs;
        idx->doc_capacity = new_cap;
    }
    md_index_doc_t *doc = &idx->docs[idx->doc_count++];
    strncpy(doc->path, path, MD_INDEX_MAX_PATH - 1);
    doc->path[MD_INDEX_MAX_PATH - 1] = '\0';
    doc->doc_id = idx->next_doc_id++;
    doc->indexed_at = time(NULL);
    doc->file_mtime = mtime;
    doc->line_count = 0;
    doc->stale = 0;
    return 0;
}

static md_index_posting_t *find_or_create_posting(md_index_t *idx, const char *term) {
    for (size_t i = 0; i < idx->posting_count; i++) {
        if (strcmp(idx->postings[i].term, term) == 0) {
            return &idx->postings[i];
        }
    }
    if (idx->posting_count >= idx->posting_capacity) {
        size_t new_cap = idx->posting_capacity ? idx->posting_capacity * 2 : 256;
        md_index_posting_t *new_posts = realloc(idx->postings, new_cap * sizeof(md_index_posting_t));
        if (!new_posts) return NULL;
        idx->postings = new_posts;
        idx->posting_capacity = new_cap;
    }
    md_index_posting_t *post = &idx->postings[idx->posting_count++];
    strncpy(post->term, term, MD_INDEX_MAX_TERM - 1);
    post->term[MD_INDEX_MAX_TERM - 1] = '\0';
    post->doc_ids = NULL;
    post->positions = NULL;
    post->count = 0;
    post->capacity = 0;
    return post;
}

static int add_position(md_index_posting_t *post, uint64_t doc_id, size_t position) {
    if (post->count >= post->capacity) {
        size_t new_cap = post->capacity ? post->capacity * 2 : 16;
        uint64_t *new_ids = realloc(post->doc_ids, new_cap * sizeof(uint64_t));
        size_t *new_pos = realloc(post->positions, new_cap * sizeof(size_t));
        if (!new_ids || !new_pos) {
            free(new_ids);
            free(new_pos);
            return -1;
        }
        post->doc_ids = new_ids;
        post->positions = new_pos;
        post->capacity = new_cap;
    }
    post->doc_ids[post->count] = doc_id;
    post->positions[post->count] = position;
    post->count++;
    return 0;
}

static void index_file(md_index_t *idx, const char *path, uint64_t doc_id) {
    FILE *f = fopen(path, "r");
    if (!f) return;

    char line[4096];
    size_t line_num = 0;
    while (fgets(line, sizeof(line), f)) {
        line_num++;
        char *token = strtok(line, " \t\n\r.,;:!?()[]{}\"'`<>/\\|@#$%^&*+-=");
        size_t pos = 0;
        while (token) {
            if (strlen(token) >= 2 && strlen(token) < MD_INDEX_MAX_TERM) {
                char term[MD_INDEX_MAX_TERM];
                strncpy(term, token, MD_INDEX_MAX_TERM - 1);
                term[MD_INDEX_MAX_TERM - 1] = '\0';
                normalize_term(term);
                md_index_posting_t *post = find_or_create_posting(idx, term);
                if (post) add_position(post, doc_id, (line_num << 16) | pos);
            }
            pos++;
            token = strtok(NULL, " \t\n\r.,;:!?()[]{}\"'`<>/\\|@#$%^&*+-=");
        }
    }
    fclose(f);

    for (size_t i = 0; i < idx->doc_count; i++) {
        if (idx->docs[i].doc_id == doc_id) {
            idx->docs[i].line_count = line_num;
            break;
        }
    }
}

static void walk_dir(md_index_t *idx, const char *root) {
    DIR *d = opendir(root);
    if (!d) return;

    struct dirent *ent;
    char path[MD_INDEX_MAX_PATH];
    while ((ent = readdir(d))) {
        if (strcmp(ent->d_name, ".") == 0 || strcmp(ent->d_name, "..") == 0) continue;
        snprintf(path, sizeof(path), "%s/%s", root, ent->d_name);

        struct stat st;
        if (stat(path, &st) != 0) continue;

        if (S_ISDIR(st.st_mode)) {
            walk_dir(idx, path);
        } else if (S_ISREG(st.st_mode) && is_markdown(path)) {
            int exists = 0;
            for (size_t i = 0; i < idx->doc_count; i++) {
                if (strcmp(idx->docs[i].path, path) == 0) {
                    exists = 1;
                    if (st.st_mtime > idx->docs[i].file_mtime) {
                        idx->docs[i].stale = 1;
                    }
                    break;
                }
            }
            if (!exists) {
                if (add_doc(idx, path, st.st_mtime) == 0) {
                    index_file(idx, path, idx->docs[idx->doc_count - 1].doc_id);
                }
            }
        }
    }
    closedir(d);
}

int md_index_init(md_index_t *idx) {
    memset(idx, 0, sizeof(*idx));
    return 0;
}

void md_index_free(md_index_t *idx) {
    for (size_t i = 0; i < idx->posting_count; i++) {
        free(idx->postings[i].doc_ids);
        free(idx->postings[i].positions);
    }
    free(idx->postings);
    free(idx->docs);
    memset(idx, 0, sizeof(*idx));
}

int md_index_build(md_index_t *idx, const char *root_path) {
    md_index_free(idx);
    md_index_init(idx);
    walk_dir(idx, root_path);
    return 0;
}

int md_index_incremental(md_index_t *idx, const char *root_path) {
    walk_dir(idx, root_path);
    return 0;
}

int md_index_save(const md_index_t *idx, const char *index_path) {
    FILE *f = fopen(index_path, "wb");
    if (!f) return -1;

    fwrite(&idx->next_doc_id, sizeof(uint64_t), 1, f);
    fwrite(&idx->doc_count, sizeof(size_t), 1, f);
    for (size_t i = 0; i < idx->doc_count; i++) {
        fwrite(idx->docs[i].path, MD_INDEX_MAX_PATH, 1, f);
        fwrite(&idx->docs[i].doc_id, sizeof(uint64_t), 1, f);
        fwrite(&idx->docs[i].indexed_at, sizeof(time_t), 1, f);
        fwrite(&idx->docs[i].file_mtime, sizeof(time_t), 1, f);
        fwrite(&idx->docs[i].line_count, sizeof(size_t), 1, f);
        fwrite(&idx->docs[i].stale, sizeof(int), 1, f);
    }

    fwrite(&idx->posting_count, sizeof(size_t), 1, f);
    for (size_t i = 0; i < idx->posting_count; i++) {
        fwrite(idx->postings[i].term, MD_INDEX_MAX_TERM, 1, f);
        fwrite(&idx->postings[i].count, sizeof(size_t), 1, f);
        fwrite(idx->postings[i].doc_ids, sizeof(uint64_t), idx->postings[i].count, f);
        fwrite(idx->postings[i].positions, sizeof(size_t), idx->postings[i].count, f);
    }

    fclose(f);
    return 0;
}

int md_index_load(md_index_t *idx, const char *index_path) {
    md_index_free(idx);
    md_index_init(idx);

    FILE *f = fopen(index_path, "rb");
    if (!f) return -1;

    fread(&idx->next_doc_id, sizeof(uint64_t), 1, f);
    fread(&idx->doc_count, sizeof(size_t), 1, f);
    idx->docs = calloc(idx->doc_count, sizeof(md_index_doc_t));
    idx->doc_capacity = idx->doc_count;
    for (size_t i = 0; i < idx->doc_count; i++) {
        fread(idx->docs[i].path, MD_INDEX_MAX_PATH, 1, f);
        fread(&idx->docs[i].doc_id, sizeof(uint64_t), 1, f);
        fread(&idx->docs[i].indexed_at, sizeof(time_t), 1, f);
        fread(&idx->docs[i].file_mtime, sizeof(time_t), 1, f);
        fread(&idx->docs[i].line_count, sizeof(size_t), 1, f);
        fread(&idx->docs[i].stale, sizeof(int), 1, f);
    }

    fread(&idx->posting_count, sizeof(size_t), 1, f);
    idx->postings = calloc(idx->posting_count, sizeof(md_index_posting_t));
    idx->posting_capacity = idx->posting_count;
    for (size_t i = 0; i < idx->posting_count; i++) {
        fread(idx->postings[i].term, MD_INDEX_MAX_TERM, 1, f);
        fread(&idx->postings[i].count, sizeof(size_t), 1, f);
        idx->postings[i].doc_ids = malloc(idx->postings[i].count * sizeof(uint64_t));
        idx->postings[i].positions = malloc(idx->postings[i].count * sizeof(size_t));
        idx->postings[i].capacity = idx->postings[i].count;
        fread(idx->postings[i].doc_ids, sizeof(uint64_t), idx->postings[i].count, f);
        fread(idx->postings[i].positions, sizeof(size_t), idx->postings[i].count, f);
    }

    fclose(f);
    return 0;
}

static float score_term(const md_index_posting_t *post, uint64_t doc_id, size_t doc_line_count) {
    float tf = 0;
    for (size_t i = 0; i < post->count; i++) {
        if (post->doc_ids[i] == doc_id) tf++;
    }
    if (tf == 0) return 0;
    float idf = logf((float)doc_line_count / (tf + 1)) + 1.0f;
    return tf * idf;
}

int md_index_query(const md_index_t *idx, const char *query,
                   md_index_result_t *results, size_t max_results,
                   size_t *out_count) {
    char qcopy[1024];
    strncpy(qcopy, query, sizeof(qcopy) - 1);
    qcopy[sizeof(qcopy) - 1] = '\0';

    char *terms[64];
    size_t term_count = 0;
    char *token = strtok(qcopy, " \t\n");
    while (token && term_count < 64) {
        normalize_term(token);
        terms[term_count++] = token;
        token = strtok(NULL, " \t\n");
    }

    typedef struct { uint64_t doc_id; float score; } doc_score_t;
    doc_score_t *scores = calloc(idx->doc_count, sizeof(doc_score_t));
    if (!scores) return -1;

    for (size_t t = 0; t < term_count; t++) {
        for (size_t p = 0; p < idx->posting_count; p++) {
            if (strcmp(idx->postings[p].term, terms[t]) == 0
