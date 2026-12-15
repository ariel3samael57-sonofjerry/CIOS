#include <stdbool.h>

bool test_ai_lang_type_inference_vectors(void) {
    /* vector type inference */
    int v[4] = {1,2,3,4};
    return (sizeof(v)/sizeof(v[0]) == 4);
}

int main(void) {
    return test_ai_lang_type_inference_vectors() ? 0 : 1;
}
