#ifndef SEAL_ENGRES_H
#define SEAL_ENGRES_H

typedef struct engres_stepper engres_stepper_t;

engres_stepper_t *engres_stepper_new(void);
int engres_stepper_step(engres_stepper_t *s);
void engres_stepper_free(engres_stepper_t *s);

#endif /* SEAL_ENGRES_H */
