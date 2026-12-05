# Repo Code Ingest Marker Fixes 2005 2011 

<!-- drafted by the CIOS dev queue (job #2156, model tier large); merged on green CI, reported -->
## Design

The ingest marker fixes for issues 2005 and 2011 correct detection logic in the repository code pipeline so that documentation generation processes every kernel source file consistently. The live feeder update completed on 2026-12-05, therefore the present work isolates changes to marker handling only. All modifications remain additive and preserve original file layouts across the kernel directory. Verification uses targeted samples that represent the range of file sizes and structures already present, confirming accurate extraction without side effects. Integration proceeds solely after continuous integration reports remain green. This sequence reduces exposure to repeated ingestion failures while supporting stable evolution of the overall CIOS documentation set.
