# Chrony + NTS Migration Design and Shadow

## Overview
This document outlines the design and implementation of migrating the CIOS kernel's time synchronization from systemd-timesyncd (unauthenticated NTP) to chrony with Network Time Security (NTS) authentication.

## Design
### Source Selection
Chrony will use public NTS servers for time synchronization.

### NTS-KE Reachability Proof
Chrony will verify the reachability of NTS-KE (Key Exchange) endpoints to ensure secure communication.

### Offset/Drift Comparison
Comparison of offset and drift between chrony and systemd-timesyncd over a 48-hour period will be conducted to validate the accuracy of the authenticated time source.

## Shadow
A shadow period of at least 48 hours will be implemented to ensure no clock authority changes occur during this transition.

## Step/Slew Policy
The step/slew policy will align with the Time Core thresholds, with any steps greater than 250ms triggering an alert.

## Rollback Plan
A rollback plan will be in place to revert to systemd-timesyncd if issues arise during the migration.

## Acceptance Criteria
- Design documentation with executed reachability and shadow comparison numbers.
- Migration applied only via a guarded path after shadow proof.
- Time Core verdicts remain nominal throughout the process.

## Conclusion
This design ensures a secure and accurate time synchronization mechanism while minimizing disruption during the transition period.
