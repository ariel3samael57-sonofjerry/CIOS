#pragma once
#include <stdint.h>

#define JRN_MAX 64
#define JRN_LINE 80

enum jrnl_level {
    JRN_INFO = 0,
    JRN_WARN = 1,
    JRN_ERR  = 2,
    JRN_DBG  = 3
};

void journal_init(void);
void journal_log(int level, const char *msg);
void journal_report(void);
int  journal_get(int index, char *out, int max);
int  journal_count(void);
/* Phase W */
int  journal_flush(void);   /* persist to VFS + diskfs_sync */
int  journal_load(void);    /* restore from VFS if present */
