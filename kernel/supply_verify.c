int supply_verify(const char *path, const char *exp_sha, int safetensors_only) {
  if (safetensors_only && !ends_with(path, ".safetensors")) return 0;
  if (sha256_file(path) != exp_sha) return 0;
  if (scan_template(path)) return 0;
  return 1;
}
