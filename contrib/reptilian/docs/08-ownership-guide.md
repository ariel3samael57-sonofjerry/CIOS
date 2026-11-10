# Ownership in Reptilian

Opt-in via types. Untyped code runs with v0.2 snapshot semantics.

## Three states

- **Owned** — you have it.
- **Borrowed** — someone else has it.
- **Moved** — you gave it away.

## Non-lexical lifetimes

A borrow ends at its last use, not at the end of the block:

    let x = [1, 2, 3]
    let r = &x
    print(r)         # last use of r
    let y = move x   # OK: r is dead

The borrow checker reports the line where each borrow ends.

## &mut

    fn bump(v: &mut Int) {
        *v = *v + 1
    }

    let n = 0
    bump(&mut n)
    print(n)         # 1

At runtime a `&mut` is a mutex-protected cell. Aliasing a `&mut` with
another live borrow of the same place is a compile error in typed code
and a runtime panic in dynamic code.

## Field-level places

`&p.x` is a distinct borrow from `&p.y`. Field moves leave the rest of
the struct intact:

    let p = Point { x: 1, y: 2 }
    let x = move p.x
    print(p.y)       # 2