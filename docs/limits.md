# VERITY V1 — Known Limitations

- V1 is an experimental prototype, not a production language.
- Supported types: only `Int` and `Bool`.
- No imports/modules, no generics, no strings, no floats.
- No ownership system, no GC, no concurrency.
- No optimizer passes.
- `require` is checked at runtime (not proven for all inputs).
- Type checker rejects statically-known errors only; runtime `require`
  guards the rest. We do NOT claim full formal verification.
- Incremental check: simple per-file content hash cache only.
  Cross-file dependency invalidation is not implemented.
- WASM/browser backend: not implemented in V1.
- Native backend reused from LLVM/Clang (disclosed).
- Property-based tests: only for selected pure functions; shrinking
  only if the test library supports it.
- Untrusted generated programs are not sandboxed; use timeouts manually.
- A failed `require`/`assert`, or an invalid division, stops the program with exit code 1.
- Tests in `tests/test_run.py` need `pytest` and `llvmlite`.
