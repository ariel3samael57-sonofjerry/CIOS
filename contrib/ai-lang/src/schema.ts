import * as AST from "./ast";
import { AIError, ErrorCodes } from "./errors";

/**
 * Derive a JSON Schema for a struct used by infer<T>.
 * `structs` is the map of all declared structs so that nested struct
 * references are resolved (not emitted as an unrestricted object).
 * Result fields are rejected: the schema encoding of Result differs from
 * the runtime encoding, so an infer schema must not contain them.
 */
export function deriveJsonSchema(struct: AST.StructDecl, structs: Map<string, AST.StructDecl>): object {
    return {
        type: "object",
        properties: schemaFields(struct, structs, new Set([struct.name])),
        required: struct.fields.map((f) => f.name),
        additionalProperties: false
    };
}

function schemaFields(struct: AST.StructDecl, structs: Map<string, AST.StructDecl>, visiting: Set<string>): Record<string, object> {
    const properties: Record<string, object> = {};
    for (const field of struct.fields) {
        properties[field.name] = typeToSchema(field.type, structs, visiting);
    }
    return properties;
}

function typeToSchema(type: AST.TypeExpr, structs: Map<string, AST.StructDecl>, visiting: Set<string>): object {
    const base = typeToBase(type, structs, visiting);
    if (type.nullable) {
        return { oneOf: [base, { type: "null" }] };
    }
    return base;
}

function unsupported(name: string, suggestion: string): AIError {
    return new AIError(
        ErrorCodes.INFER_SCHEMA_UNSUPPORTED,
        `infer<T> schema cannot express type '${name}'`,
        0, 0,
        "Int, Float, Bool, String, List, Option, or another struct",
        name,
        suggestion
    );
}

function typeToBase(type: AST.TypeExpr, structs: Map<string, AST.StructDecl>, visiting: Set<string>): object {
    switch (type.name) {
        case "Int":
            return { type: "integer" };
        case "Float":
            return { type: "number" };
        case "Bool":
            return { type: "boolean" };
        case "String":
            return { type: "string" };
        case "List":
            if (!type.args[0]) throw unsupported("List", "List needs an element type");
            return {
                type: "array",
                items: typeToSchema(type.args[0], structs, visiting)
            };
        case "Option":
            if (!type.args[0]) throw unsupported("Option", "Option needs an inner type");
            return {
                oneOf: [
                    typeToSchema(type.args[0], structs, visiting),
                    { type: "null" }
                ]
            };
        case "Result":
            throw unsupported("Result<...>", "Remove the Result field — infer schemas cannot express Result");
        case "Unit":
            throw unsupported("()", "Remove the unit-typed field");
        default: {
            const nested = structs.get(type.name);
            if (!nested) throw unsupported(type.name, `Declare struct '${type.name}' in the same module`);
            if (visiting.has(type.name)) {
                throw unsupported(type.name, `Struct '${type.name}' is recursive — infer schemas must be finite`);
            }
            return {
                type: "object",
                properties: schemaFields(nested, structs, new Set([...visiting, type.name])),
                required: nested.fields.map((f) => f.name),
                additionalProperties: false
            };
        }
    }
}
