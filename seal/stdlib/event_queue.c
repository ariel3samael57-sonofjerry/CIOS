#include <stddef.h>
#include <stdint.h>
typedef struct { uint32_t head, tail, mask; void *buf[16]; } eq_t;
static eq_t q;
void eq_push(void *e) { uint32_t n=(q.tail+1)&q.mask; if(n!=q.head){q.buf[q.tail]=e;q.tail=n;} }
void *eq_pop(void) { if(q.head==q.tail)return NULL; void *e=q.buf[q.head]; q.head=(q.head+1)&q.mask; return e; }
void eq_init(void){q.head=q.tail=0;q.mask=15;}
