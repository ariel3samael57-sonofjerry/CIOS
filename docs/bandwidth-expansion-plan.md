## Bandwidth Income Server Expansion Plan

### Objective

Scale Proxyrack bandwidth sales using cost-efficient VPS nodes. Goal: maximize profit per GB while maintaining IP reputation and device limits.

### Cost Model

| Provider | Monthly Cost | Data Cap | Cost/GB |
|----------|-------------|----------|---------|
| Contabo | $5.00 | 20 TB | $0.00025 |
| Hetzner | $4.00 | 20 TB | $0.00020 |
| Kamatera | $6.00 | 10 TB | $0.00060 |

Assume DC resale rate: $0.001/GB.

### Break-Even Analysis

Break-even GB/day = (Monthly Cost / 30) / (Resale Rate - Cost/GB)

| Provider | Daily Cost | Net Margin/GB | Break-Even GB/day |
|----------|-----------|---------------|-------------------|
| Contabo | $0.167 | $0.00075 | 222 GB |
| Hetzner | $0.133 | $0.00080 | 167 GB |
| Kamatera | $0.200 | $0.00040 | 500 GB |

### Trigger Thresholds

Add Server #2 when:
- Server #1 sustains >80% of break-even for 7 consecutive days
- IP reputation score > 70/100
- No abuse reports in last 14 days

Add Server #3 when:
- Server #2 sustains >80% of break-even for 7 consecutive days
- Total device count < 450 (Proxyrack limit 500)
- Regional demand saturation < 90%

### Risk Mitigation

1. IP Reputation: Rotate exit IPs monthly; monitor via Spamhaus and AbuseIPDB
2. Device Limits: Track active sessions; cap at 450 to avoid Proxyrack suspension
3. Abuse Risk: Implement rate limiting (100 req/min per IP); block known malicious ASNs
4. Isolation: Use Contabo staging template for new nodes; separate VLANs per provider

### Approval Gate

No spending without:
- Adam explicit approval
- Measured earnings from first node > break-even for 14 days
- Evidence file: `evidence/bandwidth-node-1-earnings.csv`

### Next Steps

1. Deploy Server #1 (Hetzner, lowest break-even)
2. Monitor for 14 days
3. Collect earnings data
4. Present to Adam for Server #2 approval
