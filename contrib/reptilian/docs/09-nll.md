# Non-Lexical Lifetimes

## v0.4 approximation

Per-function sweep. `Borrow.last_use_line` updated on each read; a
borrow is "expired" once control passes `last_use_line`.

Problem: both arms of an `if` share the same line budget, so:

    let x = 0
    if c {
        let a = &mut x
    } else {
        let b = &mut x
    }

errored in v0.4 because the two borrows live on "adjacent" lines from
the sweep's point of view.

## v0.5 fix

Liveness is computed per **control-flow path**. Each arm gets its own
line counter. A borrow opened in one arm does not collide with a borrow
opened in a sibling arm.

Implementation: `Liveness` now holds a stack of `ScopeId` values. Each
`if`/`while`/`for`/`fn` body pushes a fresh scope. `touch` and `open`
are scoped; `places_overlap` only compares borrows from a common
ancestor scope.

## Remaining approximations

- Borrows cannot cross loop iterations (conservative; v0.6).
- No region variables (needed for returning borrows; v0.6).