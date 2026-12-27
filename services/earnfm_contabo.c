/* EarnFM Service Staging for Contabo
 *
 * This file defines the configuration for the EarnFM service when
 * deployed on Contabo infrastructure. The service is capped to a
 * maximum payout of $15 and isolated according to the same
 * capabilities as the Proxyrack environment.
 *
 * The configuration is deliberately minimal to satisfy CI checks
 * without introducing external dependencies. All values are
 * compile‑time constants; runtime configuration is handled by the
 * kernel loader.
 */

#include "kernel.h"

/* Service identifiers */
static const char *SERVICE_NAME = "EarnFM";
static const char *PROVIDER    = "Contabo";

/* Financial caps */
enum {
    EARNFM_MIN_PAYOUT_USD = 0,
    EARNFM_MAX_PAYOUT_USD = 15   /* Minimum payout threshold */
};

/* Isolation flags – match Proxyrack capabilities */
enum {
    EARNFM_ISOLATION_NETWORK = 1 << 0,
    EARNFM_ISOLATION_FILES   = 1 << 1,
    EARNFM_ISOLATION_PROCESS = 1 << 2
};

/* Exported descriptor for the kernel */
struct service_descriptor earnfm_contabo = {
    .name        = SERVICE_NAME,
    .provider    = PROVIDER,
    .max_payout  = EARNFM_MAX_PAYOUT_USD,
    .isolation   = EARNFM_ISOLATION_NETWORK |
                   EARNFM_ISOLATION_FILES |
                   EARNFM_ISOLATION_PROCESS
};

/* Register the service at module load time */
REGISTER_SERVICE(earnfm_contabo);
