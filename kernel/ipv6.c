#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include <net/ip.h>
#include <net/icmp6.h>

static void icmp6_neighbor_discovery(uint8_t *packet, size_t len) {
    struct icmp6_header *hdr = (struct icmp6_header *)packet;
    if (len < sizeof(struct icmp6_header)) {
        return;
    }
    if (hdr->type != ICMP6_TYPE_NEIGHBOR_SOLICITATION && hdr->type != ICMP6_TYPE_NEIGHBOR_ADVERTISEMENT) {
        return;
    }
    // Process the packet based on its type
    if (hdr->type == ICMP6_TYPE_NEIGHBOR_SOLICITATION) {
        // Handle Neighbor Solicitation
    } else if (hdr->type == ICMP6_TYPE_NEIGHBOR_ADVERTISEMENT) {
        // Handle Neighbor Advertisement
    }
}

void ipv6_handle_packet(uint8_t *packet, size_t len) {
    struct ip_header *ip_hdr = (struct ip_header *)packet;
    if (len < sizeof(struct ip_header)) {
        return;
    }
    if (ip_hdr->protocol != IPPROTO_ICMPV6) {
        return;
    }
    icmp6_neighbor_discovery(packet + sizeof(struct ip_header), len - sizeof(struct ip_header));
}
