#pragma once
#include <stdint.h>

/* Phase AJ: simple kernel eventfd for damage/mouse wakeups */
void eventfd_init(void);
void eventfd_signal(void);          /* increment counter */
int  eventfd_read(void);            /* returns current count, clears it */
int  eventfd_pending(void);
uint32_t eventfd_seq(void); /* Phase AL */         /* non-zero if signaled */
int  eventfd_create_fd(void);       /* returns a process fd that can be polled */
