#include "include/kernel.h"
#include "include/eventfd.h"
#include <stdint.h>

#define DMG_MAX 32
struct dmg {
    uint16_t x, y, w, h;
    uint16_t client; /* P4: who posted */
    int valid;
};
static struct dmg ring[DMG_MAX];
static int head, tail, count;
static uint64_t post_total, poll_total;
static uint64_t client_posts[8];

void damage_init(void) {
    head = tail = count = 0;
    post_total = poll_total = 0;
    for (int i = 0; i < 8; i++) client_posts[i] = 0;
}

int damage_post_client(int client, int x, int y, int w, int h);

int damage_post(int x, int y, int w, int h) {
    return damage_post_client(0, x, y, w, h);
}

int damage_post_client(int client, int x, int y, int w, int h) {
    eventfd_signal();
    if (w <= 0 || h <= 0) return -1;
    if (x < 0) x = 0;
    if (y < 0) y = 0;
    if (w > 4096) w = 4096;
    if (h > 4096) h = 4096;
    if (client < 0) client = 0;
    if (client > 7) client = 7;
    if (count >= DMG_MAX) {
        tail = (tail + 1) % DMG_MAX;
        count--;
    }
    ring[head].x = (uint16_t)x;
    ring[head].y = (uint16_t)y;
    ring[head].w = (uint16_t)w;
    ring[head].h = (uint16_t)h;
    ring[head].client = (uint16_t)client;
    ring[head].valid = 1;
    head = (head + 1) % DMG_MAX;
    count++;
    post_total++;
    client_posts[client]++;
    return 0;
}

/* Pack: client<<56 | x<<40 | y<<24 | w<<12 | h  (12-bit fields where possible)
 * Keep legacy compatible lower 64 with x,y,w,h 16-bit and client in high of poll via separate?
 * Return: (client<<48)|(x<<32)|(y<<16)|w  and h lost — use original packing + client in a2 style:
 * Original: x<<48|y<<32|w<<16|h
 * New: keep that; client available via damage_last_client() */
static int last_client;

uint64_t damage_poll(void) {
    if (count <= 0) return 0;
    struct dmg *d = &ring[tail];
    last_client = (int)d->client;
    uint64_t r = ((uint64_t)d->x << 48) | ((uint64_t)d->y << 32) |
                 ((uint64_t)d->w << 16) | (uint64_t)d->h;
    d->valid = 0;
    tail = (tail + 1) % DMG_MAX;
    count--;
    poll_total++;
    return r;
}

int damage_last_client(void) {
    return last_client;
}

void damage_report(void) {
    console_write("damage: queue=");
    console_write_dec((uint64_t)count);
    console_write(" post=");
    console_write_dec(post_total);
    console_write(" poll=");
    console_write_dec(poll_total);
    console_write(" clients[");
    for (int i = 0; i < 8; i++) {
        if (i) console_write(",");
        console_write_dec(client_posts[i]);
    }
    console_write("]\n");
}
