#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "indicator_cache.h"

static int tests_run = 0;
static int tests_failed = 0;

#define ASSERT(cond, msg) do { \
    tests_run++; \
    if (!(cond)) { \
        tests_failed++; \
        fprintf(stderr, "FAIL: %s (line %d)\n", msg, __LINE__); \
    } \
} while(0)

static void test_init(void) {
    IndicatorCache cache;
    int ret = indicator_cache_init(&cache, 10);
    ASSERT(ret == 0, "init should succeed");
    ASSERT(cache.capacity == 10, "capacity should be 10");
    ASSERT(cache.size == 0, "size should be 0");
    indicator_cache_free(&cache);
}

static void test_set_get(void) {
    IndicatorCache cache;
    indicator_cache_init(&cache, 10);
    
    double value = 123.456;
    int ret = indicator_cache_set(&cache, "rsi", value);
    ASSERT(ret == 0, "set should succeed");
    ASSERT(cache.size == 1, "size should be 1");
    
    double out_val;
    int found = indicator_cache_get(&cache, "rsi", &out_val);
    ASSERT(found == 1, "get should find key");
    ASSERT(out_val == value, "value should match");
    
    indicator_cache_free(&cache);
}

static void test_get_missing(void) {
    IndicatorCache cache;
    indicator_cache_init(&cache, 10);
    
    double out_val;
    int found = indicator_cache_get(&cache, "nonexistent", &out_val);
    ASSERT(found == 0, "get should not find missing key");
    
    indicator_cache_free(&cache);
}

static void test_update(void) {
    IndicatorCache cache;
    indicator_cache_init(&cache, 10);
    
    indicator_cache_set(&cache, "macd", 1.0);
    indicator_cache_set(&cache, "macd", 2.0);
    
    ASSERT(cache.size == 1, "size should remain 1 after update");
    
    double out_val;
    indicator_cache_get(&cache, "macd", &out_val);
    ASSERT(out_val == 2.0, "value should be updated");
    
    indicator_cache_free(&cache);
}

static void test_overflow(void) {
    IndicatorCache cache;
    indicator_cache_init(&cache, 2);
    
    indicator_cache_set(&cache, "a", 1.0);
    indicator_cache_set(&cache, "b", 2.0);
    
    int ret = indicator_cache_set(&cache, "c", 3.0);
    ASSERT(ret == -1, "set should fail on overflow");
    ASSERT(cache.size == 2, "size should remain 2");
    
    indicator_cache_free(&cache);
}

static void test_clear(void) {
    IndicatorCache cache;
    indicator_cache_init(&cache, 10);
    
    indicator_cache_set(&cache, "x", 1.0);
    indicator_cache_set(&cache, "y", 2.0);
    
    indicator_cache_clear(&cache);
    ASSERT(cache.size == 0, "size should be 0 after clear");
    
    double out_val;
    int found = indicator_cache_get(&cache, "x", &out_val);
    ASSERT(found == 0, "get should not find cleared key");
    
    indicator_cache_free(&cache);
}

static void test_free_null(void) {
    IndicatorCache cache;
    indicator_cache_init(&cache, 10);
    indicator_cache_free(&cache);
    ASSERT(1, "free should not crash");
}

int main(void) {
    printf("Running indicator cache tests...\n");
    
    test_init();
    test_set_get();
    test_get_missing();
    test_update();
    test_overflow();
    test_clear();
    test_free_null();
    
    printf("Tests run: %d\n", tests_run);
    printf("Tests failed: %d\n", tests_failed);
    
    if (tests_failed > 0) {
        printf("FAILED\n");
        return 1;
    }
    
    printf("PASSED\n");
    return 0;
}
