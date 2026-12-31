# TypeScript and TSX coding standard

Apply these rules only to TypeScript and TSX files. The IDs refer to SonarQube
TypeScript diagnostics. Use the project's existing checks and honor stricter limits.

## Control flow and APIs

- **S3776 — Cognitive complexity.** Keep each function's cognitive complexity at or
  below 15. Use guard clauses to handle exceptional cases early. Extract cohesive
  operations with clear names when a function mixes responsibilities.
- **S3358 — Nested ternaries.** Replace nested conditional expressions with explicit
  branches or a named helper. In TSX, compute the result before rendering or use
  early returns where hook ordering permits.
- **S7503 — Async functions.** Omit `async` when a function has no `await` and removal
  preserves its contract. Check both return values and failures. A synchronous throw
  inside an async function becomes a rejected promise. Never add a dummy `await`.
- **S7773 — Numeric globals.** Prefer `Number.parseInt`, `Number.parseFloat` and
  `Number.NaN` over their global equivalents. Preserve the intended radix. Check
  coercion before replacing global `isNaN` or `isFinite` with `Number` methods.
- **S1874 — Deprecated APIs.** Avoid deprecated symbols in new code. When migrating
  existing calls, verify the replacement against supported versions and test changes
  to defaults, return types and error handling.

## Arrays

- **S7778 — Consecutive pushes.** Combine adjacent pushes to the same array into
  `items.push(first, second)` when the intermediate state is unobservable. Keep them
  separate if a later argument reads the updated array or can throw after the first push.
- **S2871 — Sorting.** Supply a comparator whenever the desired order differs from
  default string ordering. For ascending finite numbers, use `values.sort((a, b) => a - b)`.
  Test with values such as 2 and 10. Preserve the caller's expectations about mutation.

## Regular expressions

- **S5843 — Pattern complexity.** Keep regular expression complexity at or below 20.
  Split complex validation into named checks or parsing steps. Preserve matching
  boundaries, flags and captures used by callers.
- **S6353 — Character classes.** Use concise syntax for equivalent sets, such as
  `\d` for `[0-9]`. Do not substitute `\s` for a literal space or tab when other
  whitespace must be rejected.
- **S8786 — Backtracking.** Eliminate patterns with super-linear runtime. Avoid nested
  or overlapping repetitions that can consume the same text. Prefer a direct string
  operation or a single-pass parser when simpler. Test long near-misses as well as
  successful matches, especially for untrusted input.
