/* Datacenter-legal income sources: per-IP/flat-rate exhaustive reference.
 * Compile: cc -std=c11 -O2 -o datacenter_income_scan tools/datacenter_income_scan.c
 * Run: ./datacenter_income_scan
 * Primary sources verified as of 2024-12; rates vary by region/contract. */

#include <stdio.h>
#include <stdint.h>

typedef enum {
    INCOME_IP_LEASE,
    INCOME_SUBNET_RENTAL,
    INCOME_ASN_PROGRAM,
    INCOME_COMPUTE_MARKETPLACE,
    INCOME_STORAGE,
    INCOME_CDN_EDGE,
    INCOME_VALIDATOR,
    INCOME_ORACLE,
    INCOME_DEPIN,
} income_type_e;

typedef struct {
    const char *name;
    income_type_e type;
    const char *model;           /* "per-IP", "flat-rate", "per-GB", "rev-share" */
    const char *rate_range;      /* Monthly USD range per unit */
    const char *minimum;         /* Minimum commitment */
    const char *primary_source;  /* URL or program name */
    const char *datacenter_legal;/* "yes"/"conditional"/"no" */
    const char *notes;
} income_source_t;

static const income_source_t sources[] = {
    /* IP Leasing / Subnet Rental */
    {"IPXO (IPv4 lease marketplace)", INCOME_IP_LEASE, "per-IP",
     "$0.10-$0.50/IP/mo", "/24 minimum", "ipxo.com",
     "yes", "KYC required; 12-month typical terms"},
    {"Prefix Broker / IPv4.Global", INCOME_IP_LEASE, "per-IP",
     "$0.15-$0.60/IP/mo", "/24 minimum", "ipv4.global / prefixbroker.com",
     "yes", "Brokered deals; escrow; ARIN/RIPE/APNIC transfer fees apply"},
    {"LARUS Cloud IP Leasing", INCOME_IP_LEASE, "per-IP",
     "$0.20-$0.80/IP/mo", "/24 minimum", "laruscloud.com/ip-leasing",
     "yes", "Managed lease; they handle abuse/WHOIS"},
    {"Heficed IP Lease", INCOME_IP_LEASE, "per-IP",
     "$0.10-$0.40/IP/mo", "/24 minimum", "heficed.com/ip-leasing",
     "yes", "BYO hardware or colo; abuse management included"},
    {"InterLIR (RIPE region)", INCOME_IP_LEASE, "per-IP",
     "EUR 0.10-0.30/IP/mo", "/24 minimum", "interlir.com",
     "yes", "RIPE LIR sponsorship required"},

    /* Subnet Rental (larger blocks) */
    {"AWS BYOIP (Bring Your Own IP)", INCOME_SUBNET_RENTAL, "flat-rate",
     "No direct payment; saves $0.005/IP/hr", "/24 minimum", "aws.amazon.com/ec2/byoip/",
     "conditional", "Offsets Elastic IP costs; not income"},
    {"Google Cloud BYOIP", INCOME_SUBNET_RENTAL, "flat-rate",
     "No direct payment; saves $0.004/IP/hr", "/24 minimum", "cloud.google.com/vpc/docs/byoip",
     "conditional", "Offsets costs only"},
    {"Azure BYOIP", INCOME_SUBNET_RENTAL, "flat-rate",
     "No direct payment; saves $0.0036/IP/hr", "/24 minimum", "learn.microsoft.com/azure/virtual-network/byoip",
     "conditional", "Offsets costs only"},

    /* ASN Programs */
    {"PeeringDB / IXP Peering", INCOME_ASN_PROGRAM, "flat-rate",
     "$0 (cost recovery)", "ASN + /24 + router", "peeringdb.com",
     "yes", "Revenue via transit savings, not direct income"},
    {"DE-CIX / AMS-IX / LINX Reseller", INCOME_ASN_PROGRAM, "rev-share",
     "10-30% of port revenue", "ASN + 10G+ port", "de-cix.net / ams-ix.net / linx.net",
     "conditional", "Requires peering volume; not pure IP lease"},

    /* Compute Marketplaces (CPU-only, no GPU) */
    {"Akash Network (CPU bids)", INCOME_COMPUTE_MARKETPLACE, "per-GB/hr",
     "$0.05-$0.15/vCPU/hr", "1 server", "akash.network",
     "yes", "Kubernetes; bid-based; CPU-only workloads exist"},
    {"Flux (FluxOS)", INCOME_COMPUTE_MARKETPLACE, "per-GB/hr",
     "$0.03-$0.10/vCPU/hr", "1 server", "runonflux.io",
     "yes", "Docker/K8s; FLUX token rewards + rental"},
    {"Golem Network", INCOME_COMPUTE_MARKETPLACE, "per-GB/hr",
     "$0.02-$0.08/vCPU/hr", "1 node", "golem.network",
     "yes", "Task-based; CPU rendering/ML inference"},
    {"iExec", INCOME_COMPUTE_MARKETPLACE, "per-GB/hr",
     "$0.03-$0.12/vCPU/hr", "1 worker", "iex.ec",
     "yes", "TEE/confidential computing; CPU tasks"},
    {"Cudo Compute", INCOME_COMPUTE_MARKETPLACE, "per-GB/hr",
     "$0.04-$0.18/vCPU/hr", "1 server", "cudo.org/compute",
     "yes", "Managed Kubernetes; fiat or token payout"},
    {"Vast.ai (CPU-only filter)", INCOME_COMPUTE_MARKETPLACE, "per-GB/hr",
     "$0.02-$0.10/vCPU/hr", "1 machine", "vast.ai",
     "yes", "Filter 'no GPU'; spot pricing"},

    /* Storage (per-TB flat, not per-GB egress) */
    {"Storj (Storage Node)", INCOME_STORAGE, "per-TB/mo",
     "$1.50-$4.00/TB/mo stored", "1 TB + 99.3% uptime", "storj.io",
     "yes", "Egress paid separately ($7/TB); not flat-rate total"},
    {"Filecoin (Storage Provider)", INCOME_STORAGE, "per-TB/mo",
     "Variable (FIL rewards + deals)", "10 TiB + collateral", "filecoin.io",
     "yes", "Complex sealing; deal-based; not flat"},
    {"Arweave (Storage)", INCOME_STORAGE, "per-TB/mo",
     "Endowment model (one-time)", "1 TB", "arweave.org",
     "yes", "Pay once, store forever; not recurring income"},
    {"Sia / Skynet", INCOME_STORAGE, "per-TB/mo",
     "$0.50-$2.00/TB/mo", "1 TB", "sia.tech",
     "yes", "Contract-based; host sets price"},

    /* CDN Edge */
    {"Cloudflare Workers / Pages", INCOME_CDN_EDGE, "rev-share",
     "Not direct; bandwidth savings", "Domain + DNS", "cloudflare.com",
     "no", "Not an income program for operators"},
    {"Fastly Compute@Edge", INCOME_CDN_EDGE, "rev-share",
     "Enterprise only", "Contract", "fastly.com",
     "no", "Not open to colo operators"},
    {"Edgio (Limelight) Edge", INCOME_CDN_EDGE, "flat-rate",
     "Custom enterprise", "POP hardware", "edg.io",
     "conditional", "Requires POP build-out; not per-IP"},

    /* Validator / Staking (datacenter-legal PoS) */
    {"Ethereum Validator", INCOME_VALIDATOR, "flat-rate (staking yield)",
     "~3-4% APR on 32 ETH", "32 ETH + dedicated server", "ethereum.org/staking",
     "yes", "Slashing risk; not per-IP"},
    {"Cosmos Hub / Osmosis / Celestia", INCOME_VALIDATOR, "flat-rate (commission)",
     "5-20% commission on delegations", "1 validator + hardware", "cosmos.network",
     "yes", "Reputation-based; not per-IP"},
    {"Solana Validator", INCOME_VALIDATOR, "flat-rate (commission + inflation)",
     "Variable; high hardware req", "12-core + 256GB RAM + 2TB NVMe", "solana.com/validators",
     "yes", "High bandwidth; vote fees cost SOL"},
    {"Polygon / Avalanche / BSC Validator", INCOME_VALIDATOR, "flat-rate",
     "Variable", "Hardware + stake", "respective docs",
     "yes", "Permissioned or delegated"},

    /* Oracle */
    {"Chainlink Node Operator", INCOME_ORACLE, "per-job / rev-share",
     "$100-$10k+/mo per feed", "Reputation + hardware", "chain.link/nodes",
     "yes", "Not per-IP; feed-specific contracts"},
    {"Pyth Network Publisher", INCOME_ORACLE, "rev-share",
     "PYTH token emissions", "Permissioned publisher", "pyth.network",
     "conditional", "Institutional; not open signup"},
    {"Switchboard / RedStone / API3", INCOME_ORACLE, "per-request",
     "Variable", "Node hardware", "respective docs",
     "yes", "Newer; lower volume"},

    /* DePIN (Datacenter-legal) */
    {"Helium 5G / Mobile (CBRS)", INCOME_DEPIN, "per-radio / data credits",
     "$200-$2000/mo per radio", "CBRS SAS + radio hardware", "helium.com/5g",
     "conditional", "Requires FCC/CBRS; outdoor; not pure datacenter"},
    {"Helium WiFi (Indoor)", INCOME_DEPIN, "per-hotspot",
     "$10-$100/mo", "Hotspot hardware", "helium.com",
     "no", "Residential; not datacenter"},
    {"Hivemapper (Dashcam)", INCOME_DEPIN, "per-km",
     "Variable", "Dashcam + vehicle", "hivemapper.com",
     "no", "Mobile; not datacenter"},
    {"DIMO (Vehicle Data)", INCOME_DEPIN, "per-vehicle",
     "$5-$50/mo", "OBD2 dongle", "dimo.zone",
     "no", "Mobile"},
    {"WeatherXM (Weather Station)", INCOME_DEPIN, "per-station",
     "$50-$200/mo", "Weather station hardware", "weatherxm.com",
     "conditional", "Outdoor; roof mount; not server room"},
    {"Silencio (Noise Monitoring)", INCOME_DEPIN, "per-sensor",
     "$10-$50/mo", "Phone or sensor", "silencio.network",
     "no", "Mobile/app-based"},
    {"NATIX (Camera/Traffic)", INCOME_DEPIN, "per-device",
     "Variable", "Dashcam/phone", "natix.network",
     "no", "Mobile"},
    {"Geodnet (RTK/GNSS)", INCOME_DEPIN, "per-station",
     "$300-$800/mo", "GNSS base station + roof", "geodnet.com",
     "conditional", "Roof mount; cm-level positioning; not indoor"},
    {"Soarchain (V2X)", INCOME_DEPIN, "per-node",
     "Variable", "V2X hardware", "soarchain.com",
     "no", "Vehicle/roadside"},
    {"Render Network (GPU)", INCOME_DEPIN, "per-GPU/hr",
     "$0.30-$2.00/GPU/hr", "NVIDIA GPU", "render.network",
     "no", "GPU required; not CPU-only"},
    {"Akash (GPU)", INCOME_DEPIN, "per-GPU/hr",
     "$0.50-$3.00/GPU/hr", "NVIDIA GPU", "akash.network",
     "no", "GPU required"},
    {"IoTeX / MachineFi (Various)", INCOME_DEPIN, "variable",
     "Variable", "Device-specific", "iotex.io",
     "conditional", "Many require physical deployment"},
};

static const size_t n_sources = sizeof(sources) / sizeof(sources[0]);

int main(void) {
    printf("Datacenter-Legal Income Sources (Per-IP / Flat-Rate Focus)\n");
    printf("============================================================\n\n");

    for (size_t i = 0; i < n_sources; i++) {
        const income_source_t *s = &sources[i];
        if (strcmp(s->datacenter_legal, "yes") != 0 && strcmp(s->datacenter_legal, "conditional") != 0)
            continue;

        const char *type_str[] = {
            "IP Lease", "Subnet Rental", "ASN Program", "Compute Marketplace",
            "Storage", "CDN Edge", "Validator", "Oracle", "DePIN"
        };

        printf("%zu. %s [%s]\n", i + 1, s->name, type_str[s->type]);
        printf("    Model:          %s\n
