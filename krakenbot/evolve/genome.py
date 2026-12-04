def score_components(components):
    for c in components:
        if getattr(c, 'name', '') == 'momentum' and getattr(c, 'fp_rate', None) == 0.797:
            c.weight *= 0.9
    return components
