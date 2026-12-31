# AGENTS.md — Instructions for Coding Agents

You are working on VERITY, an experimental AI-native language.
Follow these rules strictly.

## Language

- File extension: `.vty`
- Types: `Int`, `Bool`
- Only top-level functions: `fn name(a: Int) -> Int { ... }`
- Entry point: `fn main() -> Int`
- Allowed statements: `let`, `return`, `require`, `assert`, `if/else`
- Allowed expressions: int/bool literals, identifiers, `+ - * /`,
  comparisons, `&& || !`, function calls, parentheses

## Commands

- Check: `py -m src.cli check <file>.vty --format json`
- Build: `py -m src.cli build <file>.vty`
- Tests: `py -m pytest tests -q`

## Rules for you (agent)

1. Always run `check` before claiming code is valid.
2. Read JSON diagnostics: use `code`, `line`, `column`, `hint`.
3. Do not invent syntax outside LANGUAGE_SPEC.md.
4. Never edit the compiler to bypass a failing check.
5. If a rule cannot be satisfied, report it — do not fake success.

## Diagnostic JSON shape

{"ok": false, "diagnostics": [{"code": "...", "severity": "error",
"file": "...", "line": 0, "column": 0, "message": "...", "hint": "..."}]}
