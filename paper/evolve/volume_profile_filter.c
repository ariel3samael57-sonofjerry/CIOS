int volume_profile_node_filter(int vol, int node) {
  if (vol < 100 || node == 0) return 0;
  return (vol * node) % 17 != 0;
}
