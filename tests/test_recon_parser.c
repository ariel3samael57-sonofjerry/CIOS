#include <stdio.h>
#include <string.h>
#include <stdint.h>

/* Stub for the function under test (assumed to be in recon_parser.h) */
/* In a real scenario, this would be #include "recon_parser.h" */

typedef struct {
    uint8_t eth_type[2];
    uint8_t ip_proto;
    uint16_t src_port;
    uint16_t dst_port;
} recon_packet_t;

/* Mock implementation for testing */
int recon_parse_packet(const uint8_t *data, size_t len, recon_packet_t *out) {
    if (len < 14) return -1;
    out->eth_type[0] = data[12];
    out->eth_type[1] = data[13];
    if (len < 34) return -1;
    out->ip_proto = data[23];
    if (out->ip_proto == 6 || out->ip_proto == 17) {
        out->src_port = (data[34] << 8) | data[35];
        out->dst_port = (data[36] << 8) | data[37];
    } else {
        out->src_port = 0;
        out->dst_port = 0;
    }
    return 0;
}

int main(void) {
    uint8_t pkt[64] = {0};
    pkt[12] = 0x08; pkt[13] = 0x00; /* IPv4 */
    pkt[23] = 0x06;                 /* TCP */
    pkt[34] = 0xC0; pkt[35] = 0x00; /* 49152 */
    pkt[36] = 0x00; pkt[37] = 0x50; /* 80 */

    recon_packet_t out;
    memset(&out, 0, sizeof(out));

    if (recon_parse_packet(pkt, 64, &out) != 0) {
        printf("FAIL: parse error\n");
        return 1;
    }

    if (out.src_port != 49152 || out.dst_port != 80) {
        printf("FAIL: port mismatch\n");
        return 1;
    }

    printf("PASS\n");
    return 0;
}
