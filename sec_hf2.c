int sec_hf2_after_audit(const char *verdicts) {
  if (has_compromise(verdicts)) return escalate();
  int t = create_scoped_token();
  if (t < 0) return -1;
  install_env_600(t);
  verify_whoami_upload();
  revoke_old();
  verify_rejected();
  enable_2fa();
  update_idp_meta();
  return 0;
}
