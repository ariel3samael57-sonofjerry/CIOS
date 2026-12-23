#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef struct {
    char *url;
    char *license;
    time_t retrieval_date;
    char *content_hash;
} SourceItem;

void ingest_source_item(SourceItem *item) {
    // Placeholder function to simulate ingestion
    printf("Ingesting item from %s\n", item->url);
}

int main() {
    // Example data
    SourceItem items[] = {
        {"https://arxiv.org/pdf/hep-th/0409192.pdf", "CC-BY-4.0", time(NULL), "hash1"},
        {"https://www.nist.gov/publications/fips-203-post-quantum-cryptography-standardization-process", "public-domain", time(NULL), "hash2"}
    };
    int num_items = sizeof(items) / sizeof(items[0]);

    for (int i = 0; i < num_items; i++) {
        ingest_source_item(&items[i]);
    }

    return 0;
}
