#ifndef SEAL_LOG_H
#define SEAL_LOG_H

#define LOG(msg) journal_hook(msg)

void journal_hook(const char *msg);

#endif
