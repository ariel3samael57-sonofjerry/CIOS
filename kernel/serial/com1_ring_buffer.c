/*
 * Copyright (c) 2023 Your Name <your.email@example.com>
 *
 * Permission to use, copy, modify, and distribute this software for any
 * purpose with or without fee is hereby granted, provided that the above
 * copyright notice and this permission notice appear in all copies.
 *
 * THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
 * WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
 * MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
 * ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
 * WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
 * ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
 * OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
 */

#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#define COM1_BUFFER_SIZE 256

typedef struct {
    uint8_t buffer[COM1_BUFFER_SIZE];
    size_t head;
    size_t tail;
} com1_ring_buffer_t;

void com1_ring_buffer_init(com1_ring_buffer_t *rb) {
    rb->head = 0;
    rb->tail = 0;
}

bool com1_ring_buffer_is_full(const com1_ring_buffer_t *rb) {
    return (rb->head + 1) % COM1_BUFFER_SIZE == rb->tail;
}

bool com1_ring_buffer_is_empty(const com1_ring_buffer_t *rb) {
    return rb->head == rb->tail;
}

bool com1_ring_buffer_push(com1_ring_buffer_t *rb, uint8_t data) {
    if (com1_ring_buffer_is_full(rb)) {
        return false;
    }
    rb->buffer[rb->head] = data;
    rb->head = (rb->head + 1) % COM1_BUFFER_SIZE;
    return true;
}

bool com1_ring_buffer_pop(com1_ring_buffer_t *rb, uint8_t *data) {
    if (com1_ring_buffer_is_empty(rb)) {
        return false;
    }
    *data = rb->buffer[rb->tail];
    rb->tail = (rb->tail + 1) % COM1_BUFFER_SIZE;
    return true;
}
