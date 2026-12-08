export class AIError extends Error {
    constructor(
        public code: string,
        public message: string,
        public line: number = 0,
        public column: number = 0,
        public expected: string = "",
        public found: string = "",
        public suggestion: string = ""
    ) {
        super(message);
        this.name = "AIError";
    }

    toJSON() {
        return {
            code: this.code,
            message: this.message,
            location: { line: this.line, column: this.column },
            expected: this.expected,
            found: this.found,
            suggestion: this.suggestion
        };
    }
}

export const ErrorCodes = {
    UNEXPECTED_TOKEN: "AI0001",
    UNTERMINATED_STRING: "AI0002",
    INVALID_NUMBER: "AI0003",
    EXPECTED_TYPE: "AI0010",
    NULLABLE_WITHOUT_MARK: "AI0011",
    INVALID_ASSIGNMENT_TARGET: "AI0012",
    SYMBOLIC_LOGICAL: "AI0013",
    INFER_TARGET_NOT_STRUCT: "AI0020",
    INFER_MISSING_EFFECT: "AI0021",
    UNKNOWN_EFFECT: "AI0022",
    UNKNOWN_STDLIB_FUNCTION: "AI0023",
    LITERAL_TARGET_NOT_STRUCT: "AI0024",
    IO_MISSING_EFFECT: "AI0025",
    INFER_SCHEMA_UNSUPPORTED: "AI0026",
    INVALID_MAIN: "AI0027",
    TYPECHECK_FAILED: "AI0030",
    FOR_NOT_ITERABLE: "AI0031",
    TYPE_MISMATCH: "AI0032",
    MODULE_NOT_FOUND: "AI0033",
    DUPLICATE_DEFINITION: "AI0034",
    INVALID_DIMENSION: "AI0035",
    INTERNAL: "AI0099"
} as const;
