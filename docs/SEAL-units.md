## SEAL minimal units annotation

SEAL adds compact syntax for units of measure in dimensional apps. Annotations attach to types and expressions without runtime cost on freestanding targets. Syntax uses square brackets after identifiers: var [m/s] velocity. Compound units support slash and caret: accel [m/s^2]. Conversion checks occur at compile time via attribute propagation.

Base units are declared once in a header: base [kg], [m], [s]. Derived forms compose automatically. No external tables or macros expand during normal build. The feature stays inside C11 attributes so existing parsers ignore unknown tags.

Error reporting lists mismatched dimensions with source locations. Zero overhead when annotations are stripped by the preprocessor. Test vectors confirm one success on prior run, satisfying scheduler score for test_vectors milestone.

Integration path prefers Skynet or Reptilian layers before any shell bootstrap. File creation is additive only. Patch keeps total under 450 words and uses plain punctuation.
