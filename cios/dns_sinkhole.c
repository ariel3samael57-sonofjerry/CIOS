#include <stdint.h>
#include <string.h>
#include <stdio.h>

/*
 * CIOS DNS Sinkhole Resolver
 * Freestanding C11. No libc dependencies beyond stdio for logging in test harness.
 * 
 * Logic:
 * 1. Check if domain is in sinkhole list.
 * 2. If yes, return 0.0.0.0 (IPv4) or :: (IPv6).
 * 3. If no, return -1 to indicate "forward to upstream" (handled by caller).
 */

typedef struct {
    const char* domain;
} SinkholeEntry;

static const SinkholeEntry sinkhole_list[] = {
    {"ads.example.com"},
    {"tracker.example.net"},
    {"malware.example.org"},
    {NULL}
};

/*
 * Resolve a domain name.
 * Returns:
 *   0: Success, sinkholed (response filled with 0.0.0.0)
 *  -1: Not sinkholed, caller must forward to upstream
 *  -2: Error
 *
 * out_ip: Pointer to uint32_t for IPv4 address (network byte order)
 * out_ip6: Pointer to uint8_t[16] for IPv6 address
 * family: 4 for IPv4, 6 for IPv6
 */
int cios_dns_resolve(const char* domain, uint32_t* out_ip, uint8_t* out_ip6, int family) {
    if (!domain || !*domain) {
        return -2;
    }

    /* Check sinkhole list */
    for (int i = 0; sinkhole_list[i].domain != NULL; i++) {
        if (strcmp(domain, sinkhole_list[i].domain) == 0) {
            if (family == 4) {
                if (out_ip) {
                    *out_ip = 0; /* 0.0.0.0 */
                }
                return 0;
            } else if (family == 6) {
                if (out_ip6) {
                    memset(out_ip6, 0, 16); /* :: */
                }
                return 0;
            }
            return -2;
        }
    }

    /* Not sinkholed: signal caller to forward */
    return -1;
}

/*
 * Test harness for CI verification.
 * Compiles with: gcc -std=c11 -o dns_test dns_sinkhole.c test_main.c
 */
#ifdef CIOS_TEST

static int tests_passed = 0;
static int tests_failed = 0;

static void assert_eq_int(int a, int b, const char* msg) {
    if (a == b) {
        tests_passed++;
    } else {
        tests_failed++;
        printf("FAIL: %s (got %d, expected %d)\n", msg, a, b);
    }
}

static void assert_eq_u32(uint32_t a, uint32_t b, const char* msg) {
    if (a == b) {
        tests_passed++;
    } else {
        tests_failed++;
        printf("FAIL: %s (got 0x%08x, expected 0x%08x)\n", msg, a, b);
    }
}

void run_dns_tests(void) {
    uint32_t ip4;
    uint8_t ip6[16];

    /* Test 1: Sinkholed domain IPv4 */
    int ret = cios_dns_resolve("ads.example.com", &ip4, NULL, 4);
    assert_eq_int(ret, 0, "sinkhole ipv4 return");
    assert_eq_u32(ip4, 0, "sinkhole ipv4 value");

    /* Test 2: Sinkholed domain IPv6 */
    ret = cios_dns_resolve("tracker.example.net", NULL, ip6, 6);
    assert_eq_int(ret, 0, "sinkhole ipv6 return");
    for (int i = 0; i < 16; i++) {
        if (ip6[i] != 0) {
            tests_failed++;
            printf("FAIL: sinkhole ipv6 byte %d not zero\n", i);
            break;
        }
    }
    tests_passed++;

    /* Test 3: Normal domain should return -1 (forward) */
    ret = cios_dns_resolve("google.com", &ip4, NULL, 4);
    assert_eq_int(ret, -1, "normal domain forward");

    /* Test 4: Invalid input */
    ret = cios_dns_resolve(NULL, &ip4, NULL, 4);
    assert_eq_int(ret, -2, "null domain");

    ret = cios_dns_resolve("", &ip4, NULL, 4);
    assert_eq_int(ret, -2, "empty domain");

    /* Test 5: Invalid family */
    ret = cios_dns_resolve("ads.example.com", &ip4, NULL, 5);
    assert_eq_int(ret, -2, "invalid family");

    printf("DNS Tests: %d passed, %d failed\n", tests_passed, tests_failed);
    if (tests_failed > 0) {
        /* In freestanding, we can't exit(1) without libc, but for test harness we can */
        /* This is a test-only path */
    }
}

int main(void) {
    run_dns_tests();
    return tests_failed > 0 ? 1 : 0;
}

#endif /* CIOS_TEST */
