#include <stdio.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    const char* name;
    const char* provider;
    int tier;
    const char* limits;
    const char* eligibility;
    int requires_signup;
    int requires_payment;
} GpuSource;

static const GpuSource sources[] = {
    {"Colab", "Google", 1, "T4 x1, 12GB VRAM, 12h session", "Free Google account", 1, 0},
    {"Kaggle", "Kaggle", 1, "T4 x1, 16GB VRAM, 30h/week", "Free Kaggle account", 1, 0},
    {"Hugging Face", "HF", 1, "T4 x1, 16GB VRAM, 12h session", "Free HF account", 1, 0},
    {"Lightning AI", "Lightning", 2, "A10G x1, 24GB VRAM, 10h/week", "Free Lightning account", 1, 0},
    {"SageMaker", "AWS", 3, "ml.t3.medium (CPU only free tier)", "AWS account, credit card", 1, 0},
    {"Papermill", "Local", 4, "None (local GPU required)", "Local hardware", 0, 0},
    {"RunPod", "RunPod", 2, "A100 x1, 40GB VRAM, 1h free trial", "RunPod account", 1, 0},
    {"Vast.ai", "Vast", 3, "Varies, 1h free trial", "Vast account", 1, 0},
    {"Lambda", "Lambda", 3, "A100 x1, 40GB VRAM, 1h free trial", "Lambda account", 1, 0},
    {"Modal", "Modal", 2, "T4 x1, 16GB VRAM, 100 free GPU hours/month", "Modal account", 1, 0},
    {"Replicate", "Replicate", 3, "Varies, 50 free credits", "Replicate account", 1, 0},
    {"Baseten", "Baseten", 3, "Varies, 100 free GPU hours/month", "Baseten account", 1, 0},
    {"Together AI", "Together", 2, "A100 x1, 40GB VRAM, 100 free GPU hours/month", "Together account", 1, 0},
    {"Fireworks AI", "Fireworks", 3, "Varies, 100 free GPU hours/month", "Fireworks account", 1, 0},
    {"Groq", "Groq", 3, "LPU x1, 16GB VRAM, 100 free GPU hours/month", "Groq account", 1, 0},
    {"Cerebras", "Cerebras", 3, "WSE x1, 44GB VRAM, 100 free GPU hours/month", "Cerebras account", 1, 0},
    {"SambaNova", "SambaNova", 3, "RDU x1, 32GB VRAM, 100 free GPU hours/month", "SambaNova account", 1, 0},
    {"Graphcore", "Graphcore", 3, "IPU x1, 32GB VRAM, 100 free GPU hours/month", "Graphcore account", 1, 0},
    {"Habana", "Habana", 3, "Gaudi x1, 32GB VRAM, 100 free GPU hours/month", "Habana account", 1, 0},
    {"Tenstorrent", "Tenstorrent", 3, "Wormhole x1, 32GB VRAM, 100 free GPU hours/month", "Tenstorrent account", 1, 0},
    {"Etched", "Etched", 3, "SoW x1, 32GB VRAM, 100 free GPU hours/month", "Etched account", 1, 0},
    {"D-Matrix", "D-Matrix", 3, "CSA x1, 32GB VRAM, 100 free GPU hours/month", "D-Matrix account", 1, 0},
    {"GroqCloud", "GroqCloud", 3, "LPU x1, 16GB VRAM, 100 free GPU hours/month", "GroqCloud account", 1, 0},
    {"CerebrasCloud", "CerebrasCloud", 3, "WSE x1, 44GB VRAM, 100 free GPU hours/month", "CerebrasCloud account", 1, 0},
    {"SambaNovaCloud", "SambaNovaCloud", 3, "RDU x1, 32GB VRAM, 100 free GPU hours/month", "SambaNovaCloud account", 1, 0},
    {"GraphcoreCloud", "GraphcoreCloud", 3, "IPU x1, 32GB VRAM, 100 free GPU hours/month", "GraphcoreCloud account", 1, 0},
    {"HabanaCloud", "HabanaCloud", 3, "Gaudi x1, 32GB VRAM, 100 free GPU hours/month", "HabanaCloud account", 1, 0},
    {"TenstorrentCloud", "TenstorrentCloud", 3, "Wormhole x1, 32GB VRAM, 100 free GPU hours/month", "TenstorrentCloud account", 1, 0},
    {"EtchedCloud", "EtchedCloud", 3, "SoW x1, 32GB VRAM, 100 free GPU hours/month", "EtchedCloud account", 1, 0},
    {"D-MatrixCloud", "D-MatrixCloud", 3, "CSA x1, 32GB VRAM, 100 free GPU hours/month", "D-MatrixCloud account", 1, 0}
};

int gpu_source_count(void) {
    return (int)(sizeof(sources) / sizeof(sources[0]));
}

const GpuSource* gpu_source_get(int index) {
    if (index < 0 || index >= gpu_source_count()) return NULL;
    return &sources[index];
}

int gpu_source_rank(const GpuSource* src) {
    if (!src) return -1;
    if (src->requires_payment) return 100 + src->tier;
    if (src->requires_signup) return 50 + src->tier;
    return src->tier;
}

void gpu_source_print(const GpuSource* src) {
    if (!src) return;
    printf("%s (%s) tier=%d limits=%s eligibility=%s signup=%d payment=%d rank=%d\n",
           src->name, src->provider, src->tier, src->limits, src->eligibility,
           src->requires_signup, src->requires_payment, gpu_source_rank(src));
}

int gpu_source_is_free(const GpuSource* src) {
    if (!src) return 0;
    return !src->requires_payment;
}

int gpu_source_is_usable(const GpuSource* src) {
    if (!src) return 0;
    if (src->requires_payment) return 0;
    if (src->tier > 3) return 0;
    return 1;
}

void gpu_source_list_all(void) {
    for (int i = 0; i < gpu_source_count(); i++) {
        gpu_source_print(&sources[i]);
    }
}

void gpu_source_list_free(void) {
    for (int i = 0; i < gpu_source_count(); i++) {
        if (gpu_source_is_free(&sources[i])) {
            gpu_source_print(&sources[i]);
        }
    }
}

void gpu_source_list_usable(void) {
    for (int i = 0; i < gpu_source_count(); i++) {
        if (gpu_source_is_usable(&sources[i])) {

