#include "obv.h"
#include <assert.h>

int main(void) {
    obv_state_t s;
    obv_init(&s);

    assert(obv_value(&s) == 0);

    obv_update(&s, 100, 1000);
    assert(obv_value(&s) == 0);

    obv_update(&s, 105, 500);
    assert(obv_value(&s) == 500);

    obv_update(&s, 110, 300);
    assert(obv_value(&s) == 800);

    obv_update(&s, 108, 200);
    assert(obv_value(&s) == 600);

    obv_update(&s, 108, 100);
    assert(obv_value(&s) == 600);

    obv_update(&s, 102, 400);
    assert(obv_value(&s) == 200);

    return 0;
}
