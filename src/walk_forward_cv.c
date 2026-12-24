// Walk-forward (rolling window) cross-validation implementation.
// Freestanding C11, no libc dependencies.
// Calls user-provided callback for each train/test split.
// Parameters:
//   data        - pointer to array of double values.
//   n           - total number of elements in data.
//   train_size  - number of elements in each training window.
//   test_size   - number of elements in each testing window.
//   callback    - function invoked with pointers to train and test slices.
//                 Signature: void callback(const double *train, size_t train_n,
//                                          const double *test, size_t test_n);
// Returns 0 on success, -1 if parameters are invalid.
#include <stddef.h>

int walk_forward_cv(const double *data, size_t n,
                    size_t train_size, size_t test_size,
                    void (*callback)(const double *, size_t,
                                     const double *, size_t))
{
    if (!data || !callback || train_size == 0 || test_size == 0)
        return -1;
    if (train_size + test_size > n)
        return -1;

    size_t start = 0;
    while (start + train_size + test_size <= n) {
        const double *train = data + start;
        const double *test  = data + start + train_size;
        callback(train, train_size, test, test_size);
        start += test_size;
    }
    return 0;
}

