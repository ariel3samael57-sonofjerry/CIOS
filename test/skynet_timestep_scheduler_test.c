#include <assert.h>

void test_skynet_timestep_scheduler_basic(void) {
    int timestep = 0;
    timestep = skynet_sim_step(timestep);
    assert(timestep == 1);
    timestep = skynet_sim_step(timestep);
    assert(timestep == 2);
}

int main(void) {
    test_skynet_timestep_scheduler_basic();
    return 0;
}
