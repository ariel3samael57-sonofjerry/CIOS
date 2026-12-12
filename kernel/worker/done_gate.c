#include "cios.h"

int done_gate_check(job_t *j, evidence_t *ev) {
	if (!ev || ev->artifacts_size < 2048 || !ev->verifs_ran)
		return 0;
	if (j->kind == JOB_CODE && ev->tests_passed == 0)
		return 0;
	log_reject("/root/cios/state/done-gate-metrics.jsonl", j);
	return 1;
}
