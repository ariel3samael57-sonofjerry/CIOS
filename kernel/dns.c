#include <stdint.h>
#include <string.h>

typedef struct {
    uint16_t transaction_id;
    uint16_t flags;
    uint16_t questions;
    uint16_t answers;
    uint16_t authorities;
    uint16_t additionals;
} dns_header_t;

typedef struct {
    uint16_t type;
    uint16_t class;
} dns_question_t;

typedef struct {
    uint16_t type;
    uint16_t class;
    uint32_t ttl;
    uint16_t rdlength;
    uint8_t rdata[4];
} dns_answer_a_t;

int parse_dns_a_answer(const uint8_t *packet, size_t packet_size, dns_answer_a_t **answers, size_t *num_answers) {
    const uint8_t *ptr = packet + sizeof(dns_header_t);
    size_t num_questions = ntohs(((dns_header_t *)packet)->questions);
    ptr += num_questions * sizeof(dns_question_t);

    *num_answers = ntohs(((dns_header_t *)packet)->answers);
    if (*num_answers == 0) {
        return 0;
    }

    *answers = malloc(*num_answers * sizeof(dns_answer_a_t));
    if (!*answers) {
        return -1;
    }

    for (size_t i = 0; i < *num_answers; ++i) {
        if ((ptr + sizeof(dns_answer_a_t)) > (packet + packet_size)) {
            free(*answers);
            return -1;
        }

        memcpy(&((*answers)[i]), ptr, sizeof(dns_answer_a_t));
        ptr += sizeof(dns_answer_a_t);
    }

    return 0;
}
#include <stdint.h>
#include <string.h>

// Function to construct a DNS A query
void build_dns_a_query(uint8_t *buffer, const char *domain_name) {
    // DNS header
    buffer[0] = 0x00; // ID (lower byte)
    buffer[1] = 0x01; // ID (upper byte)
    buffer[2] = 0x01; // Flags (QR=0, OPCODE=0, AA=0, TC=0, RD=1, RA=0, Z=0, RCODE=0)
    buffer[3] = 0x00; // Flags (RA=0, Z=0, RCODE=0)
    buffer[4] = 0x00; // QDCOUNT (lower byte)
    buffer[5] = 0x01; // QDCOUNT (upper byte)
    buffer[6] = 0x00; // ANCOUNT (lower byte)
    buffer[7] = 0x00; // ANCOUNT (upper byte)
    buffer[8] = 0x00; // NSCOUNT (lower byte)
    buffer[9] = 0x00; // NSCOUNT (upper byte)
    buffer[10] = 0x00; // ARCOUNT (lower byte)
    buffer[11] = 0x00; // ARCOUNT (upper byte)

    // Query section
    uint8_t *ptr = &buffer[12];
    size_t len = strlen(domain_name);
    for (size_t i = 0; i < len; ++i) {
        if (domain_name[i] == '.') {
            *ptr++ = i;
            len -= i + 1;
            domain_name += i + 1;
            i = -1;
        } else {
            *ptr++ = domain_name[i];
        }
    }
    *ptr++ = 0x00; // End of domain name
    *ptr++ = 0x00; // Type (A)
    *ptr++ = 0x00; // Class (IN)
}
