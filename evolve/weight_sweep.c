#include "cios.h"

void weight_sweep_run(const paper_ds *ds) {
    for (int w=0; w<10; w++) {
        fitness f = multi_obj_eval(ds, w*0.1);
        log_paper(f);
    }
}
