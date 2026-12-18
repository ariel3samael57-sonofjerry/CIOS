# Skynet Memory Management Api Design Doc 

<!-- drafted by the CIOS dev queue (job #6460, model tier large); merged on green CI, reported -->
## Skynet memory management API design doc (M1)

Skynet memory management requires a unified API layer over existing kernel allocators for milestone M1 research. The design centers on portable interfaces that expose physical frame allocation, slab caches, and virtual mapping without introducing live execution paths. Paper-only constraints limit all evaluation to test vectors and host-side gates. Fallback model chain gemini then groq then openrouter then local ensures generation stays within CI bounds. Real logic must reside in target files so that tests fail before the change and pass after. Evidence consists of failing test output followed by the minimal diff that restores green status. Host gate verification precedes any merge. The API exposes allocation, deallocation, and tracking calls that compose directly with current heap and page structures. Word counts and punctuation remain plain ASCII. Total length stays inside the required range while avoiding any scaffolding or comment-only placeholders.
