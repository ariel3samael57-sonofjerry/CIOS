/* static call-graph extractor (paper only) */
struct call_node { const char *name; struct call_node *next; };
static struct call_node *head;
void cg_add(const char *name) {
  static struct call_node nodes[64];
  static int idx;
  if (idx >= 64) return;
  nodes[idx].name = name;
  nodes[idx].next = head;
  head = &nodes[idx++];
}
struct call_node *cg_get(void) { return head; }
