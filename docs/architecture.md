# VERITY Architecture (V1.1)

## Pipeline

```mermaid
flowchart TD
    A[Source .vty] --> B[Lexer]
    B --> C[Parser: AST]
    C --> D[Type checker]
    D -->|errors| E[Diagnostics: text or JSON]
    D -->|valid, build command| F[LLVM IR generator]
    F --> G[Clang/LLVM]
    G --> H[Native executable]
```

## Components (own code)

| File | Responsibility |
|---|---|
| `src/lexer.py` | Tokenizer |
| `src/parser.py` | Recursive-descent parser |
| `src/ast_nodes.py` | AST node definitions |
| `src/type_checker.py` | Static type and name checks |
| `src/diagnostics.py` | Diagnostic format |
| `src/llvm_codegen.py` | LLVM IR generation and runtime guards |
| `src/cli.py` | `check` and `build` commands, per-file check cache |

## Reused component

LLVM/Clang turns our LLVM IR into machine code. VERITY does not
implement its own machine-code backend.

## Failure behavior

- Lex, parse or type errors: non-zero exit code with diagnostics
  (JSON with `check --format json`).
- Clang failure during `build`: non-zero exit code with Clang's message.
- Runtime failure (`require`, `assert`, invalid division): the program
  stops with exit code 1.

## Testing

Tests are run separately with `py -m pytest tests -q`. The compiler does
not generate an evidence report yet.
