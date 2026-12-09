#include "include/journal.h"
#include "include/kernel.h"
void cios_journal_log(const char *msg) {
    (void)msg;
    /* logging hook stub */
}
#include "include/vfs.h"
#include "include/diskfs.h"

static char lines[JRN_MAX][JRN_LINE];
static int levels[JRN_MAX];
static int head, total;
static int dirty;

/* Same three-letter tags journal_flush writes into var/log/cios.log. */
static const char *journal_tag(int level) {
    if (level == JRN_WARN) return "WRN";
    if (level == JRN_ERR) return "ERR";
    if (level == JRN_DBG) return "DBG";
    return "INF";
}

/* Serial mirror of one stored line: "TAG message\n". */
static void journal_echo(int level, const char *line) {
    console_write(journal_tag(level));
    console_write(" ");
    if (line)
        console_write(line);
    console_write("\n");
}

void journal_init(void) {
    head = 0;
    total = 0;
    dirty = 0;
    for (int i = 0; i < JRN_MAX; i++) {
        lines[i][0] = 0;
        levels[i] = 0;
    }
}

void journal_log(int level, const char *msg) {
    if (!msg) return;
    int slot = head;
    int i = 0;
    while (msg[i] && i < JRN_LINE - 1) {
        lines[slot][i] = msg[i];
        i++;
    }
    lines[slot][i] = 0;
    levels[slot] = level;
    head = (slot + 1) % JRN_MAX;
    if (total < JRN_MAX) total++;
    dirty = 1;
    journal_echo(level, lines[slot]);
}

int journal_count(void) { return total; }

int journal_get(int index, char *out, int max) {
    if (!out || max < 2 || index < 0 || index >= total) return -1;
    int pos = head - 1 - index;
    while (pos < 0) pos += JRN_MAX;
    int i = 0;
    while (lines[pos][i] && i < max - 1) {
        out[i] = lines[pos][i];
        i++;
    }
    out[i] = 0;
    return levels[pos];
}

void journal_report(void) {
    console_write("journal: entries=");
    console_write_dec((uint64_t)total);
    console_write(dirty ? " dirty" : " clean");
    console_write(" (newest first)\n");
    int n = total < 12 ? total : 12;
    for (int i = 0; i < n; i++) {
        char buf[JRN_LINE];
        int lv = journal_get(i, buf, JRN_LINE);
        console_write("  [");
        if (lv == JRN_ERR) console_write("err");
        else if (lv == JRN_WARN) console_write("wrn");
        else if (lv == JRN_DBG) console_write("dbg");
        else console_write("inf");
        console_write("] ");
        console_write(buf);
        console_write("\n");
    }
}

/* Persist oldest→newest into a text blob for VFS */
int journal_flush(void) {
    static char blob[JRN_MAX * (JRN_LINE + 8)];
    int o = 0;
    int n = total;
    /* write chronological: oldest first */
    for (int idx = n - 1; idx >= 0; idx--) {
        char line[JRN_LINE];
        int lv = journal_get(idx, line, JRN_LINE);
        const char *tag = journal_tag(lv);
        /* TAG msg\n */
        for (int i = 0; tag[i] && o < (int)sizeof(blob) - 2; i++)
            blob[o++] = tag[i];
        if (o < (int)sizeof(blob) - 2) blob[o++] = ' ';
        for (int i = 0; line[i] && o < (int)sizeof(blob) - 2; i++)
            blob[o++] = line[i];
        if (o < (int)sizeof(blob) - 1) blob[o++] = '\n';
    }
    blob[o] = 0;
    if (vfs_write("var/log/cios.log", blob, o) < 0) {
        /* try flat path if dirs not ready */
        if (vfs_write("cios.log", blob, o) < 0)
            return -1;
    }
    diskfs_sync();
    dirty = 0;
    console_write("journal: flushed ");
    console_write_dec((uint64_t)o);
    console_write(" bytes\n");
    return 0;
}

int journal_load(void) {
    char buf[2048];
    int n = vfs_read("var/log/cios.log", buf, (int)sizeof(buf) - 1);
    if (n <= 0)
        n = vfs_read("cios.log", buf, (int)sizeof(buf) - 1);
    if (n <= 0) return -1;
    buf[n] = 0;
    /* parse lines into ring (append) */
    int i = 0;
    while (i < n) {
        while (i < n && (buf[i] == '\n' || buf[i] == '\r')) i++;
        if (i >= n) break;
        int lv = JRN_INFO;
        if (i + 3 < n && buf[i + 3] == ' ') {
            if (buf[i] == 'W') lv = JRN_WARN;
            else if (buf[i] == 'E') lv = JRN_ERR;
            else if (buf[i] == 'D') lv = JRN_DBG;
            i += 4;
        }
        char line[JRN_LINE];
        int j = 0;
        while (i < n && buf[i] != '\n' && buf[i] != '\r' && j < JRN_LINE - 1)
            line[j++] = buf[i++];
        line[j] = 0;
        if (j > 0)
            journal_log(lv, line);
        if (i < n && (buf[i] == '\n' || buf[i] == '\r')) i++;
    }
    dirty = 0;
    return 0;
}
