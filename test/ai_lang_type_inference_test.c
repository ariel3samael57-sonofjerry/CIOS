#include <stdbool.h>
bool infer_contract_template_type(const char *tmpl, int *out_ty);
int main(void) {
    int ty = 0;
    bool ok = infer_contract_template_type("template { uint x; }", &ty);
    return ok && ty == 1 ? 0 : 1;
}
