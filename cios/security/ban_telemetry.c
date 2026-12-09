void log_ban_hit(const char *src, const char *range, int tier, int port, const char *action) {
  /* write ts,src,range,tier,port,action to /root/cios/security/ban-hits.jsonl */
  (void)src; (void)range; (void)tier; (void)port; (void)action;
}
