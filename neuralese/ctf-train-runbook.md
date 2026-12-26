## CTF-2 Runbook

Colab T4 sessions follow lanes-first order. Runs trigger separately. This job delivers code, runbook and smoke only.

Sequence: entropy LM first. Then pilots on entropy-vs-space patching. Main run targets twenty billion bytes. Follow with twin run. Finish with ablations.

Checkpoint full optimizer state every thirty to sixty minutes to HF. Resume must be safe. Use fp16 with loss scaling on T4. AdamW cosine schedule applies.

Smoke tests cover CPU forward backward on tiny config, patch boundaries, save resume round trip and param count in one hundred eighty to two hundred twenty million band. No Colab execution occurs in this job.
