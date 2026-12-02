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

struct ipv6_addr {
    uint8_t addr[16];
};

bool is_link_local(const struct ipv6_addr *addr) {
    return (addr->addr[0] & 0xff) == 0xfe && (addr->addr[1] & 0xc0) == 0x80;
}

void generate_slaac_address(struct ipv6_addr *addr, const struct ipv6_addr *prefix, const struct ipv6_addr *interface_id) {
    memcpy(addr->addr, prefix->addr, 8);
    memcpy(&addr->addr[8], interface_id->addr, 8);
}

int slAAC_init(void) {
    struct ipv6_addr link_local_prefix = { {0xfe, 0x80, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0} };
    struct ipv6_addr interface_id = { {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1} };
    struct ipv6_addr slaac_addr;

    if (!is_link_local(&link_local_prefix)) {
        return -1; // Invalid link-local prefix
    }

    generate_slaac_address(&slaac_addr, &link_local_prefix, &interface_id);

    // TODO: Assign the generated SLAAC address to the network interface

    return 0;
}
