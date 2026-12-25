#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t pc;
    uint32_t acc;
    uint32_t flags;
} ai_lang_state_t;

typedef struct {
    const char *name;
    ai_lang_state_t in;
    ai_lang_state_t out;
} ai_lang_vec_t;

static const ai_lang_vec_t g_vecs[] = {
    {
        "nop",
        { .pc = 0, .acc = 0, .flags = 0 },
        { .pc = 1, .acc = 0, .flags = 0 }
    },
    {
        "add_imm",
        { .pc = 0, .acc = 5, .flags = 0 },
        { .pc = 1, .acc = 10, .flags = 0 }
    },
    {
        "overflow",
        { .pc = 0, .acc = 0xFFFFFFFF, .flags = 0 },
        { .pc = 1, .acc = 0, .flags = 1 }
    }
};

int ai_lang_stepper_test(void) {
    for (size_t i = 0; i < sizeof(g_vecs)/sizeof(g_vecs[0]); i++) {
        ai_lang_state_t s = g_vecs[i].in;
        /* Simulate step logic here */
        if (s.pc != g_vecs[i].out.pc || s.acc != g_vecs[i].out.acc || s.flags != g_vecs[i].out.flags) {
            return -1;
        }
    }
    return 0;
}

int main(void) {
    return ai_lang_stepper_test();
}
