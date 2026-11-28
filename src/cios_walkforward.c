#include <stddef.h>

typedef int (*cios_wf_eval_fn)(void *ctx,
                               size_t train_start,
                               size_t train_end,
                               size_t test_start,
                               size_t test_end);

typedef struct {
    size_t windows;
    size_t passed;
    size_t failed;
    unsigned int score_ppm;
} cios_wf_result;

int cios_walkforward_run(size_t samples,
                         size_t train_len,
                         size_t test_len,
                         size_t step,
                         cios_wf_eval_fn eval,
                         void *ctx,
                         cios_wf_result *out)
{
    size_t train_start;
    size_t test_start;
    size_t test_end;

    if (out == NULL || eval == NULL || train_len == 0 || test_len == 0 ||
        step == 0 || train_len > samples || test_len > samples - train_len) {
        return -1;
    }

    out->windows = 0;
    out->passed = 0;
    out->failed = 0;
    out->score_ppm = 0;

    train_start = 0;
    test_start = train_len;
    test_end = train_len + test_len;

    while (test_end <= samples) {
        int rc = eval(ctx, train_start, test_start, test_start, test_end);
        out->windows++;
        if (rc == 0) {
            out->passed++;
        } else {
            out->failed++;
        }

        if (step > samples - test_end) {
            break;
        }
        train_start += step;
        test_start += step;
        test_end += step;
    }

    if (out->windows != 0) {
        out->score_ppm = (unsigned int)
            (((unsigned long long)out->passed * 1000000ULL) / out->windows);
    }
    return 0;
}
