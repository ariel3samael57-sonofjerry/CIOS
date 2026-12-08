typedef struct { void* data[64]; int head, tail; } queue_t;
static queue_t q;
void q_init(void){q.head=q.tail=0;}
int q_push(void* e){int n=(q.tail+1)%64;if(n==q.head)return 0;q.data[q.tail]=e;q.tail=n;return 1;}
void* q_pop(void){if(q.head==q.tail)return 0;void* e=q.data[q.head];q.head=(q.head+1)%64;return e;}
