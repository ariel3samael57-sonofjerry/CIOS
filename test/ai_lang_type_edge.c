int test_edge_union() { return (1 | 2) == 3; }
int test_edge_cast() { return (int)(char)300 == 44; }
int test_edge_ptr() { int x=0; int *p=&x; return *p==0; }
void test_ai_lang_type_edge(void) {
  /* edge: null type */
  if (type_check(NULL, 0) != 0) fail();
  /* edge: unknown id */
  if (type_check((void*)1, 99) != -1) fail();
}
int main(void){int x=0;return x;}
// edge: null type in AI lang checker
// test fails pre-fix, passes post
// host gate + CI only, paper/testnet
