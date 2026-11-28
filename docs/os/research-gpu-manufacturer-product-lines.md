# Research: GPU Manufacturer Product Lines and Reliability for CIOS

<!-- CIOS queue job #475 (FUTURE, S). Research-only; no procurement. -->
<!-- Status as of 2026-11-28. Specs and prices move fast; re-check before buying. -->

## Summary

For CIOS GPU compute — Reptilian/Skynet training and inference, plus
the Colab T4 pipeline — the market in late 2026 is NVIDIA-dominant
(roughly 80–85% of data-centre AI accelerator revenue), with AMD as
the credible second source, Intel as a distant third, and hyperscaler
custom silicon (Google TPU, AWS Trainium) as cloud-only alternatives.
The buying decision is total cost per token, not peak FLOPS, and the
binding constraints for CIOS are software maturity (CUDA vs ROCm),
memory capacity per GPU, and availability — not headline specs.

## NVIDIA

## Data-centre lines (late 2026)

- **Hopper (H100/H200):** the deployment workhorse. H100 SXM: 80 GB
  HBM3, ~3.35 TB/s. H200: 141 GB HBM3e, ~4.8 TB/s. Hopper is
  entering end-of-life as Blackwell ramps; still the most available
  high-end card on rental markets.
- **Blackwell (B200/B300, GB200/GB300 NVL72):** current flagship.
  B200: ~192 GB HBM3e, ~8 TB/s. B300 (Blackwell Ultra): 288 GB
  HBM3e, ~8–10 TB/s, ~1,400–1,450 W TDP. GB200 NVL72 rack: 72 GPUs,
  ~13.4 TB HBM3e. Allocation-constrained at the top end.
- **Rubin (R100/R200, Vera Rubin NVL72):** ramping in H2 2026, full
  production per NVIDIA; up to 288 GB HBM4 per GPU, ~19–22 TB/s,
  NVLink 6.0. Broad cloud availability expected 2027. Rubin CPX
  (128 GB GDDR7) is an announced inference-focused part.
- **Workstation / edge:** RTX Pro line and DGX Spark (desktop AI).
  Relevant to CIOS only for local dev boxes, not training.

## Software and reliability

CUDA is the moat: ~4M developers, 3,000+ optimised libraries, and
every major framework ships CUDA-first. NVLink/NVSwitch give NVIDIA
the best multi-GPU scaling; rack-scale NVL72 is the reference design
for large training. Reliability is well characterised (HBM3e, SXM
form factor, mature drivers), but power density is the risk: B300
at ~1.45 kW per GPU means cooling and power delivery dominate
total cost. Supply is the other risk — flagship allocation is
constrained and pricing reflects it.

## AMD

## Data-centre lines (late 2026)

- **Instinct MI300X / MI325X (CDNA 3):** shipping, mature in the
  field at Microsoft and Meta. MI300X: 192 GB HBM3, ~5.3 TB/s.
  MI325X: 256 GB HBM3e, ~6 TB/s.
- **Instinct MI355X / MI400 (CDNA 4):** shipping/ramping in 2026.
  MI355X: up to 288 GB HBM3e, ~8 TB/s. MI400: 256 GB HBM3e,
  ~6.4 TB/s, ~1,200 W TDP, Infinity Fabric 4.0. MI400 is priced
  ~25–30% below B300 while delivering ~85–90% of training
  performance and matching NVIDIA on inference (vendor/analyst
  claims — verify independently).
- **MI450 / Helios rack:** MI400-series rack scale with EPYC Venice
  CPUs, announced for 2026; Meta's first gigawatt-scale deployment.

## Software and reliability

ROCm 6.x now supports PyTorch 2.5+ and TensorFlow 2.16+, and the
open-source Triton compiler is eroding CUDA lock-in — but CUDA-first
remains the default for new frameworks and kernels, and ROCm
regressions on new releases are still a real operational cost.
AMD's advantage for CIOS is memory per dollar and price: MI300X's
192 GB suits large-model inference and fine-tuning. Reliability of
the silicon is fine; the risk is software, not hardware. AMD is the
right second source for price leverage and for any CIOS-owned
hardware, provided the workload is validated on ROCm first.

## Intel

## Data-centre lines (late 2026)

- **Gaudi 3:** shipping in modest volumes (~80–120k units in 2026).
  An ASIC, not a GPU: good for standard transformer training/
  inference, narrower than a general GPU. Falcon Shores delayed
  to 2027.
- **Gaudi 4 / Jaguar Shores:** announced for late 2026 on Intel 18A,
  ~192 GB HBM3e, ~5.2 TB/s, 24 integrated 400GbE RoCE ports per
  chip (removes external NICs in cluster configs), ~900 W TDP.
  Unifies Gaudi ASIC with Xe-HPC GPU and silicon-photonics
  interconnects — ambitious, unproven at scale.
- **Arc / consumer:** irrelevant to CIOS training; local inference
  on Arc is a budget option only.

Intel is the weakest data-centre option for CIOS today: smallest
ecosystem, delayed roadmap, modest shipments. Watch Gaudi 4; do not
plan around it.

## Others

- **Google TPU v7 (Ironwood):** real alternative, but tied to Google
  Cloud; no on-prem path. Best when renting TPU capacity for a
  specific large training run.
- **AWS Trainium 2 / Inferentia:** same story — cloud-only, good
  price/performance inside AWS.
- **Cerebras / Etched / Groq:** wafer-scale and inference-specialist
  ASICs; excellent for inference, narrow for general training.
- **Huawei Ascend:** regionally constrained; not a CIOS option.
- **Apple Silicon / Qualcomm Hexagon / AMD XDNA:** on-device
  inference only; relevant to CIOS edge/embedded ambitions, not
  to training.

## What matters for CIOS GPU compute

## Training (Reptilian / Skynet)

1. **Memory per GPU first.** Model + optimiser state must fit; 192 GB
   (MI300X) or 288 GB (B300/MI355X) changes what fits without
   model-parallel complexity. HBM bandwidth is the second number.
2. **Interconnect second.** NVLink / Infinity Fabric bandwidth decides
   multi-GPU scaling; cheap GPUs with slow interconnect are a trap.
3. **Software third.** If the training stack (framework, kernels,
   checkpointing) is not validated on the target, the hardware is
   unusable. Validate on ROCm before committing to AMD.
4. **Availability and price.** CIOS runs on free/cheap compute today
   (Colab T4). Any paid tier should be rented (H100/H200/B200,
   MI300X) rather than bought until funding lands.

## Inference (Telegram bot, local models)

Inference is memory-bandwidth-bound and latency-sensitive: smaller
GPUs, more of them, or inference ASICs win. Local inference on
consumer/workstation GPUs (RTX Pro, Strix Halo) is the right tier
for the cios-model local fallback chain, not data-centre cards.

## Reliability notes

- **Failure modes that matter:** HBM faults, power-delivery/thermal
  throttling at 1.2–1.45 kW TDPs, interconnect link flaps, driver/
  firmware regressions on new releases. Budget for 1–3% node
  attrition and for checkpoint-every-N-minutes on any paid run.
- **ECC and telemetry:** require ECC HBM and vendor telemetry
  (DCGM for NVIDIA, AMD SMI for AMD) on any rented/bought node;
  refuse nodes without them.
- **Vendor lock-in:** CUDA code is the lock-in, not the card. Keep
  CIOS training code portable (PyTorch + Triton where possible) so
  the AMD second source stays real.

## Recommendations

1. **Rent, don't buy.** Stay on free Colab T4 + rented H100/H200/
   MI300X until grant funding lands; revisit purchase when the
   Sentient/goose grants are decided.
2. **Keep NVIDIA primary, AMD second.** Validate the Reptilian
   training stack on ROCm/MI300X once, so AMD is a live fallback
   and a price lever — not a migration project under pressure.
3. **Track Rubin / MI400 availability** for the next refresh cycle
   (2027); do not pre-commit to either.
4. **No Intel data-centre commitment** until Gaudi 4 ships and is
   independently benchmarked.
5. **Local tier:** consumer/workstation GPUs for the local inference
   fallback chain; data-centre cards are not for the dev box.

## Sources

- Aquanode, "Datacenter GPUs in 2026" (Oct 2026); GPUAdvisor
  roadmap 2026–2028; Presenc.ai GPU shipment tracker 2026.
- Vendor pages: NVIDIA Blackwell/Rubin, AMD Instinct MI300/MI400,
  Intel Gaudi — re-check specs before procurement.
