/* basic scheduler queue stub */
struct sched_queue { unsigned long head, tail; };
static struct sched_queue q;
void sched_queue_init(void) { q.head = q.tail = 0; }
int sched_queue_empty(void) { return q.head == q.tail; }
