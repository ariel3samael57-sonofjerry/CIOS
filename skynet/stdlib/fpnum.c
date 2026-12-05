typedef int32_t q15_16;
static inline q15_16 q_add(q15_16 a, q15_16 b){return a+b;}
static inline q15_16 q_mul(q15_16 a, q15_16 b){return (int32_t)(((int64_t)a*b)>>16);}
