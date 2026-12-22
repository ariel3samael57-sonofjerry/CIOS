#include <stdint.h>
static uint32_t shards[4];
static uint32_t lineage;
void shard_sched_step(uint32_t s, uint32_t e) { shards[s] = e; lineage++; }
uint32_t shard_sched_digest(void) { return lineage; }
