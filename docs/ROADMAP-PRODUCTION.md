# Production roadmap — Conscious Intelligence Operating System (CIOS)

This note shipped with the Conscious Intelligence Operating System (CIOS) source.

Informed by LDOS (Learning-Directed OS), PerOS adaptive kernels, OSDev graphics
stack layers, Wayland separation of compositor vs WM, and agent ORPA loops
(Observe → Reflect → Plan → Act) with policy gates.

## Design principles

1. **Observe before adapt** — feature collection is first-class (Kernel MLOps).
2. **Hybrid rules + learned hints** — never pure ML in the hot path without guardrails.
3. **Policy gates every act** — agent proposes; policy/human may refuse (Operon/ORPA).
4. **Compositor ≠ WM ≠ apps** — damage IPC path already points this way; keep separation.
5. **Evolve is staged** — A/B slots + journal + services before autonomous code push.

## Layer model (production target)

```
Apps / Agents
    ↓ intent + damage + syscalls
Desktop shell (WM policy, session)
    ↓
Compositor (buffers, input route, damage)
    ↓
Kernel: VFS · proc · net · policy · observe · journal · learn
    ↓
HAL (x86_64 · aarch64 · riscv64)
```

## Maturity stages

| Stage | Name | Exit criteria |
|-------|------|----------------|
| **0–1** | Bootstrap | Boot, PMM, VFS, shell, FB GUI (done) |
| **2** | Process OS | fork/exec/wait, pipes, per-proc fd/cwd (mostly done) |
| **3** | Session OS | init, services, journal, Control plane (done through S) |
| **4** | Telemetry OS | feature ring, online scores, adaptive hints (**Phase T**) |
| **5** | Desktop OS | exclusive FB owner, client buffers, input focus model |
| **6** | Network OS | TCP, sockets API, DNS cache, TLS optional |
| **7** | Storage OS | durable FS, page cache, sync journal |
| **8** | Adaptive OS | learned sched/IO hints with offline train + safe deploy |
| **9** | Production | multi-user, ACLs, package signing, CI on 3 arches |

## Phase map (forward)

### Phase T — Telemetry & Learn (0.64)  ← now
- Feature samples: free mem, ticks, syscall rate, observe density
- Online weights for hints (sched quantum, agent aggressiveness)
- Shell: `telemetry`, `learn`, `adapt`
- Journal + observe integration

### Phase U — Userspace display server
- Compositor owns FB exclusively; clients get shm/damage only
- Input routed by focus; kernel stops painting desktop by default

### Phase V — Network completeness
- TCP subset, BSD-ish sockets, `wget`-style fetch for evolve packages

### Phase W (done 0.67) — Durable world
- Journal flush to AIFS/diskfs; service unit files; crash recovery

### Phase X — Learned policies
- Offline training hooks export telemetry; import weight blobs via evolve
- Guardrails: policy deny-list always wins over learned hint

### Phase Y — Multi-user & security
- UIDs, capability bits, signed packages, secure evolve

### Phase Z — Product polish
- Installer ISO, docs, automated QEMU CI matrix, accessibility basics

## Self-learning loop (CIOS)

```
telemetry_sample → feature vector
       ↓
learn_update (online EMA / bandit)
       ↓
adapt_hint → agent / sched / policy aggressiveness
       ↓
observe + journal (audit)
       ↓
optional evolve_commit of weight blob (human or policy gated)
```

## What "production" means for CIOS

Not Linux parity. Production CIOS means:
- Boots reliably on QEMU + 1 real board class
- GUI session survives hours without panic
- Network package install + rollback via A/B slots
- Agent actions always auditable and deniable
- Telemetry-driven hints improve measurable metrics (latency, mem pressure)

### Phase AA — SHM buffers + TCP listen (0.71)
- Named client buffers for compositor blit
- Passive TCP open
