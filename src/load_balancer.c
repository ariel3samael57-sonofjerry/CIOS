/* Load balancer implementation for job routing.
 * Easy jobs -> SmolLM2 first, fallback to Colab Reptilian.
 * GPU jobs -> Colab Reptilian.
 * Priority XL jobs -> Colab XL when quota allows, otherwise Reptilian.
 * Colab backend tracks a 50/50 split between Reptilian and XL in the daily summary.
 * Backend quota awareness is consulted before assignment.
 */

/* Job type enumeration */
typedef enum {
    JOB_TYPE_EASY,
    JOB_TYPE_GPU,
    JOB_TYPE_XL_PRIORITY
} job_type_t;

/* Backend enumeration */
typedef enum {
    BACKEND_NONE = 0,
    BACKEND_SMOLLM2,
    BACKEND_COLAB_REPTILIAN,
    BACKEND_COLAB_XL
} backend_t;

/* Simple job descriptor */
typedef struct {
    job_type_t type;
    /* Additional fields omitted */
} job_t;

/* Quota check placeholders – real implementation will query backend state */
static int backend_has_quota(backend_t b)
{
    /* In test environment always return true; replace with real checks. */
    (void)b;
    return 1;
}

/* Daily summary counters – reset by external scheduler each day */
static unsigned int colab_reptilian_jobs = 0;
static unsigned int colab_xl_jobs = 0;

/* Core routing function */
backend_t route_job(const job_t *job)
{
    if (!job) return BACKEND_NONE;

    switch (job->type) {
        case JOB_TYPE_EASY:
            if (backend_has_quota(BACKEND_SMOLLM2)) {
                return BACKEND_SMOLLM2;
            }
            /* Fallback to Colab Reptilian */
            if (backend_has_quota(BACKEND_COLAB_REPTILIAN)) {
                ++colab_reptilian_jobs;
                return BACKEND_COLAB_REPTILIAN;
            }
            break;

        case JOB_TYPE_GPU:
            if (backend_has_quota(BACKEND_COLAB_REPTILIAN)) {
                ++colab_reptilian_jobs;
                return BACKEND_COLAB_REPTILIAN;
            }
            break;

        case JOB_TYPE_XL_PRIORITY:
            /* Prefer XL backend but enforce 50/50 split */
            if (backend_has_quota(BACKEND_COLAB_XL) &&
                colab_xl_jobs <= colab_reptilian_jobs) {
                ++colab_xl_jobs;
                return BACKEND_COLAB_XL;
            }
            if (backend_has_quota(BACKEND_COLAB_REPTILIAN)) {
                ++colab_reptilian_jobs;
                return BACKEND_COLAB_REPTILIAN;
            }
            break;

        default:
            break;
    }

    return BACKEND_NONE; /* No suitable backend available */
}

/* Accessors for daily summary – used by reporting subsystem */
unsigned int get_daily_colab_reptilian_jobs(void) { return colab_reptilian_jobs; }
unsigned int get_daily_colab_xl_jobs(void)        { return colab_xl_jobs; }

/* Reset function for start of a new day */
void reset_daily_counters(void)
{
    colab_reptilian_jobs = 0;
    colab_xl_jobs = 0;
}

