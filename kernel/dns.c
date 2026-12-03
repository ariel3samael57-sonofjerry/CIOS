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
