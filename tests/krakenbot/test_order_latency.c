#include <cios/test.h>
#include <cios/time.h>
#include <krakenbot/order_sim.h>

static void test_latency_model_basic(void)
{
    struct kb_latency_model model;
    kb_latency_model_init(&model, KB_LATENCY_MODEL_DEFAULT);

    uint64_t latency_ns = kb_latency_model_sample(&model);
    TEST_ASSERT(latency_ns > 0);
    TEST_ASSERT(latency_ns < 1000000000ULL);

    kb_latency_model_free(&model);
}

static void test_latency_model_percentiles(void)
{
    struct kb_latency_model model;
    kb_latency_model_init(&model, KB_LATENCY_MODEL_LOGNORMAL);

    uint64_t samples[10000];
    for (size_t i = 0; i < 10000; i++) {
        samples[i] = kb_latency_model_sample(&model);
    }

    uint64_t p50 = kb_percentile(samples, 10000, 50);
    uint64_t p99 = kb_percentile(samples, 10000, 99);
    uint64_t p999 = kb_percentile(samples, 10000, 999);

    TEST_ASSERT(p50 > 0);
    TEST_ASSERT(p99 > p50);
    TEST_ASSERT(p999 > p99);
    TEST_ASSERT(p999 < 500000000ULL);

    kb_latency_model_free(&model);
}

static void test_latency_model_order_type_variance(void)
{
    struct kb_latency_model model;
    kb_latency_model_init(&model, KB_LATENCY_MODEL_LOGNORMAL);

    uint64_t market_latency = kb_latency_model_sample_order(&model, KB_ORDER_MARKET);
    uint64_t limit_latency = kb_latency_model_sample_order(&model, KB_ORDER_LIMIT);
    uint64_t stop_latency = kb_latency_model_sample_order(&model, KB_ORDER_STOP);

    TEST_ASSERT(market_latency > 0);
    TEST_ASSERT(limit_latency > 0);
    TEST_ASSERT(stop_latency > 0);

    kb_latency_model_free(&model);
}

static void test_latency_model_load_factor(void)
{
    struct kb_latency_model model;
    kb_latency_model_init(&model, KB_LATENCY_MODEL_LOGNORMAL);

    uint64_t base_latency = kb_latency_model_sample(&model);

    kb_latency_model_set_load(&model, 0.5);
    uint64_t half_load = kb_latency_model_sample(&model);

    kb_latency_model_set_load(&model, 2.0);
    uint64_t double_load = kb_latency_model_sample(&model);

    TEST_ASSERT(half_load <= base_latency * 2);
    TEST_ASSERT(double_load >= base_latency);

    kb_latency_model_free(&model);
}

static void test_latency_model_deterministic_seed(void)
{
    struct kb_latency_model model1, model2;
    kb_latency_model_init(&model1, KB_LATENCY_MODEL_DETERMINISTIC);
    kb_latency_model_init(&model2, KB_LATENCY_MODEL_DETERMINISTIC);

    kb_latency_model_set_seed(&model1, 0xDEADBEEF);
    kb_latency_model_set_seed(&model2, 0xDEADBEEF);

    for (int i = 0; i < 100; i++) {
        uint64_t s1 = kb_latency_model_sample(&model1);
        uint64_t s2 = kb_latency_model_sample(&model2);
        TEST_ASSERT_EQ(s1, s2);
    }

    kb_latency_model_free(&model1);
    kb_latency_model_free(&model2);
}

TEST_LIST = {
    { "latency_model_basic", test_latency_model_basic },
    { "latency_model_percentiles", test_latency_model_percentiles },
    { "latency_model_order_type_variance", test_latency_model_order_type_variance },
    { "latency_model_load_factor", test_latency_model_load_factor },
    { "latency_model_deterministic_seed", test_latency_model_deterministic_seed },
    { NULL, NULL }
};
