/* SPDX-License-Identifier: MIT */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <stdio.h>

#include "test.h"
#include "skynet/memmap.h"

static void test_memmap_parse_basic(void)
{
    const char *input = "0x1000-0x2000 rwx\n0x3000-0x4000 r--\n";
    struct skynet_memmap_region regions[8];
    size_t count = skynet_memmap_parse(input, regions, 8);

    ASSERT_EQ(count, 2);
    ASSERT_EQ(regions[0].start, 0x1000);
    ASSERT_EQ(regions[0].end, 0x2000);
    ASSERT_EQ(regions[0].perm, SKYNET_MEMMAP_R | SKYNET_MEMMAP_W | SKYNET_MEMMAP_X);
    ASSERT_EQ(regions[1].start, 0x3000);
    ASSERT_EQ(regions[1].end, 0x4000);
    ASSERT_EQ(regions[1].perm, SKYNET_MEMMAP_R);
}

static void test_memmap_parse_empty(void)
{
    const char *input = "";
    struct skynet_memmap_region regions[8];
    size_t count = skynet_memmap_parse(input, regions, 8);

    ASSERT_EQ(count, 0);
}

static void test_memmap_parse_whitespace(void)
{
    const char *input = "  \n\t\n  0x1000-0x2000 rw  \n  \n";
    struct skynet_memmap_region regions[8];
    size_t count = skynet_memmap_parse(input, regions, 8);

    ASSERT_EQ(count, 1);
    ASSERT_EQ(regions[0].start, 0x1000);
    ASSERT_EQ(regions[0].end, 0x2000);
    ASSERT_EQ(regions[0].perm, SKYNET_MEMMAP_R | SKYNET_MEMMAP_W);
}

static void test_memmap_parse_invalid_line(void)
{
    const char *input = "0x1000-0x2000 rwx\ninvalid line\n0x3000-0x4000 r--\n";
    struct skynet_memmap_region regions[8];
    size_t count = skynet_memmap_parse(input, regions, 8);

    ASSERT_EQ(count, 2);
    ASSERT_EQ(regions[0].start, 0x1000);
    ASSERT_EQ(regions[1].start, 0x3000);
}

static void test_memmap_parse_overflow(void)
{
    const char *input = "0x1000-0x2000 rwx\n0x3000-0x4000 r--\n0x5000-0x6000 rw-\n";
    struct skynet_memmap_region regions[2];
    size_t count = skynet_memmap_parse(input, regions, 2);

    ASSERT_EQ(count, 2);
}

static void test_memmap_perm_flags(void)
{
    ASSERT_EQ(skynet_memmap_perm_from_str("rwx"), SKYNET_MEMMAP_R | SKYNET_MEMMAP_W | SKYNET_MEMMAP_X);
    ASSERT_EQ(skynet_memmap_perm_from_str("rw-"), SKYNET_MEMMAP_R | SKYNET_MEMMAP_W);
    ASSERT_EQ(skynet_memmap_perm_from_str("r--"), SKYNET_MEMMAP_R);
    ASSERT_EQ(skynet_memmap_perm_from_str("--x"), SKYNET_MEMMAP_X);
    ASSERT_EQ(skynet_memmap_perm_from_str("---"), 0);
    ASSERT_EQ(skynet_memmap_perm_from_str("invalid"), 0);
}

static void test_memmap_addr_parse(void)
{
    uint64_t addr;
    ASSERT_TRUE(skynet_memmap_parse_addr("0x1000", &addr));
    ASSERT_EQ(addr, 0x1000);
    ASSERT_TRUE(skynet_memmap_parse_addr("4096", &addr));
    ASSERT_EQ(addr, 4096);
    ASSERT_FALSE(skynet_memmap_parse_addr("invalid", &addr));
    ASSERT_FALSE(skynet_memmap_parse_addr("", &addr));
}

int main(void)
{
    test_memmap_parse_basic();
    test_memmap_parse_empty();
    test_memmap_parse_whitespace();
    test_memmap_parse_invalid_line();
    test_memmap_parse_overflow();
    test_memmap_perm_flags();
    test_memmap_addr_parse();
    return test_summary();
}
