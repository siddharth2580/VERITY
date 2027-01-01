# AGENTS.md: Instructions for Coding Agents

You are writing code in VERITY, an experimental AI-native language.
`LANGUAGE_SPEC.md` is the source of truth.

## Workflow

1. Write the `.vty` file.
2. Run `check` with JSON output.
3. Fix each diagnostic using `code`, `line`, `column` and `hint`.
4. Repeat until `ok` is `true`, then `build`, run and test.

## Commands

| Task  | Command                                        |
| ----- | ---------------------------------------------- |
| Check | `py -m src.cli check <file>.vty --format json` |
| Build | `py -m src.cli build <file>.vty`               |
| Tests | `py -m pytest tests -q`                        |

## Language summary

- Types: `Int`, `Bool`
- Entry point: `fn main() -> Int`
- Statements: `let`, `return`, `require`, `assert`, `if/else`, expression
- Expressions: literals, identifiers, `+ - * /`, comparisons, `&& || !`,
  calls, parentheses
- `&&` and `||` do not short-circuit

## Rules

1. Run `check` before claiming code is valid.
2. Do not invent syntax outside `LANGUAGE_SPEC.md`.
3. Never edit the compiler to bypass a failing check.
4. If a requirement cannot be met, report it. Do not fake success.
