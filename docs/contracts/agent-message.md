# Agent message format — Conscious Intelligence Operating System (CIOS)

Status: what the Conscious Intelligence Operating System (CIOS) **0.99.0** kernel actually stores. There is no agent wire protocol in this tree. Do not invent framing, version bytes, or a socket layout from the enum below.

## What exists

`kernel/include/agent.h` defines an internal action enum:

| Value | Name |
|-------|------|
| 0 | `AGENT_NONE` |
| 1 | `AGENT_OBSERVE` |
| 2 | `AGENT_POLICY_DENY_KILL` |
| 3 | `AGENT_EVOLVE_COMMIT` |
| 4 | `AGENT_EVOLVE_STATUS` |

`agent_tick` does not switch on those values. Nothing in this tree serializes them to a file, a packet, or a syscall.

The only message other code can read is the C string from `agent_last_msg()`:

- Buffer length 48 bytes (`kernel/agent.c`).
- `set_msg` copies at most 47 characters and writes a NUL.
- Empty buffer is reported as the literal `(idle)`.

`agent_last_status()` is an `int`, not a framed field:

| Value | When `agent_tick` sets it |
|-------|----------------------------|
| 1 | Policy enforcement is on. Tick returns 0. |
| 0 | Policy enforcement is off, before the function returns `-1`. |
| -1 | Documented on `agent_last_status` as "error". `agent_tick` does not set `-1`. |

With enforcement on, the string is chosen from `learn_hint_agent()` (`kernel/learn.c`):

| Hint | String |
|------|--------|
| 0 | `agent: idle (learn)` |
| 1 | `agent: observe (learn)` |
| other | `agent: aggressive (learn)` |

`learn_hint_agent` returns 2 when the activity weight is above 60, 1 when it is above 25, otherwise 0. If policy is enforcing and the hint would be greater than 1, it is clamped to 1. If policy is enforcing and `policy_check(17)` fails (`SYS_KILL` is denied), the hint becomes 0.

The tick also posts `observe` events and writes the journal line `agent tick` at `JRN_INFO`. Those are the telemetry and journal formats, not an agent envelope. See [telemetry-log.md](telemetry-log.md).

`agent_tick` does not call `evolve_commit`. The comment in the function says it only reports status.

## Not specified in 0.99.0

- An on-wire or on-disk agent message: no magic, no length prefix, no version, no request id, no JSON or protobuf schema.
- A syscall or device that returns `agent_last_msg`. Callers in this tree are inside the kernel.
- A mapping from `enum agent_action` to the status string. The enum is unused by `agent_tick`.
- Authentication, sender identity, or a capability check on the agent string itself.
- What a status of `-1` looks like in the message buffer. The header allows it; this `agent_tick` does not produce it.
