export interface Program {
    imports: ImportDecl[];
    structs: StructDecl[];
    functions: FnDecl[];
}

export interface ImportDecl {
    path: string[];
}

export interface StructDecl {
    name: string;
    fields: FieldDecl[];
}

export interface FieldDecl {
    name: string;
    type: TypeExpr;
}

export interface FnDecl {
    name: string;
    params: ParamDecl[];
    returnType: TypeExpr;
    effects: string[];
    body: Stmt[];
}

export interface ParamDecl {
    name: string;
    type: TypeExpr;
}

/** Dimension exponents by unit name, e.g. m/s^2 is { m: 1, s: -2 }. Zero exponents are never stored. */
export type Dim = { [unit: string]: number };

export interface TypeExpr {
    name: string;      // "Unit" for the unit type ()
    args: TypeExpr[];
    nullable: boolean;
    /** Dimension annotation, only on Int and Float (`Float[m/s]`); absent means dimensionless. */
    dim?: Dim;
}

export type Stmt =
    | { kind: "let"; name: string; type: TypeExpr; value: Expr }
    | { kind: "var"; name: string; type: TypeExpr; value: Expr }
    | { kind: "assign"; target: Expr; value: Expr }
    | { kind: "return"; value: Expr }
    | { kind: "expr"; value: Expr }
    | { kind: "if"; cond: Expr; then: Stmt[]; else?: Stmt[] }
    | { kind: "while"; cond: Expr; body: Stmt[] }
    | { kind: "for"; variable: string; iterable: Expr; body: Stmt[] };

export type Expr =
    | { kind: "number"; value: string }
    | { kind: "string"; value: string }
    | { kind: "bool"; value: boolean }
    | { kind: "null" }
    | { kind: "unit" }
    | { kind: "ident"; name: string }
    | { kind: "call"; callee: string; args: Arg[] }
    | { kind: "qualified"; path: string[]; args: Arg[] }   // io::println(...)
    | { kind: "member"; object: Expr; name: string }        // g.message
    | { kind: "struct_literal"; name: string; fields: Arg[] } // Point { x: 1, y: 2 }
    | { kind: "list_literal"; elements: Expr[] }               // [1, 2, 3]
    | { kind: "infer"; typeName: string; args: Arg[] }
    | { kind: "binary"; op: string; left: Expr; right: Expr }
    | { kind: "unary"; op: string; operand: Expr }
    | { kind: "ok"; value: Expr }
    | { kind: "err"; value: Expr }
    | { kind: "some"; value: Expr }
    | { kind: "none" };

export interface Arg {
    name?: string;
    value: Expr;
}
