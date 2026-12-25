# SATSEAL Bitcoin Protocol Proposal

## Introduction

This document evaluates two versions of RGB for use in the SATSEAL project: RGB v0.11.1 and RGB v0.12 (zk-AluVM).

## Evaluation Criteria

1. **Compatibility**
2. **Wallet/Lightning Support**
3. **Seal Compile-Target Feasibility (AluVM)**
4. **Security Notices**
5. **Migration/Re-Issuance Cost**

## RGB v0.11.1

### Compatibility
RGB v0.11.1 is compatible with existing Lightning tools.

### Wallet/Lightning Support
Good support for Lightning wallets.

### Seal Compile-Target Feasibility (AluVM)
Not feasible due to lack of AluVM support.

### Security Notices
No known security issues.

### Migration/Re-Issuance Cost
Low cost for migration.

## RGB v0.12 (zk-AluVM)

### Compatibility
RGB v0.12 is compatible with existing Lightning tools but requires zk-AluVM.

### Wallet/Lightning Support
Limited support for Lightning wallets.

### Seal Compile-Target Feasibility (AluVM)
Feasible with zk-AluVM.

### Security Notices
Potential security risks associated with zk-AluVM.

### Migration/Re-Issuance Cost
High cost for migration.

## Recommendation

**Recommendation:** Use RGB v0.11.1 for SATSEAL contracts.

**Reasoning:**
- **Compatibility:** Both versions are compatible.
- **Wallet/Lightning Support:** RGB v0.11.1 has better wallet support.
- **Seal Compile-Target Feasibility (AluVM):** RGB v0.12 requires zk-AluVM which is not feasible.
- **Security Notices:** RGB v0.12 has potential security risks.
- **Migration/Re-Issuance Cost:** RGB v0.11.1 has lower migration costs.

---

**Note:** This proposal is subject to further review and may be updated based on additional findings.
