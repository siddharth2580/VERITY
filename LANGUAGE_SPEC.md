# VERITY Language Specification (V1.1)

VERITY is an experimental AI-native language. Its compiler rejects invalid
programs early and returns structured diagnostics that coding agents can act on.

## 1. Basics

| Item            | Rule                       |
| --------------- | -------------------------- |
| File extension  | `.vty`                     |
| Comments        | `// line comment`          |
| Entry point     | `fn main() -> Int`         |
| Top-level items | Function declarations only |

## 2. Types

| Type   | Meaning               |
| ------ | --------------------- |
| `Int`  | 64-bit signed integer |
| `Bool` | `true` / `false`      |

## 3. Functions

```
fn name(param: Type, ...) -> Type {
    <statements>
}
```

The last statement of a function must be `return`.

## 4. Statements

| Statement                | Purpose                     |
| ------------------------ | --------------------------- |
| `let name: Type = expr;` | Declare a variable          |
| `return expr;`           | Return a value              |
| `require cond;`          | Runtime precondition        |
| `assert cond;`           | Runtime assertion           |
| `if cond { } else { }`   | Branch (`else` is optional) |
| `expr;`                  | Expression statement        |

## 5. Expressions

| Kind       | Operators   | Operands -> Result |
| ---------- | ----------- | ------------------ |
| Arithmetic | `+ - * /`   | Int -> Int         |
| Ordering   | `< <= > >=` | Int -> Bool        |
| Equality   | `== !=`     | same type -> Bool  |
| Logical    | `&& \|\| !` | Bool -> Bool       |
| Negation   | `-`         | Int -> Int         |

Also: integer and boolean literals, identifiers, calls `f(a, b)` and
parentheses. `&&` and `||` evaluate **both** sides (no short-circuit).

## 6. Safety rules

- Type mismatches and unknown names are rejected at compile time.
- `require` and `assert` are checked at runtime.
- A failed check, division by zero, or overflowing division stops the
  program with exit code 1.
- `+ - *` overflow is not checked.

## 7. Diagnostics

Output of `check --format json`:

```json
{
  "ok": false,
  "diagnostics": [
    {
      "code": "E_TYPE_MISMATCH",
      "severity": "error",
      "file": "demo.vty",
      "line": 4,
      "column": 18,
      "message": "Expected Int but got Bool",
      "hint": "Check the expression assigned to `count`."
    }
  ]
}
```

## 8. Out of scope (V1)

Ownership, GC, concurrency, generics, modules/imports, optimizer,
package manager, WASM backend, formal verification.

## 9. Example

```
fn safe_divide(a: Int, b: Int) -> Int {
    require b != 0;
    return a / b;
}

fn main() -> Int {
    let answer: Int = safe_divide(20, 4);
    assert answer == 5;
    return answer;
}
```
