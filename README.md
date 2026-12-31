> **A Product by Siddharth Production** — https://siddharthproduction.vercel.app/

# VERITY

**Truth in code: strict checking, clear errors, no silent failures.**

VERITY is an experimental AI-native programming language and compiler
prototype. It rejects invalid programs early and gives coding agents
structured, machine-readable diagnostics.

## Status

V1 experimental prototype — working end-to-end pipeline:
source (.vty) → lexer → parser → strict type checker → LLVM IR →
native executable → tests.

## Quick start (Windows)

1. Python 3.10+
2. Clang/LLVM via `clang-tool-chain` + `zccache`
3. Commands:
   py -m src.cli check examples/hello.vty --format json
   py -m src.cli check examples/invalid_type.vty --format json
   py -m src.cli build examples/safe_divide.vty
   .\examples\safe_divide.exe
   py -m pytest tests -q
4. Or run `.\demo.ps1` for the full demo.

## Docs

- `LANGUAGE_SPEC.md` — language syntax and types
- `AGENTS.md` — instructions for coding agents
- `docs/architecture.md` — compiler pipeline
- `docs/limits.md` — known limitations

## Out of scope (V1)

Ownership, GC, concurrency, generics, imports, optimizer, WASM,
formal verification.

## Credits

A product by **Siddharth Production**.
Website: https://siddharthproduction.vercel.app/
GitHub: https://github.com/siddharth2580
