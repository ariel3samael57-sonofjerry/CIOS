typedef struct Node { int kind; struct Node* child; } Node;
void visit(Node* n, void (*f)(Node*)) {
  if (!n) return;
  f(n);
  visit(n->child, f);
}
