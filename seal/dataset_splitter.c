#include <stddef.h>
void split_dataset(const int *data, size_t n, size_t split, int **train, size_t *train_n, int **test, size_t *test_n) {
  if (!data || split > n) { *train = *test = NULL; *train_n = *test_n = 0; return; }
  *train_n = split; *test_n = n - split;
  *train = (int *)data; *test = (int *)(data + split);
}
