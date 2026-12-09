void seal_stepper_queue_close(struct eventq *q) {
	if (!q) return;
	q->head = q->tail = 0;
	q->closed = 1;
}
