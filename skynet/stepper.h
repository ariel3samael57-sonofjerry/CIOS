#ifndef SKYNET_STEPPER_H
#define SKYNET_STEPPER_H

#ifdef __cplusplus
extern "C" {
#endif

/* Initialize the simulation stepper.
 * Returns 0 on success, non-zero on failure.
 */
int stepper_init(void);

/* Perform a simulation step.
 * @param delta_time: time increment in seconds.
 * Returns 0 on success, non-zero on failure.
 */
int stepper_step(double delta_time);

/* Finalize the simulation stepper and release resources.
 * Returns 0 on success.
 */
int stepper_finalize(void);

#ifdef __cplusplus
}
#endif

#endif /* SKYNET_STEPPER_H */
