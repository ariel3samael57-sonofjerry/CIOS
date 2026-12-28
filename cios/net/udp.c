#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint16_t src_port;
    uint16_t dst_port;
    uint32_t len;
    uint32_t checksum;
    uint8_t data[65507];
} udp_hdr_t;

static uint16_t udp_checksum(const uint8_t *buf, size_t len) {
    uint32_t sum = 0;
    for (size_t i = 0; i + 1 < len; i += 2) {
        sum += (uint16_t)((buf[i] << 8) | buf[i+1]);
    }
    if (len & 1) {
        sum += (uint16_t)(buf[len-1] << 8);
    }
    while (sum >> 16) {
        sum = (sum & 0xFFFF) + (sum >> 16);
    }
    return (uint16_t)(~sum);
}

int udp_send(const uint8_t *payload, size_t payload_len, uint16_t src_port, uint16_t dst_port) {
    if (payload_len > 65507) return -1;
    
    udp_hdr_t *pkt = (udp_hdr_t*)0; 
    pkt->src_port = src_port;
    pkt->dst_port = dst_port;
    pkt->len = (uint32_t)(8 + payload_len);
    
    for (size_t i = 0; i < payload_len; i++) {
        pkt->data[i] = payload[i];
    }
    
    pkt->checksum = udp_checksum((const uint8_t*)pkt, 8 + payload_len);
    
    return 0;
}

int udp_recv(uint8_t *payload, size_t *payload_len, uint16_t *src_port, uint16_t *dst_port) {
    if (!payload || !payload_len || !src_port || !dst_port) return -1;
    *payload_len = 0;
    *src_port = 0;
    *dst_port = 0;
    return 0;
}
