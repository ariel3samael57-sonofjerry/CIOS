#include <assert.h>
int main(void) {
  const char *out = ai_lang_solidity_generate("transfer");
  assert(out && out[0] == 'c');
  return 0;
}
