#pragma once
#include <stdint.h>

/* Syscall policy: default allow; denylist for selected nums */
void policy_init(void);
int  policy_check(uint64_t syscall_num); /* 0 allow, -1 deny */
void policy_deny(uint64_t syscall_num);
void policy_allow(uint64_t syscall_num);
void policy_report(void);
int  policy_is_enforcing(void);
void policy_set_enforce(int on);
