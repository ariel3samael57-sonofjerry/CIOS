## CIOS Music LLM Design Prototype

Architecture: Two-stage transformer pipeline. Stage 1: text-to-semantic tokens (lyrics, style tags, structure) using a 300M parameter decoder-only model trained on licensed/CC-BY datasets (MagnaTagATune, FMA, Jamendo, user-contributed). Stage 2: semantic-to-acoustic tokens using a 600M parameter RVQ-VAE decoder (EnCodec-style 8 codebooks, 8kHz) conditioned on Stage 1 output. Total ~900M params, fits 24GB VRAM for training, 8GB for inference.

Training data licensing: Only CC0, CC-BY, CC-BY-SA, and explicit opt-in datasets. No YouTube scraping, no commercial recordings. Metadata pipeline validates license per track before ingestion. Attribution index stored alongside checkpoints.

Tokenizer: 4096 semantic vocabulary (structure: verse, chorus, bridge, intro, outro; instruments: piano, guitar, drums, bass, synth, vocals; genre tags: 50 classes; tempo bins: 60-200 BPM; key: 24 major/minor). Acoustic tokenizer: EnCodec 8-codebook RVQ at 75Hz frame rate, 8kHz bandwidth.

GPU needs: Training: 4x A100 80GB for 2 weeks (Stage 1: 500k steps, Stage 2: 300k steps). Inference: single RTX 3090/4090 (24GB) or A10G (24GB) for real-time 30s generation. Quantization: INT8 for Stage 1, INT4 for Stage 2 decoder.

Prototype gates:
1. Unit tests: tokenizer round-trip, RVQ reconstruction SNR > 25dB, attention mask correctness.
2. Integration test: generate 10s clip from "upbeat pop verse chorus 120bpm C major" prompt, verify structure tokens match prompt.
3. License audit: CI job scans training manifest for non-permissive licenses, fails build on violation.
4. Host gate: inference latency < 2x realtime on RTX 3090, memory < 20GB.

No mainnet, no live trading, no copyrighted scraping, no spending without Adam approval. All checkpoints versioned in Skynet with license manifests.
