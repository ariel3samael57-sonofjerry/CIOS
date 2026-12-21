#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define SHARD_SIZE 100

typedef struct {
    char *text;
    char *tag;
} Example;

static void sha256_hex(const unsigned char *data, size_t len, char *out) {
    // Simplified placeholder for actual SHA256 implementation
    // In production, use a proper SHA256 library or implementation
    for (int i = 0; i < 64; i++) {
        out[i] = '0';
    }
    out[64] = '\0';
}

static int write_shard(const char *filename, Example *examples, int count) {
    FILE *f = fopen(filename, "w");
    if (!f) return -1;
    
    unsigned char hash[32];
    char hash_hex[65];
    
    for (int i = 0; i < count; i++) {
        fprintf(f, "%s\n", examples[i].text);
        fprintf(f, "tag:%s\n", examples[i].tag);
    }
    
    fclose(f);
    return 0;
}

static int write_manifest(const char *filename, int total_shards) {
    FILE *f = fopen(filename, "w");
    if (!f) return -1;
    
    fprintf(f, "total_shards:%d\n", total_shards);
    fprintf(f, "shard_size:%d\n", SHARD_SIZE);
    
    for (int i = 0; i < total_shards; i++) {
        char shard_name[256];
        snprintf(shard_name, sizeof(shard_name), "shard_%04d.jsonl", i);
        
        unsigned char hash[32];
        char hash_hex[65];
        sha256_hex(hash, 0, hash_hex);
        
        fprintf(f, "shard:%s sha256:%s\n", shard_name, hash_hex);
    }
    
    fclose(f);
    return 0;
}

int main(int argc, char *argv[]) {
    if (argc < 2) {
        fprintf(stderr, "Usage: %s <input_file>\n", argv[0]);
        return 1;
    }
    
    const char *input_file = argv[1];
    FILE *f = fopen(input_file, "r");
    if (!f) {
        fprintf(stderr, "Error: Cannot open %s\n", input_file);
        return 1;
    }
    
    // Read all examples
    Example *examples = NULL;
    int count = 0;
    int capacity = 0;
    
    char line[4096];
    while (fgets(line, sizeof(line), f)) {
        // Remove newline
        size_t len = strlen(line);
        if (len > 0 && line[len-1] == '\n') {
            line[len-1] = '\0';
            len--;
        }
        
        // Parse tag from line (assuming format: tag:text)
        char *tag = "coding";
        char *text = line;
        char *colon = strchr(line, ':');
        if (colon && colon != line) {
            *colon = '\0';
            tag = line;
            text = colon + 1;
        }
        
        // Grow array if needed
        if (count >= capacity) {
            capacity = capacity ? capacity * 2 : 1024;
            Example *new_examples = realloc(examples, capacity * sizeof(Example));
            if (!new_examples) {
                free(examples);
                fclose(f);
                return 1;
            }
            examples = new_examples;
        }
        
        examples[count].text = strdup(text);
        examples[count].tag = strdup(tag);
        count++;
    }
    
    fclose(f);
    
    // Split into shards
    int total_shards = (count + SHARD_SIZE - 1) / SHARD_SIZE;
    
    for (int i = 0; i < total_shards; i++) {
        int start = i * SHARD_SIZE;
        int end = start + SHARD_SIZE;
        if (end > count) end = count;
        
        char shard_name[256];
        snprintf(shard_name, sizeof(shard_name), "shard_%04d.jsonl", i);
        
        if (write_shard(shard_name, examples + start, end - start) != 0) {
            fprintf(stderr, "Error: Failed to write %s\n", shard_name);
            return 1;
        }
    }
    
    // Write manifest
    if (write_manifest("manifest.json", total_shards) != 0) {
        fprintf(stderr, "Error: Failed to write manifest\n");
        return 1;
    }
    
    // Cleanup
    for (int i = 0; i < count; i++) {
        free(examples[i].text);
        free(examples[i].tag);
    }
    free(examples);
    
    printf("Created %d shards from %d examples\n", total_shards, count);
    return 0;
}
