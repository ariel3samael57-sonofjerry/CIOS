#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define KBOT_PAPER_BUF_SIZE 4096

typedef struct {
    char *path;
    FILE *fp;
    char buf[KBOT_PAPER_BUF_SIZE];
    size_t len;
    size_t pos;
} kbot_paper_stream_t;

int kbot_paper_open(kbot_paper_stream_t *s, const char *path) {
    if (!s || !path) return -1;
    s->path = (char *)path;
    s->fp = fopen(path, "r");
    if (!s->fp) return -1;
    s->len = 0;
    s->pos = 0;
    return 0;
}

int kbot_paper_read_line(kbot_paper_stream_t *s, char *out, size_t out_size) {
    if (!s || !s->fp || !out || out_size == 0) return -1;
    if (fgets(out, (int)out_size, s->fp) == NULL) return -1;
    size_t len = strlen(out);
    if (len > 0 && out[len-1] == '\n') out[len-1] = '\0';
    return 0;
}

void kbot_paper_close(kbot_paper_stream_t *s) {
    if (s && s->fp) {
        fclose(s->fp);
        s->fp = NULL;
    }
}

int main(void) {
    kbot_paper_stream_t s;
    if (kbot_paper_open(&s, "paper_data.csv") != 0) return 1;
    char line[KBOT_PAPER_BUF_SIZE];
    while (kbot_paper_read_line(&s, line, sizeof(line)) == 0) {
        /* process line */
    }
    kbot_paper_close(&s);
    return 0;
}
