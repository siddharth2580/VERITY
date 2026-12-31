# VERITY Architecture (V1)

## Pipeline

source (.vty)
|
v
lexer -> tokens
|
v
parser -> AST
|
v
type checker -> diagnostics (JSON) OR valid AST
|
v
LLVM IR generator -> .ll file
|
v
clang/LLVM backend -> native executable
|
v
run tests -> evidence report

## Components (own code)

- `src/lexer.py` — tokenizer
- `src/parser.py` — recursive-descent parser
- `src/ast_nodes.py` — AST node definitions
- `src/type_checker.py` — strict type + rule checking
- `src/diagnostics.py` — JSON diagnostic format
- `src/llvm_codegen.py` — LLVM IR emission
- `src/cli.py` — `check` / `build` commands

## Reused component (disclosed)

- LLVM/Clang backend — emits machine code from our LLVM IR.
  We do NOT implement our own machine-code backend.

## Failure behavior

- Any parse/type/codegen error => non-zero exit code + JSON diagnostics.
- Never report success if any stage fails.
