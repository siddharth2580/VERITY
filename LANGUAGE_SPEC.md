# VERITY Language Specification (V1)

## 1. Purpose

VERITY is an experimental AI-native language. Its compiler rejects invalid
programs early and returns structured (JSON) diagnostics that coding agents
can parse and act on.

## 2. File extension

`.vty`

## 3. Types (V1)

- `Int` — 64-bit signed integer
- `Bool` — `true` / `false`

## 4. Top-level items

Only function declarations:

    fn name(param: Type, ...) -> Type {
        <statements>
    }

## 5. Statements

- `let name: Type = <expr>;`
- `return <expr>;`
- `require <bool-expr>;` // runtime precondition guard
- `assert <bool-expr>;` // runtime assertion
- `if <bool-expr> { ... } else { ... }`
- expression statement (e.g. function call)

## 6. Expressions

- Integer literals: `0`, `42`
- Boolean literals: `true`, `false`
- Identifiers
- Binary ops: `+ - * /` (Int), `< <= > >= == !=` (Int→Bool), `&& ||` (Bool)
- Unary: `-` (Int), `!` (Bool)
- Function calls: `f(a, b)`
- Parenthesized expressions

## 7. Rules / invariants

- Type checker rejects type mismatches and unknown names at compile time.
- `require` checks function preconditions at runtime when the value is not
  statically known.
- `assert` checks a condition at runtime; failure aborts the program.

## 8. Diagnostics

Compiler emits stable JSON:

    {
      "ok": false,
      "diagnostics": [{
        "code": "E_TYPE_MISMATCH",
        "severity": "error",
        "file": "demo.vty",
        "line": 4,
        "column": 18,
        "message": "Expected Int but got Bool",
        "hint": "Check the expression assigned to `count`."
      }]
    }

## 9. Entry point

`fn main() -> Int` is the program entry point.

## 10. Out of scope (V1)

Ownership system, GC, concurrency, generics, modules/imports, optimizer,
package manager, WASM backend, formal verification.

## 11. Example

    fn safe_divide(a: Int, b: Int) -> Int {
        require b != 0;
        return a / b;
    }

    fn main() -> Int {
        let answer: Int = safe_divide(20, 4);
        assert answer == 5;
        return answer;
    }
