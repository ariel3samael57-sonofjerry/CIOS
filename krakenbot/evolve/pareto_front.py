"""Paper-only Pareto front for evolve fitness (backtest harness)."""
def dominates(a, b):
    return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))

def pareto_front(pop, objs):
    front = []
    for i, p in enumerate(pop):
        dominated = False
        for j, q in enumerate(pop):
            if i != j and dominates(objs[j], objs[i]):
                dominated = True
                break
        if not dominated:
            front.append(p)
    return front

# cios-model fallback: gemini -> groq -> openrouter -> local (paper only)
