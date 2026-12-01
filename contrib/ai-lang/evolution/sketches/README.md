# Sketches from the Drive 1.1.0 tree

These three `.ai` files came from the Drive 1.1.0 `std/` directory
(`feature_observer.ai`, `hardware.ai`, `language_evolution.ai`). They
are **design sketches, not compilable stdlib**: they use syntax the
current compiler does not support (`mod`, `pub`, `prompt x = "..."`,
`infer(...)?`, `list::of`, `enum`, `String@`, paren-less `if`).

They are kept here (not in `src/` or `examples/`) because they sketch
real roadmap features — the feature observer (Part F research input),
hardware profiling (enriched manifests), and language evolution
primitives — and the loop may implement the syntax they need as it
works through the roadmap (L2 multi-stage programming, L6 language
definition DSLs). Do not feed them to `aic` expecting them to compile.
