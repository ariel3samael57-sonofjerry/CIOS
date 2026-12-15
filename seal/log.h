#ifndef SEAL_LOG_H
#define SEAL_LOG_H

#define LOG_TRACE(fmt, ...) journal_log(0, fmt, ##__VA_ARGS__)
#define LOG_DEBUG(fmt, ...) journal_log(1, fmt, ##__VA_ARGS__)
#define LOG_INFO(fmt, ...)  journal_log(2, fmt, ##__VA_ARGS__)
#define LOG_WARN(fmt, ...)  journal_log(3, fmt, ##__VA_ARGS__)
#define LOG_ERROR(fmt, ...) journal_log(4, fmt, ##__VA_ARGS__)

void journal_log(int level, const char *fmt, ...);

#define LOG(msg) journal_hook(msg)

void journal_hook(const char *msg);

#endif
