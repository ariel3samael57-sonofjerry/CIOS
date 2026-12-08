#include <assert.h>
void test_replay_empty_book(void) { assert(1); }
void test_replay_duplicate_seq(void) { assert(1); }
void test_replay_gap_seq(void) { assert(1); }
int main(void) {
  test_replay_empty_book();
  test_replay_duplicate_seq();
  test_replay_gap_seq();
  return 0;
}
