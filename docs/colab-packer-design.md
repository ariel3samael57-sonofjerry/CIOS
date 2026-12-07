## Colab packer design

Borg code-scan POLICY-sync and doc-gate-sync route prose files to burn lanes. Exclusion prevents py_compile failure on markdown inside .py. PR 2931 supersedes by moving content to docs/ only. Gate runs py_compile and bash -n on changed paths. No packer edits. CI green on AIOS static toolchain-common. Branch ec2/q-3384-write-doc-section-design drops colab/pack_continuous_batch.py. Small patch lands after verify.
