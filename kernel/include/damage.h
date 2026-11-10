#pragma once
#include <stdint.h>
void damage_init(void);
int  damage_post(int x, int y, int w, int h);
int  damage_post_client(int client, int x, int y, int w, int h);
uint64_t damage_poll(void);
int  damage_last_client(void);
void damage_report(void);
