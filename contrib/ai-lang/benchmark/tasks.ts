export interface TestCase {
    args: unknown[];
    expected: unknown;
}

export interface Task {
    id: string;
    description: string;
    /** Required function signature, per language. */
    signature: { ai: string; ts: string };
    /** Hidden behavioral tests. Never shown to the model up front. */
    tests: TestCase[];
}

export const TASKS: Task[] = [
    {
        id: "majority",
        description:
            "Write a function that returns true if at least two of the three booleans are true, and false otherwise.",
        signature: {
            ai: "fn solve(a: Bool, b: Bool, c: Bool) -> Bool",
            ts: "export function solve(a: boolean, b: boolean, c: boolean): boolean",
        },
        tests: [
            { args: [true, true, true], expected: true },
            { args: [true, true, false], expected: true },
            { args: [true, false, true], expected: true },
            { args: [false, true, true], expected: true },
            { args: [true, false, false], expected: false },
            { args: [false, false, false], expected: false },
        ],
    },
    {
        id: "is_even",
        description:
            "Write a function that returns true if the integer n is even, false if it is odd. n is a non-negative integer.",
        signature: {
            ai: "fn solve(n: Int) -> Bool",
            ts: "export function solve(n: number): boolean",
        },
        tests: [
            { args: [0], expected: true },
            { args: [1], expected: false },
            { args: [2], expected: true },
            { args: [7], expected: false },
            { args: [1000], expected: true },
            { args: [12345], expected: false },
        ],
    },
    {
        id: "collatz_steps",
        description:
            "Write a function that returns the number of Collatz steps needed to reduce n to 1. " +
            "One step: if the current value is even, halve it; if odd, replace it with 3 * value + 1. " +
            "n is a positive integer (n >= 1); solve(1) is 0.",
        signature: {
            ai: "fn solve(n: Int) -> Int",
            ts: "export function solve(n: number): number",
        },
        tests: [
            { args: [1], expected: 0 },
            { args: [6], expected: 8 },
            { args: [7], expected: 16 },
            { args: [27], expected: 111 },
            { args: [97], expected: 118 },
        ],
    },
    {
        id: "power",
        description:
            "Write a function that computes 2 raised to the power n (n is a non-negative integer).",
        signature: {
            ai: "fn solve(n: Int) -> Int",
            ts: "export function solve(n: number): number",
        },
        tests: [
            { args: [0], expected: 1 },
            { args: [1], expected: 2 },
            { args: [5], expected: 32 },
            { args: [10], expected: 1024 },
            { args: [16], expected: 65536 },
        ],
    },
    {
        id: "multiply",
        description:
            "Write a function that computes a * b for non-negative integers a and b.",
        signature: {
            ai: "fn solve(a: Int, b: Int) -> Int",
            ts: "export function solve(a: number, b: number): number",
        },
        tests: [
            { args: [0, 5], expected: 0 },
            { args: [3, 4], expected: 12 },
            { args: [7, 7], expected: 49 },
            { args: [0, 0], expected: 0 },
            { args: [123, 45], expected: 5535 },
        ],
    },
    {
        id: "make_point",
        description:
            "Write a function that takes two integers x and y and returns a point object with fields x and y set to those values.",
        signature: {
            ai: "struct Point {\n    x: Int,\n    y: Int,\n}\n\nfn solve(x: Int, y: Int) -> Point",
            ts: "export function solve(x: number, y: number): { x: number; y: number }",
        },
        tests: [
            { args: [3, 4], expected: { x: 3, y: 4 } },
            { args: [0, 0], expected: { x: 0, y: 0 } },
            { args: [-1, 5], expected: { x: -1, y: 5 } },
        ],
    },
];
